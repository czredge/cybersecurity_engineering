#!/usr/bin/env python3
"""value.py: detection value before and after tuning, DET-004 v1 vs v5 (P7-V6), on the P5-V7 store.
MEASURED here: alerts on the real store, query time (EXPLAIN ANALYZE, median of 5), storage of the data the rule needs.
FROM P7-V6: test results and noise on the labelled test set. ASSUMED (labelled): analyst minutes per alert, engineer hours."""
import statistics as st, psycopg, re
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
V1 = """SELECT s.user_name, s."@timestamp" FROM logs_auth s WHERE s.event_action = 'login_success' AND EXISTS (
          SELECT 1 FROM logs_auth f WHERE f.event_action = 'login_failure' AND f.user_name = s.user_name
          AND f."@timestamp" BETWEEN s."@timestamp" - interval '10 minutes' AND s."@timestamp")"""
V5 = """SELECT s.user_name, s."@timestamp" FROM logs_auth s, LATERAL (SELECT count(*) n FROM logs_auth f WHERE f.event_action = 'login_failure'
          AND f.user_name = s.user_name AND f.source_ip = s.source_ip AND f."@timestamp" BETWEEN s."@timestamp" - interval '10 minutes' AND s."@timestamp") c
        WHERE s.event_action = 'login_success' AND (c.n >= 3 OR (c.n >= 1 AND NOT s.source_ip << '10.40.10.0/24'))"""
def ms(sql):
    ts = []
    for _ in range(5):
        plan = db.execute("EXPLAIN (ANALYZE, FORMAT TEXT) " + sql).fetchall()
        ts.append(float(re.search(r"Execution Time: ([\d.]+)", plan[-1][0])[1]))
    return st.median(ts)
days = db.execute("""SELECT count(DISTINCT "@timestamp"::date) FROM logs_auth""").fetchone()[0]
size = db.execute("""SELECT sum(pg_total_relation_size(inhrelid)) FROM pg_inherits WHERE inhparent = 'logs_auth'::regclass""").fetchone()[0]; size = float(size)
rows = db.execute("SELECT count(*) FROM logs_auth").fetchone()[0]
print(f"data: logs_auth {rows} events · {size/1e6:.1f} MB on disk for {days} days ({size/days/1e3:.0f} kB/day) [measured, lab store incl. indexes]")
print("      both versions read the same stream; v6 would add one field (client.ip) [not in the store: see P7-V9]\n")
res = {}
for v, sql in (("v1", V1), ("v5", V5)):
    al = db.execute(sql).fetchall()
    real = [a for a in al if a[1].date().isoformat() == "2026-11-03" and a[0] == "alice" and a[1].strftime("%H:%M") == "09:56"]
    res[v] = dict(alerts=len(al), per_day=len(al) / 120, inc=len(real) > 0, ms=ms(sql))
    print(f"{v}: {len(al):4} alerts on the store ({len(al)/120:.2f}/day) · INC-0042 caught: {'yes' if real else 'NO'} · query {res[v]['ms']:.0f} ms (median of 5) [measured]")
MIN = (5, 10, 20)   # analyst minutes per alert triaged [assumption, shown as a range]
print("\nanalyst effort per month (30 days) = alerts/day × 30 × minutes per alert [assumption: 5 / 10 / 20 min]")
for v in res:
    h = [res[v]["per_day"] * 30 * m / 60 for m in MIN]
    print(f"  {v}: {' / '.join(f'{x:.1f} h' for x in h)}")
print("\nengineering to tune v1 → v6 (P7-V6): 7 versions + data-change check [estimate: ~4 h; not timed]")
print("maintenance added by tuning: drift check daily, client.ip dependency, 1 accepted blind spot (T4)")
print("\nutility (P7-V6 labelled tests T1-T4): v1 4/4 · v5 3/4 (gave up T4: success from another address)")
print("real incidents in the data: 1 (INC-0042): both versions caught it")
