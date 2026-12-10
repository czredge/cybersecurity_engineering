#!/usr/bin/env python3
"""map_tools.py: map tools to monitoring and response requirements.
Reads requirements.csv and tools.csv; prints coverage per requirement, gaps, claim-only coverage, overlaps, and each tool's unique contribution.
A tool covers a requirement only as well as its evidence: 'tested' (lab result) beats 'claimed' (datasheet, demo, sales call).
In tools.csv, 'R2~' means partial coverage (the notes say what's missing). v1 had no partial marker and overstated coverage."""
import csv, sys
R = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "requirements.csv")))
T = list(csv.DictReader(open(sys.argv[2] if len(sys.argv) > 2 else "tools.csv")))
ids = lambda t: {c.rstrip("~"): c.endswith("~") for c in t["covers"].split(";") if c}
cov = {r["id"]: [t for t in T if r["id"] in ids(t)] for r in R}
part = lambda t, r: ids(t).get(r, False)
kind = lambda t: "tested" if t["evidence"].startswith("tested") else "claimed"
print(f"{'req':4} {'requirement':58} {'tested by':34} {'claimed by':30} verdict")
counts = {}
for r in R:
    c = cov[r["id"]]; nm = lambda t: t["role"] + ("~" if part(t, r["id"]) else "")
    te = [nm(t) for t in c if kind(t) == "tested"]; cl = [nm(t) for t in c if kind(t) == "claimed"]
    full_tested = [t for t in c if kind(t) == "tested" and not part(t, r["id"])]
    v = ("GAP" if not c else "CLAIM ONLY" if not te else "PARTIAL (tested)" if not full_tested
         else "OVERLAP" if len(c) > 1 else "covered")
    counts[v] = counts.get(v, 0) + 1
    print(f"{r['id']:4} {r['requirement'][:58]:58} {', '.join(te)[:34]:34} {', '.join(cl)[:30]:30} {v}")
print("\n" + " · ".join(f"{k} {v}" for k, v in counts.items()) + "    (~ = partial)")
print("\nunique contribution (requirements no other tool covers):")
for t in T:
    u = [r for r, c in cov.items() if c == [t]]
    print(f"  {t['tool'][:28]:28} {t['role']:16} {t['status']:10} {', '.join(u) or '—'}")
print("\ncaveats that change coverage (from tools.csv notes):")
for t in T:
    if any(w in t["notes"] for w in ("only", "not", "no ")): print(f"  {t['role']:16} {t['notes']}")
