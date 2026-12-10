#!/usr/bin/env python3
"""anomaly.py: volume anomalies on the P5-V7 store. Daily and hourly event counts per stream (local time, America/New_York),
missing days filled with 0, robust z-score = (x - median) / (1.4826 × MAD); flag |z| ≥ 3.5. The detector knows nothing about
retention, legal holds, time zones or incidents: that is what the investigation has to supply."""
import sys, statistics as st, datetime as dt, psycopg, json
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
def robust(xs):
    m = st.median(xs); mad = st.median([abs(x - m) for x in xs]) or 1
    return m, 1.4826 * mad
flags = []
for s in ("logs_auth", "logs_web", "logs_dns"):
    rows = dict(db.execute(f'SELECT "@timestamp"::date, count(*) FROM {s} GROUP BY 1').fetchall())
    d0, d1 = min(rows), max(rows); days = [d0 + dt.timedelta(i) for i in range((d1 - d0).days + 1)]
    xs = [rows.get(d, 0) for d in days]; m, sd = robust(xs)
    print(f"{s:9} daily: {len(days)} days {d0} → {d1} · median {m:.0f} · robust sd {sd:.1f}")
    for d, x in zip(days, xs):
        z = (x - m) / sd
        if abs(z) >= 3.5: flags.append(dict(stream=s, level="day", when=str(d), count=x, median=m, z=round(z, 1)))
    hrs = dict(((d, h), n) for d, h, n in db.execute(f'SELECT "@timestamp"::date, extract(hour FROM "@timestamp")::int, count(*) FROM {s} GROUP BY 1, 2').fetchall())
    hx = [n for k, n in hrs.items() if k[0] not in (d0, d1)]; hm, hsd = robust(hx)
    for (d, h), n in sorted(hrs.items()):
        z = (n - hm) / hsd
        if z >= 3.5: flags.append(dict(stream=s, level="hour", when=f"{d} {h:02d}:00", count=n, median=hm, z=round(z, 1)))
print()
# collapse consecutive zero days into one finding
out, run = [], None
for f in flags:
    if f["level"] == "day" and f["count"] == 0:
        if run and run["stream"] == f["stream"]: run["to"] = f["when"]; run["days"] += 1; continue
        run = dict(f, to=f["when"], days=1); out.append(run); continue
    run = None; out.append(f)
for i, f in enumerate(out, 1):
    f["id"] = f"A{i}"
    w = f"{f['when']} → {f['to']} ({f['days']} days)" if f.get("days") else f["when"]
    print(f"{f['id']:3} {f['stream']:9} {f['level']:4} {w:36} count {f['count']:5}  median {f['median']:6.0f}  z {f['z']:7}")
json.dump(out, open("out/anomalies.json", "w"), indent=1, default=str)
print(f"\n{len(out)} anomalies flagged (|z| ≥ 3.5)")
