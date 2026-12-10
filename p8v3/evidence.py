#!/usr/bin/env python3
"""evidence.py register|verify|reexport: evidence register for INC-0043.
register  hash every file in ../p8v2/collected (the original export) and copy it read-only into evidence/
verify    re-hash evidence/ against the register
reexport  export the credential-file audit records AGAIN, now, and compare with the original (why you keep originals)"""
import csv, datetime as dt, hashlib, os, shutil, stat, subprocess, sys
SRC = "/home/student/labs/cybersecurity_engineering/p8v2/collected"; REG = "evidence-register.csv"
H = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
DESC = {"sshd.log": ("vetsrv01 sshd (lab vm)", "sshd -E log file; no timestamps"), "dns.log": ("router01 dnsmasq (lab)", "query log; local time, no year"),
        "cloud_recording.jsonl": ("cloud API (lab emulator)", "request recorder; X-Amz-Date UTC"),
        "audit-admin_exec.txt": ("vetsrv01 auditd", "ausearch -i -k admin_exec"), "audit-cred_read.txt": ("vetsrv01 auditd", "ausearch -i -k cred_read"),
        "audit-cron_file.txt": ("vetsrv01 auditd", "ausearch -i -k cron_file"), "audit-sshd.txt": ("vetsrv01 auditd", "ausearch -i -m USER_*/CRYPTO_*")}
mode = sys.argv[1]
if mode == "register":
    rows = []
    for i, f in enumerate(sorted(os.listdir(SRC)), 1):
        p = os.path.join(SRC, f); d = os.path.join("evidence", f); shutil.copy2(p, d); os.chmod(d, stat.S_IRUSR | stat.S_IRGRP)
        mt = dt.datetime.fromtimestamp(os.path.getmtime(p), dt.timezone.utc)
        rows.append(dict(id=f"E{i:02d}", file=f, source=DESC[f][0], method=DESC[f][1], collected_utc=mt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                         collected_by="Security (lab, SIM-2026-012 collection step)", sha256=H(p), bytes=os.path.getsize(p),
                         registered_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), stored="evidence/ (read-only copy)"))
    with open(REG, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(f"{r['id']}  {r['sha256'][:16]}…  {r['bytes']:7} B  {r['file']:24} collected {r['collected_utc']}")
elif mode == "verify":
    bad = 0
    for r in csv.DictReader(open(REG)):
        ok = H(os.path.join("evidence", r["file"])) == r["sha256"]; bad += not ok
        print(f"{'OK      ' if ok else 'MISMATCH'} {r['id']} {r['file']}")
    print(f"{'all evidence matches the register' if not bad else f'{bad} file(s) changed since registration'}")
elif mode == "reexport":
    now = subprocess.run("ausearch -i -k cred_read --start 11/04/26 15:00:00", shell=True, capture_output=True, text=True).stdout
    open("out/audit-cred_read-reexport.txt", "w").write(now)
    orig = open(os.path.join("evidence", "audit-cred_read.txt")).read()
    n0, n1 = orig.count("type=SYSCALL"), now.count("type=SYSCALL")
    print(f"original export (E02): {n0} SYSCALL records · sha256 {H(os.path.join('evidence', 'audit-cred_read.txt'))[:16]}…")
    print(f"re-export now:         {n1} SYSCALL records · sha256 {hashlib.sha256(now.encode()).hexdigest()[:16]}…")
    for blk in now.split("----"):
        if "type=SYSCALL" in blk and blk.strip() and blk.strip() not in orig:
            t = blk.split("msg=audit(")[1].split(")")[0]; pt = blk.split("proctitle=")[1].split("\n")[0] if "proctitle=" in blk else "?"
            print(f"  new since collection: {t}  {pt.strip()}")
