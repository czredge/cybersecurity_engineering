#!/usr/bin/env python3
"""pipeline.py v3 [--v2-admins]: every 30 s, run every rule; page new alerts to the owner in detection-map.yaml (out/pager.log).
v3 (capstone): remembers what it has seen in state/seen.json, so a restart pages what happened while it was down. P9-V4's version
baselined everything at start, and SIM-2026-015 showed that silently swallows events from the outage. It also writes state/heartbeat every pass,
for a watchdog that runs outside it. Only a first-ever start (no state file) is a baseline."""
import datetime as dt, sys, time, yaml
sys.path.insert(0, "detections"); import rules
if "--v2-admins" in sys.argv: rules.ADMINS = rules.admins_v2
M = yaml.safe_load(open("detection-map.yaml")); BY = {b["detection"]: b for b in M["behaviours"]}
import json, os
SF = "state/seen.json"
seen = set(map(tuple, json.load(open(SF)))) if os.path.exists(SF) else set(); first = not os.path.exists(SF); now = lambda: dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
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
    if first: print(f"{now()} baseline (first-ever start): {len(seen)} existing alerts counted, not paged", flush=True); first = False
    json.dump(sorted(seen), open(SF + ".tmp", "w")); os.replace(SF + ".tmp", SF)
    open("state/heartbeat", "w").write(now())
    time.sleep(30)
