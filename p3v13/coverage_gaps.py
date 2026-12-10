#!/usr/bin/env python3
"""coverage_gaps.py: find and rank blind spots.
For each technique: is there evidence? a detection? has the detection been tested?
Priority = risk score x gap weight (halved if a preventive control is verified).
Usage: python3 coverage_gaps.py [coverage.csv]"""
import csv, sys
W = {"no evidence": 3, "evidence, no detection": 2, "detection, untested": 1.5, "tested, missed": 3, "tested, works": 0}
rows = []
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "coverage.csv")):
    if r["tested"] == "missed": state = "tested, missed"
    elif r["detection"] and r["tested"] == "yes": state = "tested, works"
    elif r["detection"]: state = "detection, untested"
    elif r["evidence"]: state = "evidence, no detection"
    else: state = "no evidence"
    pr = int(r["risk_score"]) * W[state] * (0.5 if r["prevention_verified"] == "yes" else 1)
    rows.append((pr, state, r))
print(f"{'priority':>8}  {'state':<24} {'risk':<8} technique")
for pr, state, r in sorted(rows, key=lambda x: -x[0]):
    note = "  (prevention verified)" if r["prevention_verified"] == "yes" else ""
    print(f"{pr:>8.0f}  {state:<24} {r['risk']} ({r['risk_score']:>2})  {r['technique']} {r['name']}{note}")
gaps = [r for pr, s, r in rows if s != "tested, works"]
print(f"\n{len(rows)} techniques: {len(rows) - len(gaps)} with a tested, working detection, {len(gaps)} blind spots or unverified.")
print("A blind spot isn't only 'no detection': an untested detection is an assumption.")
