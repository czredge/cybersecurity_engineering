#!/usr/bin/env python3
"""classify.py: label every file on the share by its content, then compare with the folder's class in
data-policy.csv. Flags sensitive data in the wrong place, plaintext exports, and files past retention.
Usage: sudo python3 classify.py [share]"""
import csv, os, re, sys, time
S = sys.argv[1] if len(sys.argv) > 1 else "/srv/examplevet/lab45/share"
RANK = {"Public": 0, "Internal": 1, "Confidential": 2}
policy = {r["folder"]: r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data-policy.csv")))}
def label(path):
    try: t = open(path, errors="ignore").read(4096)
    except OSError: return "unreadable"
    if path.endswith(".age"): return "Confidential (encrypted)"
    if re.search(r"555-01\d\d|[\w.]+@example\.com|\bdose\b|client C2\d{3}|\bC2\d{3}\b", t): return "Confidential"
    if re.search(r"\binvoice\b|amount:", t, re.I): return "Internal"
    return "Public"
findings = []
print(f"{'folder':<11} {'policy':<13} {'files':>5}  found by content")
for folder, p in policy.items():
    d = os.path.join(S, folder); counts = {}
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        path = os.path.join(d, f); c = label(path); counts[c] = counts.get(c, 0) + 1
        base = c.split(" ")[0]
        if base in RANK and RANK[base] > RANK[p["class"]]:
            findings.append(f"MISPLACED  {folder}/{f}: {base} data in a {p['class']} folder")
        if p["rule"].startswith("encrypted") and not f.endswith(".age"):
            findings.append(f"PLAINTEXT  {folder}/{f}: policy says encrypted at rest")
        if p["retention_days"]:
            age = (time.time() - os.path.getmtime(path)) / 86400
            if age > int(p["retention_days"]):
                findings.append(f"RETENTION  {folder}/{f}: {age:.0f} days old (limit {p['retention_days']})")
    print(f"{folder:<11} {p['class']:<13} {sum(counts.values()):>5}  " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
print()
for x in findings: print(x)
print(f"\n{len(findings)} finding(s)")
sys.exit(1 if findings else 0)
