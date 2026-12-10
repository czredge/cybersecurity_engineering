#!/usr/bin/env python3
"""evaluate.py CASES.txt ALERTS.json [--naive]: R1 alerts vs labelled cases (POS must alert, NEG must not), matched by time window.
v2: a case whose telemetry was unhealthy (audit rules missing or auditd down, recorded by simulate.sh) is UNKNOWN, not PASS/FAIL:
zero alerts without telemetry proves nothing. --naive reproduces v1 (P7-V4), which ignored health."""
import json, sys, datetime as dt
naive = "--naive" in sys.argv
lines = [l.rstrip("\n") for l in open(sys.argv[1]) if l.split(" ")[1] in ("POS", "NEG")]
alerts = json.load(open(sys.argv[2]))
at = [dt.datetime.fromisoformat(a["time"]).time() for a in alerts]
res = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0}; prev = None
for l in lines:
    head, health = l.split(" | ")
    t, kind, cid, name = head.split(" ", 3); t = dt.datetime.strptime(t, "%H:%M:%S").time()
    lo = prev or (dt.datetime.combine(dt.date.today(), t) - dt.timedelta(seconds=6)).time(); prev = t
    hit = [alerts[i] for i, x in enumerate(at) if lo < x <= t]
    healthy = health.startswith("rules=7") and "auditd_pid=0" not in health
    r = ("PASS" if bool(hit) == (kind == "POS") else "FAIL") if (healthy or naive) else "UNKNOWN"
    res[r] += 1
    print(f"{r:8} {kind} {cid:3} {name:40} alerts: {len(hit)}" + (f"  ({hit[0]['paths']})" if hit else "") + ("" if healthy else f"   [telemetry: {health}]"))
print(f"\n{res['PASS']} pass · {res['FAIL']} fail · {res['UNKNOWN']} unknown (telemetry missing) of {len(lines)}" + ("   [naive: health ignored]" if naive else ""))
