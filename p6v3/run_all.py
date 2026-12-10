#!/usr/bin/env python3
"""run_all.py: re-run every investigation query through the database API (psycopg) and write out/api-run.txt.
The investigation is re-runnable by someone else: same queries, same data, same answers."""
import glob, time, psycopg
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
out = []
with psycopg.connect(DSN) as c:
    for f in sorted(glob.glob("queries/q*.sql")):
        if "-v1" in f or "-v2.sql" in f and "pivot" not in f: continue
        sql = open(f).read(); t = time.perf_counter(); cur = c.execute(sql); rows = cur.fetchall()
        out.append(f"{f}: {len(rows)} rows in {1000 * (time.perf_counter() - t):.1f} ms; first: {rows[0] if rows else '—'}")
open("out/api-run.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
