#!/usr/bin/env python3
"""gaps.py: compare each requirement with what has been measured (inputs/measured.csv).
MET = a measured value meets the target. GAP = a measured value misses it. UNVERIFIED = only an estimate exists (estimates don't meet requirements).
GAP-EST = even the estimate misses. NONE = nothing measured yet. Labels follow Stage 7: [measured] / [estimated] / [assumed]."""
import csv, yaml
REQ = {q["id"]: q for q in yaml.safe_load(open("requirements.yaml"))}
M = {r["capability"]: r for r in csv.DictReader(open("inputs/measured.csv"))}
# which measured capability evidences which requirement, and how to compare (value must be ≤ target, or bool must be 1)
MAP = {"REQ-01": ("clinical_restore_time", 60, "le"), "REQ-02": ("clinical_rpo", 15, "le"), "REQ-03": ("booking_restore_time", 480, "le"),
       "REQ-04": ("invoice_rpo", 1440, "le"), "REQ-05": ("backup_delete_protection", 1, "eq"), "REQ-06": ("detect_unapproved_access", 15, "le"),
       "REQ-07": ("privacy_informed", 1440, "le"), "REQ-08": ("admin_mfa_all_accounts", 1, "eq")}
rows = []
for rid, q in REQ.items():
    if rid not in MAP: rows.append((rid, "NONE", "-", "-", "nothing measured yet; acceptance test still to run")); continue
    cap, tgt, op = MAP[rid]; m = M[cap]; v = float(m["value"])
    extra = ""
    if rid == "REQ-01":   # the drill clock starts at the loss: noticing and deciding (N15) come before the restore (v2)
        v += 60; extra = " + 60 min decide (N15)"
    ok = v <= tgt if op == "le" else v == tgt
    st = ("MET" if ok else "GAP") if m["label"] == "measured" else ("UNVERIFIED" if ok else "GAP-EST")
    rows.append((rid, st, f"{tgt:g} {m['unit']}" if op == "le" else "yes", f"{m['value']} {m['unit']} [{m['label']}]{extra}", m["source"][:70]))
print(f"{'req':7} {'status':11} {'target':10} {'now':40} basis")
for r in rows: print(f"{r[0]:7} {r[1]:11} {r[2]:10} {r[3]:40} {r[4]}")
from collections import Counter; c = Counter(r[1] for r in rows)
print("\n" + " · ".join(f"{k} {c[k]}" for k in ("MET", "GAP", "GAP-EST", "UNVERIFIED", "NONE")))
