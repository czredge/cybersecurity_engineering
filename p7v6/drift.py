#!/usr/bin/env python3
"""drift.py: data-change check for DET-004's inputs. Daily distinct source.ip for logins and the share from one address.
Run on the original data and on the --proxy simulation (same rule as tune.py: from 2026-10-20 source.ip = proxy 10.40.10.5)."""
import sys, collections, datetime as dt, psycopg
PROXY = "--proxy" in sys.argv; CUT = dt.date(2026, 10, 20)
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
day = collections.defaultdict(collections.Counter)
for t, ip in db.execute("""SELECT "@timestamp", host(source_ip) FROM logs_auth WHERE synthetic AND event_action IN ('login_failure','login_success')"""):
    d = t.date(); day[d]["10.40.10.5" if PROXY and d >= CUT else ip] += 1
prev = None
for d in sorted(day):
    c = day[d]; n = len(c); top = c.most_common(1)[0][1] / sum(c.values())
    flag = prev is not None and (n < prev / 4 or top > 0.5)
    if flag or d in (min(day), CUT - dt.timedelta(days=1), max(day)):
        print(f"{d}  logins {sum(c.values()):3}  distinct sources {n:2}  top source share {top:4.0%}" + ("   ← DATA CHANGE: source.ip no longer identifies the client" if flag and (prev or 0) >= 4 * n else ""))
    if flag and prev and prev >= 4 * n: break
    prev = n
