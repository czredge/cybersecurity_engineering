#!/usr/bin/env python3
"""evaluate.py: R1 alerts vs the labelled cases in out/cases.txt (POS must alert, NEG must not), matched by time window."""
import json, datetime as dt
cases = [l.split(" ", 2) for l in open("out/cases.txt") if l.split(" ")[1] in ("POS", "NEG")]
times = [dt.datetime.strptime(c[0], "%H:%M:%S").time() for c in cases]
alerts = [a for a in json.load(open("out/alerts.json")) if a["rule"].startswith("R1")]
ok = 0
for i, (t, kind, name) in enumerate(cases):
    # each case's events happen in the 2 s before its marker line is written
    lo = (dt.datetime.combine(dt.date.today(), times[i]) - dt.timedelta(seconds=6)).time() if i == 0 else times[i - 1]
    hit = [a for a in alerts if lo < dt.datetime.fromisoformat(a["time"]).time() <= times[i]]
    good = bool(hit) == (kind == "POS"); ok += good
    print(f"{'PASS' if good else 'FAIL'}  {kind} {name.strip():42} alerts: {len(hit)}" + (f"  ({hit[0].get('paths') or hit[0].get('path')})" if hit else ""))
print(f"\n{ok}/{len(cases)} cases as expected")
