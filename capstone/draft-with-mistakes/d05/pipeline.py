#!/usr/bin/env python3
"""pipeline.py [--v2-admins]: every 30 s, run every rule; page new alerts to the owner in detection-map.yaml (out/pager.log).
The first pass is a baseline: what's already in the logs is counted, not paged."""
import datetime as dt, sys, time, yaml
sys.path.insert(0, "detections"); import rules
if "--v2-admins" in sys.argv: rules.ADMINS = rules.admins_v2
M = yaml.safe_load(open("detection-map.yaml")); BY = {b["detection"]: b for b in M["behaviours"]}
seen, first = set(), True; now = lambda: dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
while True:
    for det, fn in rules.RULES.items():
        try: alerts = fn()
        except Exception as e: alerts = []; print(f"{now()} ERROR {det}: {e!r}", flush=True)
        for key, t, detail in alerts:
            if (det, key) in seen: continue
            seen.add((det, key))
            if first: continue
            b = BY[det]; r = M["responses"][b["response"]]
            with open("out/pager.log", "a") as f: f.write(f"{now()} PAGE {det} {b['id']} {b['risk']} → {r['owner']} · {detail} · playbook: {r['playbook'][:40]}\n")
    if first: print(f"{now()} baseline: {len(seen)} existing alerts counted, not paged", flush=True); first = False
    time.sleep(30)
