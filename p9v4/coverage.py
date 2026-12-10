#!/usr/bin/env python3
"""coverage.py VALIDATE_OUTPUT: each risk → its behaviours → status from the latest validation run. Risks with no behaviour are UNMAPPED:
the most dangerous blind spot is the one nobody wrote down."""
import csv, re, sys, yaml
M = yaml.safe_load(open("detection-map.yaml")); K = {r["id"]: r for r in csv.DictReader(open("risks.csv"))}
st = {m[2]: (m[1], m[3]) for m in re.finditer(r"^(VALIDATED|SILENT|BLIND|TEST FAILED|NOT TESTABLE)\s+(B\d+)\s+(.*)$", open(sys.argv[1]).read(), re.M)}
print(f"{'risk':4} {'rating':6} {'behaviours → status':60} verdict")
for k, r in K.items():
    bs = [b for b in M["behaviours"] if b["risk"] == k]; s = int(r["L"]) * int(r["I"])
    if not bs: v = "UNMAPPED"; detail = "-"
    else:
        ss = [st.get(b["id"], ("NOT RUN", ""))[0] for b in bs]; detail = " ".join(f"{b['id']}:{x.split()[0]}" for b, x in zip(bs, ss))
        v = "COVERED" if all(x == "VALIDATED" for x in ss) else "PARTIAL" if "VALIDATED" in ss else "GAP"
    print(f"{k:4} {s:>6} {detail:60} {v}   {r['risk'][:48]}")
print("\nCOVERED means every behaviour mapped to the risk was validated end to end. It doesn't mean the risk is detected:\n"
      "it's only as complete as the behaviour list. UNMAPPED risks have no behaviour at all.")
