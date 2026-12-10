#!/usr/bin/env python3
"""sensitivity.py: how big must an auth-volume change be before anomaly.py flags it? Adds k events (in memory only) to an
ordinary hour (2026-10-14 10:00) and day, using the same robust z as anomaly.py. INC-0042 added 89 real auth events that day."""
import statistics as st, psycopg
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
def robust(xs):
    m = st.median(xs); mad = st.median([abs(x - m) for x in xs]) or 1; return m, 1.4826 * mad
day = dict(db.execute('SELECT "@timestamp"::date, count(*) FROM logs_auth GROUP BY 1').fetchall())
hour = dict(((d, h), n) for d, h, n in db.execute('SELECT "@timestamp"::date, extract(hour FROM "@timestamp")::int, count(*) FROM logs_auth GROUP BY 1, 2'))
dm, dsd = robust(list(day.values())); hm, hsd = robust([n for (d, _), n in hour.items() if d not in (min(day), max(day))])
import datetime as dt; D = dt.date(2026, 10, 14)
print(f"auth daily median {dm:.0f} (robust sd {dsd:.1f}) · hourly median {hm:.0f} (robust sd {hsd:.1f}) · test hour {D} 10:00 has {hour[(D, 10)]}")
for k in (3, 5, 9, 12, 15, 20, 30, 89):
    zd = (day[D] + k - dm) / dsd; zh = (hour[(D, 10)] + k - hm) / hsd
    print(f"+{k:3} events  day z {zd:5.1f} {'FLAG' if abs(zd) >= 3.5 else '    '}   hour z {zh:5.1f} {'FLAG' if zh >= 3.5 else ''}")
print("a minimal takeover (5 failures + 1 success + 3 reads = 9 events) changes the volume by 9")
