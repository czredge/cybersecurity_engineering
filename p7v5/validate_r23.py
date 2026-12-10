#!/usr/bin/env python3
"""validate_r23.py: boundary and edge tests for R2 (threshold) and R3 (sequence) from P7-V4, on labelled SYNTHETIC fixtures
in schema validation (P5-V7 store), plus a missing-telemetry test on the real INC-0042 data. Same SQL as P7-V4 rules.py."""
import datetime as dt, psycopg
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres", autocommit=True)
db.execute("SET TIME ZONE 'America/New_York'")
R2 = """SELECT host(source_ip), max(c) FROM (SELECT source_ip, count(*) OVER (PARTITION BY source_ip ORDER BY "@timestamp"
        RANGE BETWEEN interval '60 seconds' PRECEDING AND CURRENT ROW) c FROM {t} WHERE event_action = 'login_failure') x WHERE c >= 10 GROUP BY 1"""
R3 = """WITH s AS (SELECT user_name, source_ip, "@timestamp" AS t FROM {t} WHERE event_action = 'login_success')
    SELECT s.user_name, host(s.source_ip),
      (SELECT count(*) FROM {t} f WHERE f.user_name = s.user_name AND f.source_ip = s.source_ip AND f.event_action = 'login_failure' AND f."@timestamp" BETWEEN s.t - interval '60 seconds' AND s.t) fails,
      (SELECT count(*) FROM {t} d WHERE d.user_name = s.user_name AND d.source_ip = s.source_ip AND d.event_action = 'data_access' AND d."@timestamp" BETWEEN s.t AND s.t + interval '120 seconds') reads
    FROM s"""
db.execute("DROP SCHEMA IF EXISTS validation CASCADE; CREATE SCHEMA validation")
db.execute("""CREATE TABLE validation.auth ("@timestamp" timestamptz, source_ip inet, user_name text, event_action text, fixture text)""")
T = dt.datetime(2026, 11, 5, 3, 0, tzinfo=dt.timezone(dt.timedelta(hours=-5)))
def ev(case, sec, ip, user, action): db.execute("INSERT INTO validation.auth VALUES (%s,%s,%s,%s,%s)", (T + dt.timedelta(seconds=sec, minutes=10 * case[1]), ip, user, action, case[0]))
# (id, slot) → each case 10 minutes apart so they can't interfere
CASES = []
def case(cid, slot, rule, expect, desc): CASES.append((cid, rule, expect, desc)); return (cid, slot)
c = case("B1", 0, "R2", True,  "10 failures in 54 s, one source");                        [ev(c, 6 * i, "192.0.2.51", "t-b1", "login_failure") for i in range(10)]
c = case("B2", 1, "R2", False, "9 failures in 30 s");                                     [ev(c, 3 * i, "192.0.2.52", "t-b2", "login_failure") for i in range(9)]
c = case("B3", 2, "R2", False, "10 failures over 61.2 s (slow)");                         [ev(c, 6.8 * i, "192.0.2.53", "t-b3", "login_failure") for i in range(10)]
c = case("B4", 3, "R2", False, "20 failures in 60 s from 10 sources (2 each)");           [ev(c, 3 * i, f"192.0.2.{60 + i % 10}", "t-b4", "login_failure") for i in range(20)]
for cid, slot, d, read_at, ip2, exp in [("S1", 4, "5 failures → success → read at +119 s", 119, None, True),
                                        ("S2", 5, "5 failures → success → read at +121 s", 121, None, False),
                                        ("S3", 6, "4 failures → success → read", 30, None, False),
                                        ("S4", 7, "failures from A, success + read from B", 30, "203.0.113.84", False)]:
    c = case(cid, slot, "R3", exp, d); n = 4 if cid == "S3" else 5
    [ev(c, 5 * i, "203.0.113.80", f"t-{cid.lower()}", "login_failure") for i in range(n)]
    ev(c, 5 * n, ip2 or "203.0.113.80", f"t-{cid.lower()}", "login_success"); ev(c, 5 * n + read_at, ip2 or "203.0.113.80", f"t-{cid.lower()}", "data_access")
r2 = {ip: n for ip, n in db.execute(R2.format(t="validation.auth"))}
r3 = {u: (f, r) for u, ip, f, r in db.execute(R3.format(t="validation.auth")) if f >= 5 and r >= 1}
ok = 0
for cid, rule, expect, desc in CASES:
    if rule == "R2":
        ips = {x[0] for x in db.execute("SELECT DISTINCT host(source_ip) FROM validation.auth WHERE fixture = %s", (cid,))}
        got = any(i in r2 for i in ips); detail = f"max {max([r2[i] for i in ips if i in r2], default=0)}" if got else ""
    else:
        got = f"t-{cid.lower()}" in r3; detail = ""
    good = got == expect; ok += good
    note = {"B3": "  ← by design; a slow attack stays under it (known limitation)", "B4": "  ← by design; distributed guessing is a blind spot", "S4": "  ← by design; source change is a blind spot"}.get(cid, "")
    print(f"{'PASS' if good else 'FAIL'}  {rule} {cid}  should {'alert' if expect else 'not alert':9}  {'alert' if got else 'none':5}  {desc}{note}")
print(f"\n{ok}/{len(CASES)} boundary cases as expected (synthetic fixtures, schema validation)\n")
# Missing telemetry: the real INC-0042 data, with and without the data_access events (as if a filter dropped them)
db.execute("CREATE TABLE validation.auth_no_access AS SELECT * FROM logs_auth WHERE event_action IS DISTINCT FROM 'data_access'")
for name, t in [("logs_auth (all events)", "logs_auth"), ("data_access events dropped", "validation.auth_no_access")]:
    hits = [(u, ip, f, r) for u, ip, f, r in db.execute(R3.format(t=t)) if f >= 5 and r >= 1]
    print(f"R3 on {name:28} → {len(hits)} alert(s)" + (f": {hits[0][0]} from {hits[0][1]}, {hits[0][2]} failures, {hits[0][3]} reads" if hits else ""))
n = db.execute("SELECT count(*) FROM logs_auth WHERE event_action = 'data_access'").fetchone()[0]
print(f"   only {n} of {db.execute('SELECT count(*) FROM logs_auth').fetchone()[0]} auth events are data_access; losing them silently disables R3")
