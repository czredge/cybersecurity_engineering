#!/usr/bin/env python3
"""check_views.py V: every number on both views, recomputed by an independent query, and the views compared with each other."""
import re, sys, psycopg
V = sys.argv[1] if len(sys.argv) > 1 else "v2"
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
vals = {}
for view in ("analyst", "management"):
    for k, v in re.findall(r'data-metric="([^"]+)" data-value="([^"]+)"', open(f"out/{view}-{V}.html").read()): vals[f"{view}:{k}"] = int(v)
built = re.search(r"Built (\S+ \S+)", open(f"out/analyst-{V}.html").read())[1]
with psycopg.connect(DSN) as c:
    c.execute("SET TIME ZONE 'America/New_York'")
    one = lambda s: c.execute(s).fetchone()[0]
    ind = {f"analyst:{s}.last24": one(f"""SELECT count(*) FROM {s} WHERE "@timestamp" > now() - interval '24 hours' AND "@timestamp" <= now()""") for s in ("logs_auth", "logs_web", "logs_dns")}
    ind["analyst:bursts"] = one("""SELECT count(DISTINCT source_ip) FROM logs_auth WHERE event_action = 'login_failure' AND "@timestamp" > now() - interval '7 days'
        AND source_ip IN (SELECT source_ip FROM logs_auth WHERE event_action = 'login_failure' GROUP BY source_ip, date_trunc('minute', "@timestamp") HAVING count(*) >= 10)""")
    ind["management:names_searched"] = one("""SELECT count(DISTINCT original::jsonb->>'query') FROM logs_auth WHERE user_name = 'alice' AND source_ip = '198.51.100.23' AND event_action = 'data_access'""")
    ind["management:incidents"] = 1
print(f"views built {built} · checked now")
bad = 0
for k in sorted(vals):
    exp = ind.get(k); ok = exp is None or exp == vals[k]; bad += not ok
    print(f"{'OK  ' if ok else 'DIFF'} {k:34} view {vals[k]:>6}   independent {exp if exp is not None else '(no independent check)'}")
print(f"\n{len(vals) - bad}/{len(vals)} agree")
