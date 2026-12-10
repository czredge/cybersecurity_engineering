#!/usr/bin/env python3
"""ops_check.py RUN.csv: the platform's operational alerts, applied to a monitor run.
  LAG       p95 written → stored > 5 s
  BACKLOG   gateway backlog grew in 3 consecutive samples AND is over 5 MB
            (rule v1 had no size floor and fired 7 times on run 4's normal batch-to-batch jitter of a few hundred KB)
  BEHIND    stored/s < 90% of collected/s for 3 consecutive samples while load is on
  DISK      hours of headroom at the observed peak rate < 24 (bytes per event measured below)"""
import csv, shutil, sys
rows = list(csv.DictReader(open(sys.argv[1]))); f = lambda r, k: float(r[k])
BYTES_PER_EVENT = 283 + 135 + 335      # gateway file + source log + table with indexes, measured after run 3 (out/capacity.txt)
alerts = []
for i, r in enumerate(rows):
    if f(r, "lag_p95_s") > 5: alerts.append((r["t"], "LAG", f"p95 {r['lag_p95_s']} s"))
    w = rows[max(0, i - 2): i + 1]
    if i >= 2 and f(r, "backlog_kb") > 5000 and all(f(w[k + 1], "backlog_kb") > f(w[k], "backlog_kb") for k in range(2)): alerts.append((r["t"], "BACKLOG", f"{w[0]['backlog_kb']} → {r['backlog_kb']} KB"))
    if i >= 2 and all(f(x, "collected_s") > 100 and f(x, "stored_s") < 0.9 * f(x, "collected_s") for x in w): alerts.append((r["t"], "BEHIND", f"stored {r['stored_s']}/s of {r['collected_s']}/s"))
peak = max(f(r, "written_s") for r in rows); free = shutil.disk_usage("/home/student/labs/cybersecurity_engineering").free
hours = free / (peak * BYTES_PER_EVENT) / 3600 if peak else float("inf")
if hours < 24: alerts.append(("-", "DISK", f"{free / 1e9:.1f} GB free ÷ ({peak:.0f}/s × {BYTES_PER_EVENT} B) = {hours:.1f} h of headroom"))
seen = set()
for t, k, d in alerts:
    if (k, d.split()[0]) in seen and k != "LAG": continue
    seen.add((k, d.split()[0])); print(f"t={t:>6}  {k:8} {d}")
print(f"\n{len(alerts)} alert samples · {sys.argv[1]}")
