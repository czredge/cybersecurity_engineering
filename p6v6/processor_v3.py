#!/usr/bin/env python3
"""processor.py: processing. Reads the gateway's output, parses sshd lines, enriches with asset and identity context, stores in PostgreSQL.
  python3 processor.py v1|v2
v1 skips a batch if the database write fails (the first version I wrote). v2 keeps its read offset until the write commits, and retries.
v3 (P6-V6): one persistent connection instead of one per batch, and COPY instead of executemany. Profiling v2 at 10,000 lines/s
showed store() taking ~80% of its working time: 1,501 connects (7.1 s) and executemany (9.5 s) for ~150,000 events."""
import csv, datetime as dt, json, os, re, sys, time, psycopg
V = sys.argv[1] if len(sys.argv) > 1 else "v2"
SRC, OFF = "run/gateway.jsonl", "run/processor.offset"
DSN = "host=127.0.0.1 port=5545 user=postgres dbname=postgres connect_timeout=2"
ASSETS = {r["ip"]: r for r in csv.DictReader(open("assets.csv"))}
IDS = {r["user"]: r for r in csv.DictReader(open("identities-2026-11-03.csv"))}
RX = re.compile(r"^(?P<ts>\S+) (?P<host>\S+) sshd\[\d+\]: Accepted (?P<m>\S+) for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)")
ns = lambda n: dt.datetime.fromtimestamp(int(n) / 1e9, dt.timezone.utc)
def rows(line):
    for rl in json.loads(line).get("resourceLogs", []):
        for sl in rl.get("scopeLogs", []):
            for r in sl.get("logRecords", []):
                body = r["body"]["stringValue"]; m = RX.match(body)
                if not m: continue
                u = IDS.get(m["user"], {}); a = ASSETS.get(m["ip"], {})
                yield (f"port-{m['port']}", m["ts"], "sshd.auth", m["user"], m["ip"], int(m["port"]), m["host"],
                       u.get("privileged") == "yes", u.get("status"), body, m["ts"], ns(r["observedTimeUnixNano"]), dt.datetime.now(dt.timezone.utc))
CONN = None
def store(batch):
    global CONN
    try:
        if CONN is None or CONN.closed: CONN = psycopg.connect(DSN)
        with CONN.cursor() as cur, cur.copy("""COPY events (trace, ts, event_dataset, user_name, source_ip, source_port, host_name,
                user_privileged, user_status, original, written_ts, observed_ts, processed_ts) FROM STDIN""") as cp:
            for r in batch: cp.write_row(r)
        CONN.commit()
    except psycopg.OperationalError:
        CONN = None; raise                      # the v2 retry loop below waits and tries again with a fresh connection
off = int(open(OFF).read()) if os.path.exists(OFF) else 0
print(f"processor {V} from offset {off}", flush=True)
while True:
    if not os.path.exists(SRC): time.sleep(0.1); continue
    with open(SRC) as f:
        f.seek(off); line = f.readline()
    if not line.endswith("\n"): time.sleep(0.05); continue
    batch = list(rows(line))
    while True:
        try:
            if batch: store(batch)
            break
        except psycopg.OperationalError as e:
            print(f"{dt.datetime.now():%H:%M:%S} store failed: {str(e).splitlines()[0][:80]}", flush=True)
            if V == "v1": print(f"  skipped {len(batch)} events", flush=True); break
            time.sleep(1)
    off += len(line.encode())
    with open(OFF + ".tmp", "w") as f: f.write(str(off))     # v2 truncated the offset file and then wrote it: a crash in between
    os.replace(OFF + ".tmp", OFF)                              # restarts from 0 and re-stores everything. Write, then rename atomically.
