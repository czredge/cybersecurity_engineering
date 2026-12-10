"""setup_streams.py (LAB ONLY): three 'data streams' as PostgreSQL tables partitioned by day (one partition per UTC day,
like an Elasticsearch data stream's backing indices). 120 days of SYNTHETIC history (seeded, fictional) plus the 302 real
lab events from P5-V5 on the last day."""
import json, random, psycopg
from datetime import date, datetime, timedelta, timezone
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
FIRST, LAST = date(2026, 7, 7), date(2026, 11, 3)                     # 120 days
STREAMS = {"logs_auth": 150, "logs_web": 1500, "logs_dns": 800}       # synthetic events per day
COLS = '"@timestamp" timestamptz NOT NULL, event_id text NOT NULL, host_name text, source_ip inet, user_name text, event_action text, url_path text, http_status int, dns_question text, synthetic boolean NOT NULL, original text'
rnd = random.Random(20261103)
with psycopg.connect(DSN, autocommit=True) as c:
    for s in STREAMS:
        c.execute(f"DROP TABLE IF EXISTS {s} CASCADE")
        c.execute(f'CREATE TABLE {s} ({COLS}) PARTITION BY RANGE ("@timestamp")')
        d = FIRST
        while d <= LAST + timedelta(days=1):                           # include tomorrow's partition: writes never fail at midnight
            c.execute(f"CREATE TABLE {s}_{d:%Y_%m_%d} PARTITION OF {s} FOR VALUES FROM ('{d}') TO ('{d + timedelta(days=1)}')"); d += timedelta(days=1)
    for s, per_day in STREAMS.items():
        with c.cursor().copy(f'COPY {s} ("@timestamp", event_id, host_name, source_ip, user_name, event_action, url_path, http_status, dns_question, synthetic) FROM STDIN') as cp:
            d = FIRST; n = 0
            while d <= LAST:
                for i in range(per_day):
                    ts = datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(seconds=rnd.randrange(86400))
                    n += 1; eid = f"syn-{s}-{n}"
                    if s == "logs_auth": row = (ts, eid, "vetsrv01", f"10.40.10.{rnd.randrange(20, 40)}", rnd.choice(["alice", "bob", "carol", "vetadmin"]), rnd.choice(["ssh_login", "login_success", "login_failure"]), None, None, None, True)
                    elif s == "logs_web": row = (ts, eid, "vetapp01", f"10.40.10.{rnd.randrange(20, 40)}", None, None, rnd.choice(["/login", "/search", "/booking", "/static/app.css"]), rnd.choice([200, 200, 200, 302, 401, 404]), None, True)
                    else: row = (ts, eid, "router01", f"10.40.10.{rnd.randrange(20, 40)}", None, None, None, None, rnd.choice(["booking.examplevet.example", "updates.example", "mail.example.com", "cdn.example.net"]), True)
                    cp.write_row(row)
                d += timedelta(days=1)
    real = [json.loads(l) for l in open("/home/student/labs/cybersecurity_engineering/p5v5/enriched.jsonl")]
    k = {"logs_auth": 0, "logs_web": 0, "logs_dns": 0}
    for i, e in enumerate(real):
        ds = e["event.dataset"]
        s = "logs_dns" if ds == "syslog.dnsmasq" else "logs_web" if "nginx" in ds or "werkzeug" in ds else "logs_auth" if ds in ("sshd.auth", "p5v1.portal.events") else None
        if not s: continue
        c.execute(f'INSERT INTO {s} VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,false,%s)',
                  (e["@timestamp"], f"lab-{i}", e.get("host.name"), e.get("source.ip"), e.get("user.name"), e.get("event.action"), e.get("url.path"),
                   e.get("http.response.status_code"), e.get("dns.question.name"), e["event.original"][:500])); k[s] += 1
    print("real lab events loaded:", k)
    for s in STREAMS:
        n, parts, size = c.execute(f"""SELECT (SELECT count(*) FROM {s}), (SELECT count(*) FROM pg_inherits WHERE inhparent='{s}'::regclass),
                                  pg_size_pretty((SELECT sum(pg_total_relation_size(inhrelid)) FROM pg_inherits WHERE inhparent='{s}'::regclass))""").fetchone()
        print(f"{s:<10} {n:>7} rows  {parts:>3} daily partitions  {size}")
