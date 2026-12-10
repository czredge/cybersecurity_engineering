#!/usr/bin/env python3
"""evaluate.py: score two detection proposals against the scenarios recorded by scenarios.sh.
Proposal A (process): auditd execve on the file server.
  A1 mass encryption: one user starts an encryption tool (age, gpg, openssl) 10+ times
  A2 download and run: one user runs curl/wget, then executes a script or binary from /tmp or /dev/shm
Proposal B (file): auditd watch on the share (writes and attribute changes) + a canary file.
  B1 mass change: one user deletes or renames 20+ files on the share
  B2 canary: anyone writes, renames or deletes records/C1000.txt
Usage: python3 evaluate.py [run_dir]"""
import sys, re, pwd
from collections import defaultdict, Counter

R = sys.argv[1] if len(sys.argv) > 1 else "run"
ENC = {"age", "gpg", "openssl"}; CANARY = "C1000.txt"
def uname(u):
    try: return pwd.getpwuid(int(u)).pw_name
    except (KeyError, ValueError): return u

ev = defaultdict(lambda: {"paths": []}); size = Counter(); lines = Counter()
for line in open(f"{R}/audit.log", errors="replace"):
    m = re.match(r"type=(\w+) msg=audit\((\d+\.\d+):(\d+)\): (.*)", line)
    if not m: continue
    typ, t, serial, body = m.groups(); e = ev[serial]; e["t"] = float(t); e.setdefault("raw", []).append(len(line))
    if typ == "SYSCALL":
        for k in ("uid", "comm", "key", "syscall"):
            mm = re.search(rf"\b{k}=(\"?)([^\" ]+)\1", body); e[k] = mm.group(2) if mm else None
    elif typ == "EXECVE":
        e["args"] = [q or bytes.fromhex(h).decode(errors="replace") for q, h in re.findall(r'a\d+=(?:"([^"]*)"|([0-9A-F]+))', body)]
    elif typ == "PATH":
        n = re.search(r'name="([^"]*)"', body); nt = re.search(r"nametype=(\w+)", body)
        e["paths"].append((n.group(1) if n else "", nt.group(1) if nt else ""))

wins = [l.rstrip("\n").split("\t") for l in open(f"{R}/windows.tsv")]
print(f"{'scenario':<18} {'truth':<9} {'A: process':<26} {'B: file + canary':<26} {'A rec':>6} {'A KB':>6} {'B rec':>6} {'B KB':>6}")
rows = []
for name, label, s, e_ in wins:
    s, e_ = float(s), float(e_)
    W = [x for x in ev.values() if "t" in x and s <= x["t"] <= e_ and x.get("uid") not in (None, "0")]
    vol = {k: (sum(1 for x in W if x.get("key") == f'"{k}"' or x.get("key") == k),
               sum(sum(x["raw"]) for x in W if x.get("key") in (k, f'"{k}"')) / 1024) for k in ("propA_exec", "propB_share")}
    # --- proposal A
    A = []; per = defaultdict(list)
    for x in sorted(W, key=lambda x: x["t"]):
        if x.get("key") == "propA_exec" and "args" in x: per[x["uid"]].append(x)
    for u, xs in per.items():
        n = sum(1 for x in xs if x["comm"] in ENC)
        if n >= 10: A.append(f"A1 {uname(u)}: {n}× {xs[[x['comm'] in ENC for x in xs].index(True)]['comm']}")
        dl = False
        for x in xs:
            if x["comm"] in ("curl", "wget"): dl = True
            elif dl and any(a.startswith(("/tmp/", "/dev/shm/")) for a in x["args"][:2]) and x["comm"] in ("bash", "sh", "dash") or \
                 dl and x["args"] and x["args"][0].startswith(("/tmp/", "/dev/shm/")):
                A.append(f"A2 {uname(u)}: download, then {' '.join(x['args'][:2])}"); break
    # --- proposal B
    B = []; gone = Counter(); can = []
    for x in W:
        if x.get("key") != "propB_share": continue
        for p, nt in x["paths"]:
            if nt == "DELETE": gone[x["uid"]] += 1
            if p.endswith(CANARY) and nt in ("DELETE", "CREATE", "NORMAL") and x["syscall"] not in ("execve",): can.append(uname(x["uid"]))
    for u, n in gone.items():
        if n >= 20: B.append(f"B1 {uname(u)}: {n} deleted/renamed")
    if can: B.append(f"B2 canary touched by {can[0]}")
    a, b = "; ".join(A) or "-", "; ".join(B) or "-"
    rows.append((name, label, bool(A), bool(B)))
    print(f"{name:<18} {label:<9} {('ALERT ' + a)[:26] if A else '-':<26} {('ALERT ' + b)[:26] if B else '-':<26} {vol['propA_exec'][0]:>6} {vol['propA_exec'][1]:>6.0f} {vol['propB_share'][0]:>6} {vol['propB_share'][1]:>6.0f}")
    for d in A + B: print(f"{'':<28}  {d}")

print()
for p, i in (("A", 2), ("B", 3)):
    tp = sum(1 for r in rows if r[1] == "malicious" and r[i]); mal = sum(1 for r in rows if r[1] == "malicious")
    fp = sum(1 for r in rows if r[1] == "benign" and r[i]); ben = sum(1 for r in rows if r[1] == "benign")
    print(f"Proposal {p}: detected {tp}/{mal} malicious scenarios, false alarms on {fp}/{ben} benign ones")
both = [r[0] for r in rows if r[1] == "malicious" and not r[2] and not r[3]]
print(f"Missed by both: {', '.join(both) or 'none'}")
