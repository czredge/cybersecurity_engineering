#!/usr/bin/env python3
"""cases.py: duplicates across rules. P7-V4 alerts (R2-R5) + DET-004 v5 on INC-0042 → one case per (source, 30-min window)."""
import json, datetime as dt
al = [a for a in json.load(open("p7v4-alerts.json")) if a["rule"][:2] in ("R2", "R3", "R4", "R5")]
al.append(dict(rule="DET-004 v5 login after failures", time="2026-11-03 09:56:38", severity="high", source="198.51.100.23", user="alice"))
for a in al: a.setdefault("source", a.get("indicator"))
cases = {}
for a in sorted(al, key=lambda a: a["time"]):
    t = dt.datetime.fromisoformat(a["time"]); key = next((k for k in cases if k[0] == a["source"] and abs((t - k[1]).total_seconds()) <= 1800), None)
    cases.setdefault(key or (a["source"], t), []).append(a)
for (src, t), xs in cases.items():
    sev = max(xs, key=lambda a: ["medium", "high", "critical"].index(a["severity"]))["severity"]
    print(f"CASE {src:15} {t:%Y-%m-%d %H:%M}  severity={sev:8}  alerts={len(xs)}: " + ", ".join(a["rule"].split(" (")[0] for a in xs))
print(f"\n{len(al)} alerts → {len(cases)} cases")
