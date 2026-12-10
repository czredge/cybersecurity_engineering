#!/usr/bin/env python3
"""reconcile.py SINCE: lines written to the source log since SINCE (ISO, UTC) vs events stored, missing and duplicated (by exact original line)."""
import collections, sys, psycopg
since = sys.argv[1]
src = [l.rstrip("\n") for l in open("/home/student/labs/cybersecurity_engineering/p6v2/sources/auth.log") if l[:23] >= since[:23]]
with psycopg.connect("host=127.0.0.1 port=5545 user=postgres dbname=postgres") as c:
    stored = [r[0] for r in c.execute("SELECT original FROM events WHERE written_ts >= %s::timestamptz", (since + "+00:00",))]
cs, cd = collections.Counter(src), collections.Counter(stored)
missing = sum((cs - cd).values()); dups = sum((cd - cs).values())
print(f"since {since}: written {len(src)} · stored {len(stored)} · missing {missing} · duplicates {dups}")
