#!/usr/bin/env python3
"""show_evidence.py: summarize what each collector recorded, then merge the key events into one timeline.
Usage: sudo python3 show_evidence.py [evidence_dir] [user]"""
import sys, re, pwd, subprocess, datetime as dt
from collections import Counter

E = sys.argv[1] if len(sys.argv) > 1 else "evidence"
USER = sys.argv[2] if len(sys.argv) > 2 else "extit"
UID = str(pwd.getpwnam(USER).pw_uid)
T = []                                     # timeline: (time, source, text)
def ts(s): return dt.datetime.fromisoformat(s)

print("== AUTHENTICATION  (sshd log) ==")
for line in open(f"{E}/auth.log"):
    t, msg = line.rstrip().split(" ", 1)
    m = re.search(r"Invalid user (\S+) from (\S+)|closed by authenticating user (\S+) (\S+)|Accepted publickey for (\S+) from (\S+) port \d+ ssh2: (\S+) (\S+)|Disconnected from user (\S+)", msg)
    if not m: continue
    if m.group(1): s = f"failed: invalid user {m.group(1)} from {m.group(2)}"
    elif m.group(3): s = f"failed: user {m.group(3)} from {m.group(4)}, no accepted key"
    elif m.group(5): s = f"SUCCESS: {m.group(5)} from {m.group(6)}, {m.group(7)} key {m.group(8)[:20]}…"
    else: s = f"logout: {m.group(9)}"
    print(f"{t[11:23]}  {s}"); T.append((ts(t), "auth", s))

print(f"\n== PROCESS  (auditd execve, login user {USER}) ==")
ev = {}
for line in open(f"{E}/audit.log"):
    m = re.match(r"type=(\w+) msg=audit\((\d+\.\d+):(\d+)\): (.*)", line)
    if not m: continue
    typ, when, serial, body = m.groups()
    e = ev.setdefault(serial, {"t": float(when)})
    if typ == "SYSCALL":
        for k in ("auid", "uid", "ses", "pid", "ppid", "comm"): 
            mm = re.search(rf"\b{k}=(\"?)([^\" ]+)\1", body); e[k] = mm.group(2) if mm else "?"
    elif typ == "EXECVE":
        # audit quotes simple arguments and hex-encodes ones with spaces or special characters
        e["args"] = " ".join(q if q else bytes.fromhex(h).decode(errors="replace") for q, h in re.findall(r'a\d+=(?:"([^"]*)"|([0-9A-F]+))', body))
mine = [e for e in ev.values() if e.get("auid") == UID and e.get("uid") == UID and "args" in e]
counts = Counter(e["comm"] for e in mine); shown = set()
for e in sorted(mine, key=lambda e: e["t"]):
    c = e["comm"]
    if counts[c] > 3:
        if c in shown: continue
        shown.add(c); s = f"{c} ×{counts[c]}   e.g. {e['args'][:60]}"
    else:
        s = e["args"][:80]
    t = dt.datetime.fromtimestamp(e["t"])
    print(f"{t.isoformat(timespec='milliseconds')[11:23]}  ses={e['ses']} pid={e['pid']:<6} {s}")
    if c in ("curl", "bash", "age-keygen"): T.append((t, "process", f"{USER}: {e['args'][:72]}"))
    if c == "age" and counts[c] > 3 and c in shown and not any(x[2].startswith(f"{USER}: age ×") for x in T): T.append((t, "process", f"{USER}: age ×{counts[c]} (first)"))

print("\n== FILE  (inotify on the share) ==")
fe = [l.rstrip().split(" ", 2) for l in open(f"{E}/file-events.log")]
cre = [x for x in fe if x[1].startswith("CREATE")]; dele = [x for x in fe if x[1].startswith("DELETE")]
age = [x for x in cre if x[2].endswith(".age")]; note = [x for x in cre if "READ_ME" in x[2]]
print(f"{len(fe)} events: {len(cre)} created ({len(age)} *.age, {len(note)} READ_ME), {len(dele)} deleted, {sum(x[1].startswith('MODIFY') for x in fe)} modified")
if age:
    print(f"first *.age   {age[0][0][11:23]}  {age[0][2]}")
    print(f"last delete   {dele[-1][0][11:23]}  {dele[-1][2]}")
    T.append((ts(age[0][0]), "file", f"first encrypted file: {age[0][2].split('/share/')[-1]}"))
    T.append((ts(dele[-1][0]), "file", f"{len(dele)} originals deleted (last)"))
for x in note: print(f"note created  {x[0][11:23]}  {x[2]}"); T.append((ts(x[0]), "file", "READ_ME.txt created"))

print("\n== NETWORK  (tcpdump, host 198.51.100.10) ==")
out = subprocess.run(["tcpdump", "-nn", "-tttt", "-A", "-r", f"{E}/net.pcap"], capture_output=True, text=True).stdout
pk = re.findall(r"^(\S+ \S+) IP (\S+) > (\S+): Flags \[(\S+)\].*?length (\d+)", out, re.M)
for when, src, dst, fl, ln in pk:
    if fl == "S": s = f"connect {src} → {dst}"
    else: continue
    print(f"{when[11:23]}  {s}"); T.append((ts(when.replace(' ', 'T')), "network", s))
g = re.search(r"(GET \S+ HTTP/1\.\d)", out); r = re.search(r"(HTTP/1\.\d \d{3} [A-Z]+)", out)
down = sum(int(ln) for _, src, _, fl, ln in pk if src.endswith(".8000"))
if g: print(f"              request: {g.group(1)}   response: {r.group(1) if r else '?'}   {down} bytes from server"); T.append((T[-1][0], "network", f"{g.group(1)} → {r.group(1) if r else '?'}"))

print("\n== TIMELINE ==")
for t, src, s in sorted(T, key=lambda x: x[0]):
    print(f"{t.isoformat(timespec='milliseconds')[11:23]}  {src:<8} {s}")
