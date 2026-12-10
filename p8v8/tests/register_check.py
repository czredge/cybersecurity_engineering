#!/usr/bin/env python3
"""Acceptance test for T-09: every registered test has a case log that exists and a specific marker, so automation can confirm it (P8-V6 lesson).
Legacy entries without logs must be flagged auto_explain=no, so alerts in their window go to a person instead of being explained."""
import csv, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); F = 0
for r in csv.DictReader(open("context/test-register.csv")):
    legacy = r.get("auto_explain", "").strip() == "no"
    probs = ([] if r["caselog"] and os.path.exists(r["caselog"]) else ["no case log"]) + (["marker too broad: '" + r["marker"] + "'"] if len(r["marker"].rstrip("-")) < 6 else [])
    if probs and not legacy: F = 1; print(f"FAIL {r['id']}: {'; '.join(probs)}")
    else: print(f"PASS {r['id']}" + (" (legacy, auto_explain=no)" if legacy else ""))
sys.exit(F)
