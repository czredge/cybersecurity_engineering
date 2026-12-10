#!/usr/bin/env python3
"""render_timeline.py CASE.yaml > timeline.md: the incident timeline, generated from the case record so the two can't drift."""
import sys, yaml
r = yaml.safe_load(open(sys.argv[1]))
print(f"# {r['id']} incident timeline (UTC)\n\nGenerated from `case/{r['id']}.yaml` by `render_timeline.py`; edit the record, not this file.\n")
print("| Time (UTC) | Kind | Event | Evidence |\n|---|---|---|---|")
rows = [(e["utc"], "attacker", e["what"], ", ".join(e["evidence"])) for e in r["timeline"]]
rows += [(e["utc"], "response", f"{e['did']}", "—") for e in r.get("investigator_activity", [])]
rows += [(r["detection"]["raised_utc"], "response", f"alert: {r['detection']['source'][:60]}", "—")]
for t, k, w, ev in sorted(rows):
    print(f"| {t} | {k} | {w} | {ev} |")
m = r["metrics"]
print(f"\nMilestones: first malicious {m['first_malicious_utc']} · detected {m['detected_utc']} · acknowledged {m['acknowledged_utc']} · contained {m['contained_utc']} · recovered {m['recovered_utc']}")
