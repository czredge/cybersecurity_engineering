#!/usr/bin/env python3
"""test_access.py (LAB ONLY): verify access boundaries with test accounts. Each test: who, what, expected, observed, PASS/FAIL.
Database tests connect directly as each role (TLS, verify-full); API tests use each API key over HTTPS."""
import json, ssl, sys, urllib.request, urllib.error, psycopg
CREDS = json.load(open("pg/.creds")); KEYS = json.load(open("pg/.apikeys"))
TLS = "sslmode=verify-full sslrootcert=tls/ca.crt"
def db(role, pw=None, extra=TLS):
    return psycopg.connect(f"host=127.0.0.1 port=5546 dbname=postgres user={role} password={pw or CREDS[role]} {extra} connect_timeout=3", autocommit=True)
R = []
# v1 of this script left its own test inserts behind (D8), so north's count grew every run and D1 failed on run 3.
# Now: expected counts come from the admin's view of the data, and test rows are removed afterwards.
ADMIN = f"host=127.0.0.1 port=5546 dbname=postgres user=postgres password={open('pg/.adminpw').read().strip()} {TLS}"
with psycopg.connect(ADMIN, autocommit=True) as a:
    a.execute("DELETE FROM siem.events WHERE action = 'test_ingest'")
    EXPECT = dict(a.execute("SELECT tenant, count(*) FROM siem.events GROUP BY 1").fetchall())
def t(tid, who, what, expect, fn):
    try: obs = fn()
    except psycopg.errors.InsufficientPrivilege as e: obs = "denied: " + str(e).splitlines()[0][:60]
    except psycopg.OperationalError as e: obs = "rejected: " + str(e).strip().splitlines()[-1][:70]
    except Exception as e: obs = f"{type(e).__name__}: {str(e)[:60]}"
    ok = expect(obs) if callable(expect) else (str(obs).startswith(expect))
    R.append((tid, who, what, obs, ok)); print(f"{'PASS' if ok else 'FAIL'}  {tid:4} {who:15} {what:46} → {obs}")
def q(role, sql):
    with db(role) as c: return c.execute(sql).fetchall()
def n(role, sql):
    with db(role) as c: return c.execute(sql).rowcount
# --- database: tenant boundaries
t("D1", "analyst_north", "read events: tenants visible", lambda o: o == [("north", EXPECT["north"])], lambda: q("analyst_north", "SELECT tenant, count(*) FROM siem.events GROUP BY 1"))
t("D2", "analyst_south", "read events: tenants visible", lambda o: o == [("south", EXPECT["south"])], lambda: q("analyst_south", "SELECT tenant, count(*) FROM siem.events GROUP BY 1"))
t("D3", "analyst_north", "read south case INC-S007", lambda o: o == [], lambda: q("analyst_north", "SELECT id FROM siem.cases WHERE id = 'INC-S007'"))
t("D4", "analyst_north", "update south case INC-S007", lambda o: o == 0, lambda: n("analyst_north", "UPDATE siem.cases SET status = 'closed' WHERE id = 'INC-S007'"))
t("D5", "manager_north", "read case_summary: tenants visible", lambda o: {r[0] for r in o} == {"north"}, lambda: q("manager_north", "SELECT tenant, status, cases FROM siem.case_summary"))
# --- database: least privilege and evidence integrity
t("D6", "analyst_north", "change an event (tamper with evidence)", "denied", lambda: n("analyst_north", "UPDATE siem.events SET user_name = 'x'"))
t("D7", "analyst_north", "delete events", "denied", lambda: n("analyst_north", "DELETE FROM siem.events"))
t("D8", "ingest_north", "insert a north event", lambda o: o == 1, lambda: n("ingest_north", "INSERT INTO siem.events (tenant, ts, action) VALUES ('north', now(), 'test_ingest')"))
t("D9", "ingest_north", "insert into the south tenant", "denied", lambda: n("ingest_north", "INSERT INTO siem.events (tenant, ts, action) VALUES ('south', now(), 'test_ingest')"))
t("D10", "ingest_north", "read events", "denied", lambda: q("ingest_north", "SELECT count(*) FROM siem.events"))
t("D11", "manager_north", "read raw events", "denied", lambda: q("manager_north", "SELECT count(*) FROM siem.events"))
t("D12", "analyst_north", "delete the audit log", "denied", lambda: n("analyst_north", "DELETE FROM siem.audit_log"))
t("D13", "api_gateway", "read events without SET ROLE", "denied", lambda: q("api_gateway", "SELECT count(*) FROM siem.events"))
# --- database: transport and authentication
t("D14", "analyst_north", "connect without TLS", "rejected", lambda: q("analyst_north", "SELECT 1") if False else db("analyst_north", extra="sslmode=disable").execute("SELECT 1").fetchall())
t("D15", "analyst_north", "connect with a wrong password", "rejected", lambda: db("analyst_north", pw="wrong-password").execute("SELECT 1").fetchall())
# --- API
CTX = ssl.create_default_context(cafile="tls/ca.crt")
def api(path, key=None, scheme="https"):
    req = urllib.request.Request(f"{scheme}://127.0.0.1:8443{path}", headers={"Authorization": f"Bearer {key}"} if key else {})
    try:
        with urllib.request.urlopen(req, context=CTX if scheme == "https" else None, timeout=3) as r: return (r.status, json.load(r))
    except urllib.error.HTTPError as e: return (e.code, json.load(e))
t("A1", "no key", "GET /cases", lambda o: o[0] == 401, lambda: api("/cases"))
t("A2", "k-old-analyst", "GET /cases (key expired 2026-10-01)", lambda o: o[0] == 401, lambda: api("/cases", KEYS["k-old-analyst"]))
t("A3", "k-analyst-north", "GET /cases: tenants visible", lambda o: o[0] == 200 and [r[0] for r in o[1]] == ["INC-0042", "INC-0043"], lambda: api("/cases", KEYS["k-analyst-north"]))
t("A4", "k-analyst-north", "GET /events?user=dana (south user)", lambda o: o == (200, []), lambda: api("/events?user=dana", KEYS["k-analyst-north"]))
t("A5", "k-analyst-south", "GET /cases: tenants visible", lambda o: o[0] == 200 and [r[0] for r in o[1]] == ["INC-S007"], lambda: api("/cases", KEYS["k-analyst-south"]))
t("A6", "k-manager-north", "GET /events?user=alice", lambda o: o[0] == 403, lambda: api("/events?user=alice", KEYS["k-manager-north"]))
t("A7", "k-manager-north", "GET /summary: tenants visible", lambda o: o[0] == 200 and {r[0] for r in o[1]} == {"north"}, lambda: api("/summary", KEYS["k-manager-north"]))
t("A8", "k-analyst-north", "plain HTTP, no TLS", lambda o: "Error" in o or "Remote" in o or "reset" in o.lower() or "closed" in o.lower(), lambda: api("/cases", KEYS["k-analyst-north"], "http"))
# --- audit
def audit():
    with db("auditor") as c: return c.execute("SELECT count(*), count(*) FILTER (WHERE decision LIKE 'deny%'), count(DISTINCT key_id) FROM siem.audit_log").fetchone()
t("L1", "auditor", "audit log: requests, denials, keys", lambda o: o[0] >= 7 and o[1] >= 3, audit)
with psycopg.connect(ADMIN, autocommit=True) as a: a.execute("DELETE FROM siem.events WHERE action = 'test_ingest'")
print(f"\n{sum(r[4] for r in R)}/{len(R)} boundaries hold")
