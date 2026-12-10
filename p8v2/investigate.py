#!/usr/bin/env python3
"""investigate.py: reconstruct SIM-2026-012 from collected/ ONLY (never answer-key/). Each source is parsed in its own format,
normalised to UTC, and linked by pivots: SSH session → child PID → commands; command → file read; dig → DNS query; credential
file → access key → cloud calls. Every timeline line keeps its source file and line number."""
import json, re, datetime as dt, binascii
LOCAL = dt.timezone(dt.timedelta(hours=-5)); C = "collected/"
def utc(d): return d.astimezone(dt.timezone.utc)
TL = []
def add(t, src, what, tech="", note=""): TL.append((t, src, what, tech, note))

# 1 identity: sshd.log has NO timestamps (sshd -E): sessions, source, key, child PID only
ssh = {}
for n, l in enumerate(open(C + "sshd.log"), 1):
    m = re.search(r"Accepted publickey for (\S+) from (\S+) port (\d+) ssh2: (\S+ \S+)", l)
    if m: ssh[m[3]] = dict(user=m[1], src=m[2], key=m[4], line=n)
    m = re.search(r"User child is on pid (\d+)", l)
    if m: ssh[list(ssh)[-1]]["child"] = m[1]
# 2 endpoint: audit execve (local time printed by ausearch -i)
proc = {}
for blk in open(C + "audit-admin_exec.txt").read().split("----"):
    s = re.search(r"type=SYSCALL msg=audit\((\S+ \S+):\d+\).* ppid=(\d+) pid=(\d+).* exe=(\S+)", blk)
    e = re.search(r"type=EXECVE msg=audit\(\S+ \S+:\d+\) : argc=\d+ (.*)", blk)
    if not s or "auditctl" in s[4]: continue
    t = utc(dt.datetime.strptime(s[1], "%m/%d/%y %H:%M:%S.%f").replace(tzinfo=LOCAL))
    # v2: strip. v1 kept the trailing space ausearch prints ("id "), so `id` and `hostname` never matched T1033
    args = " ".join(x.strip() for x in re.findall(r"a\d+=(.*?)(?= a\d+=|$)", e[1].strip())) if e else s[4]
    proc[s[3]] = dict(t=t, ppid=s[2], args=args)
for port, sess in ssh.items():                        # pivot: sshd child PID = ppid of the session's first command
    first = min((p for p in proc.values() if p["ppid"] == sess.get("child")), key=lambda p: p["t"], default=None)
    sess["t"] = first["t"] if first else None
    add(sess["t"], f"sshd.log:{sess['line']} + audit (ppid {sess['child']})", f"SSH login {sess['user']} from {sess['src']} port {port}, key {sess['key'][:20]}…",
        "T1078", "sshd.log has no time: time of the session's first command (upper bound)")
sess_of = {}
for pid, p in proc.items():
    root = p["ppid"]
    while root in proc: root = proc[root]["ppid"]
    sess_of[pid] = next((port for port, s in ssh.items() if s.get("child") == root or s.get("child") == p["ppid"]), "?")
for pid, p in sorted(proc.items(), key=lambda x: x[1]["t"]):
    a = p["args"]; tech = ""
    if re.match(r"(id|hostname)$", a): tech = "T1033"
    elif a.startswith("ls "): tech = "T1083"
    elif "credentials" in a and a.startswith("cat"): tech = "T1552.001"
    elif a == "crontab -": tech = "T1053.003"                # v2: "crontab -l" only lists (v1 tagged it as persistence)
    elif a.startswith("dig "): tech = "T1048.003"
    if tech: add(p["t"], f"audit-admin_exec.txt (pid {pid}, session port {sess_of[pid]})", a[:70], tech)
# 3 endpoint: credential file read and cron write (v2: the spool name is relative, "crontabs/vetadmin"; v1's absolute-path pattern missed it) (other audit keys), only after the first intruder session
t0 = min(s["t"] for s in ssh.values() if s.get("t"))
for k, pat, tech in (("cred_read", r"name=(/home/vetadmin/\.aws/credentials)", "T1552.001"), ("cron_file", r"name=((?:/var/spool/cron/)?crontabs/(?!tmp)\w+) .*nametype=CREATE", "T1053.003")):
    for blk in open(C + f"audit-{k}.txt").read().split("----"):
        s = re.search(r"type=SYSCALL msg=audit\((\S+ \S+):\d+\).* exe=(\S+)", blk); m = re.search(pat, blk)
        if not (s and m) or "auditctl" in s[2]: continue
        t = utc(dt.datetime.strptime(s[1], "%m/%d/%y %H:%M:%S.%f").replace(tzinfo=LOCAL))
        if t >= t0 - dt.timedelta(seconds=5): add(t, f"audit-{k}.txt", f"{s[2]} → {m[1]}", tech)
creds = open("/home/vetadmin/.aws/credentials").read()                 # host artefact, collected during the investigation
keyid = re.search(r"aws_access_key_id = (\S+)", creds)[1]
# 4 network: dnsmasq syslog: local time, NO year (taken from the collection date)
for n, l in enumerate(open(C + "dns.log"), 1):
    m = re.match(r"(\w{3} +\d+ \d\d:\d\d:\d\d) dnsmasq\[\d+\]: \d+ (\S+)/\d+ query\[A\] (\S+) from", l)
    if not m: continue
    t = utc(dt.datetime.strptime("2026 " + m[1], "%Y %b %d %H:%M:%S").replace(tzinfo=LOCAL))
    lab = m[3].split(".")[0]
    try: dec = binascii.unhexlify(lab).decode()
    except Exception: dec = "?"
    add(t, f"dns.log:{n}", f"query {m[3]} from {m[2]} (label decodes to '{dec}')", "T1048.003", "client = resolver's view; linked to the session by the matching dig command")
# 5 cloud: API recorder: X-Amz-Date (UTC, whole seconds) and the access key in the signature
for n, l in enumerate(open(C + "cloud_recording.jsonl"), 1):
    r = json.loads(l); h = r["headers"]
    t = dt.datetime.strptime(h["X-Amz-Date"], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
    key = re.search(r"Credential=(\w+)/", h.get("Authorization", ""))[1]
    act = h.get("X-Amz-Target", "").split(".")[-1] or f"{r['method']} {r['url'].split('4566')[1].split('?')[0]}"
    tech = {"StopLogging": "T1685.002"}.get(act, "T1530" if key == keyid and r["method"] == "GET" else "")
    add(t, f"cloud_recording.jsonl:{n}", f"{key} {act}", tech, "the stolen key (from the credentials file)" if key == keyid else "other key: before the intrusion; not linked")
TL.sort(key=lambda x: (x[0] or dt.datetime.max.replace(tzinfo=dt.timezone.utc)))
print("# SIM-2026-012 timeline (UTC), reconstructed from collected/ only\n")
for t, src, what, tech, note in TL:
    print(f"{t:%H:%M:%S.%f}"[:12] + f"  {tech:10} {what:72} [{src}]" + (f"  · {note}" if note else ""))
json.dump([dict(t=t.isoformat() if t else None, src=s, what=w, tech=te) for t, s, w, te, _ in TL], open("out/timeline.json", "w"), indent=1)
print(f"\nkey in ~vetadmin/.aws/credentials: {keyid} → matches {sum(1 for x in TL if keyid in x[2])} cloud calls")
