"""check.py LABEL (LAB ONLY): for each use case, look for the test's evidence in what was collected since col/test-start."""
import base64, json, re, subprocess, sys, time
L = "/home/student/labs/cybersecurity_engineering/p5v2"; C = f"{L}/col"; t0 = int(open(f"{C}/test-start").read())
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout
def tail(path):
    try: return open(path, errors="replace").read()
    except FileNotFoundError: return ""
res = []
def r(uc, ok, src, detail): res.append((uc, ok)); print(f"{'PASS' if ok else 'FAIL'}  {uc:<34} {src:<22} {detail}")
m = re.findall(r"Accepted publickey for (\S+) from (\S+) port \d+ ssh2: (\S+ \S{20})", tail(f"{C}/sshd.log"))
m = [x for x in m if x[1] == "127.0.0.77"]
r("UC1 admin login not via bastion", bool(m), "sshd log", f"user={m[-1][0]} src={m[-1][1]} key={m[-1][2]}…" if m else "no login record")
ts = time.strftime("%H:%M:%S", time.localtime(t0))
a = sh(f"ausearch -i -k backup_tool -ts {ts} 2>/dev/null | grep -m1 'type=EXECVE'")
r("UC2 backup deleted off-schedule", "forget" in a, "auditd (exec)", re.sub(r".*(a0=\S+ a1=\S+ a2=\S+ a3=\S+ a4=\S+ a5=\S+).*", r"\1", a.strip())[:70] if a else "no exec record")
f = sh(f"ausearch -i -k share_read -ts {ts} 2>/dev/null | grep 'type=PATH' | grep -o 'name=/srv/lab-share/[a-z]*' | sort -u")
u = sh(f"ausearch -i -k share_read -ts {ts} 2>/dev/null | grep -m1 -o ' uid=[a-z]*'").strip()
r("UC3 one account reads all folders", f.count("name=") >= 5, "auditd (file read)", f"{u} folders={f.count('name=')}" if f else "no file-read records")
q = [l for l in tail(f"{C}/dns.log").splitlines() if "exfil.example" in l and "query[" in l]
r("UC4 data encoded in DNS", len(q) >= 4, "resolver query log", f"{len(q)} queries, e.g. {q[0].split('query')[1][:60].strip()}" if q else "no query records")
k = [l for l in sh("dmesg 2>/dev/null").splitlines() if "EGRESS-DENY" in l and "DST=198.51.100.10" in l]
r("UC5 egress outside allow-list", bool(k), "firewall log", re.sub(r".*(SRC=\S+ DST=\S+).*(DPT=\d+).*", r"\1 \2", k[-1]) if k else "no firewall record")
rec = [json.loads(l) for l in tail(f"{C}/cloud_recording.jsonl").splitlines() if l.strip()]
stop = [x for x in rec if "StopLogging" in x["headers"].get("X-Amz-Target", "")]
r("UC6 cloud audit logging stopped", bool(stop), "cloud API audit*", f"StopLogging by {stop[-1]['headers']['Authorization'].split('Credential=')[1].split('/')[0]} at {stop[-1]['headers']['X-Amz-Date']}" if stop else "no API record")
print(f"\n{sum(o for _, o in res)} of {len(res)} use cases have evidence   (* lab stand-in for CloudTrail: moto's request recorder)")
