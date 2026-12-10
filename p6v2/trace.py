#!/usr/bin/env python3
"""trace.py: write one sshd login line and follow it through every layer: written -> collected -> processed -> stored -> alert -> case.
  python3 trace.py [SOURCE_IP] [--timeout S]"""
import datetime as dt, random, sys, time, json, urllib.request, psycopg
ip = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "127.0.0.77"
TO = float(sys.argv[sys.argv.index("--timeout") + 1]) if "--timeout" in sys.argv else 60
port = random.randint(40000, 60000); now = dt.datetime.now(dt.timezone.utc)
line = f"{now.isoformat(timespec='milliseconds')} vetsrv01 sshd[{random.randint(1000, 9999)}]: Accepted publickey for vetadmin from {ip} port {port} ssh2: ED25519 SHA256:labkey"
open("sources/auth.log", "a").write(line + "\n")
print(f"trace port-{port}  vetadmin from {ip}")
DSN = "host=127.0.0.1 port=5545 user=postgres dbname=postgres connect_timeout=2"
t0 = time.time(); row = None
while time.time() - t0 < TO:
    try:
        with psycopg.connect(DSN) as c:
            row = c.execute("""SELECT e.written_ts, e.observed_ts, e.processed_ts, e.stored_ts, a.alert_ts, i.added_ts, i.case_id, e.id FROM events e
                LEFT JOIN alerts a ON a.event_id = e.id LEFT JOIN case_items i ON i.alert_id = a.id WHERE e.trace = %s""", (f"port-{port}",)).fetchone()
        if row and (row[5] or ip == "127.0.0.9"): break
    except psycopg.OperationalError: pass
    time.sleep(0.2)
if not row: print(f"NOT STORED after {TO:.0f} s"); sys.exit(1)
names = ["written", "collected", "processed", "stored", "alert", "case"]
prev = row[0]
for n, v in zip(names, row[:6]):
    if v is None: print(f"{n:10} —"); continue
    print(f"{n:10} {v.astimezone():%H:%M:%S.%f}"[:-3] + f"  +{(v - prev).total_seconds() * 1000:7.0f} ms   total {(v - row[0]).total_seconds():6.2f} s"); prev = v
if row[6]:
    out = json.load(urllib.request.urlopen(f"http://127.0.0.1:8088/case?id={row[6]}"))
    print(f"search API /case?id={row[6]}: {out['case'][1]!r}, {len(out['timeline'])} item(s); latest: {out['timeline'][-1]['note']}")
