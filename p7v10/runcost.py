#!/usr/bin/env python3
"""runcost.py: platform cost of running DET-004 as scheduled (every 5 min over the last 15 min = 288 runs/day), v1 vs v5,
without and with a supporting index. The index is created for the test and DROPPED afterwards (the store is left as found).
Measured with EXPLAIN ANALYZE, median of 5, on the lab store (laptop-class container; absolute numbers won't transfer)."""
import statistics as st, re, psycopg
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres", autocommit=True); db.execute("SET TIME ZONE 'America/New_York'")
W = """s."@timestamp" BETWEEN '2026-11-03 09:50' AND '2026-11-03 10:05' AND """
V1 = f"""SELECT s.user_name FROM logs_auth s WHERE {W} s.event_action = 'login_success' AND EXISTS (SELECT 1 FROM logs_auth f
         WHERE f.event_action = 'login_failure' AND f.user_name = s.user_name AND f."@timestamp" BETWEEN s."@timestamp" - interval '10 minutes' AND s."@timestamp")"""
V5 = f"""SELECT s.user_name FROM logs_auth s, LATERAL (SELECT count(*) n FROM logs_auth f WHERE f.event_action = 'login_failure' AND f.user_name = s.user_name
         AND f.source_ip = s.source_ip AND f."@timestamp" BETWEEN s."@timestamp" - interval '10 minutes' AND s."@timestamp") c
         WHERE {W} s.event_action = 'login_success' AND (c.n >= 3 OR (c.n >= 1 AND NOT s.source_ip << '10.40.10.0/24'))"""
def ms(sql):
    t = []
    for _ in range(5):
        p = db.execute("EXPLAIN (ANALYZE) " + sql).fetchall(); t.append(float(re.search(r"Execution Time: ([\d.]+)", p[-1][0])[1]))
    return st.median(t)
def report(tag):
    for v, sql in (("v1", V1), ("v5", V5)):
        m = ms(sql); n = len(db.execute(sql).fetchall())
        print(f"{tag:14} {v}: {m:8.2f} ms per run · {n} alert(s) in the 09:50-10:05 window · {m*288/1000:6.2f} s/day at 288 runs [measured]")
report("no index")
db.execute("""CREATE INDEX p7v10_auth_user_action_ts ON logs_auth (user_name, event_action, "@timestamp")""")
idx = db.execute("""SELECT sum(pg_relation_size(indexrelid)) FROM pg_index WHERE indexrelid::regclass::text LIKE 'logs_auth%p7v10%' OR indexrelid::regclass::text LIKE '%user_name_event_action%'""").fetchone()[0] or 0
idx2 = db.execute("""SELECT sum(pg_relation_size(c.oid)) FROM pg_class c WHERE c.relkind = 'i' AND c.relname LIKE '%user_name_event_action%'""").fetchone()[0] or 0
report("with index")
print(f"index size: {float(idx2)/1e6:.2f} MB for 121 days [measured]")
db.execute("DROP INDEX p7v10_auth_user_action_ts")
print("index dropped: store left as found")
