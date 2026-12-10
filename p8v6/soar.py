#!/usr/bin/env python3
"""soar.py ALERTS.jsonl [--fail SOURCE]: lab response automation for ExampleVet.
For each alert: stable ID (idempotent) → ENRICH (asset, intel, change records, test register, account baseline; each source can
fail on its own) → DECIDE (explained by a confirmed test or change record, or needs a case) → GROUP into cases → PROPOSE playbook
actions. Read-only actions run automatically; anything that changes a system waits for a named human approval (approve.py).
State lives in cases.db (SQLite). --fail intel|db simulates that enrichment source being down."""
import csv, datetime as dt, hashlib, json, re, sqlite3, sys
P = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")); UTC = dt.timezone.utc
FAIL = sys.argv[sys.argv.index("--fail") + 1] if "--fail" in sys.argv else ""
db = sqlite3.connect("cases.db"); db.executescript("""
CREATE TABLE IF NOT EXISTS alerts(id TEXT PRIMARY KEY, received TEXT, raw TEXT, decision TEXT, reason TEXT, case_id TEXT, enrich TEXT, incomplete TEXT);
CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, key TEXT, opened TEXT, severity TEXT, title TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS actions(id INTEGER PRIMARY KEY, case_id TEXT, action TEXT, kind TEXT, status TEXT, approver TEXT, decided TEXT, UNIQUE(case_id, action));
CREATE TABLE IF NOT EXISTS retries(alert_id TEXT, source TEXT, error TEXT, at TEXT, done INTEGER DEFAULT 0, UNIQUE(alert_id, source));""")
now = lambda: dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
# ---------------- enrichers: each returns a dict or raises ----------------
assets = {r["host_name"]: r for r in csv.DictReader(open("context/assets.csv"))}
def e_asset(a):
    h = {"vm": "vetsrv01"}.get(a["host"], a["host"]); r = assets.get(h)
    return {"asset": h, "criticality": r["criticality"] if r else "unknown", "stand_in": a["host"] == "vm"}
def e_intel(a):
    if FAIL == "intel": raise IOError("intel feed unavailable (simulated outage)")
    intel = {r["value"]: r for r in csv.DictReader(open("context/intel-assessment.csv"))}
    v = a.get("source") or a.get("indicator"); r = intel.get(v)
    return {"intel": f"{r['sources']} conf {r['max_confidence']} last seen {r['last_seen']}" if r else "no match"} if v else {"intel": "n/a"}
def e_change(a):
    if FAIL == "change": raise IOError("change-record system unavailable (simulated outage)")
    t = P(a["time"]); paths = set(a.get("paths", "").split(";")) - {""}
    hit = [c["id"] for c in csv.DictReader(open("context/change_records.csv")) if c["path"] in paths and P(c["start"]) <= t <= P(c["end"])]
    return {"change": hit[0] if hit else None}
def e_test(a):
    t = P(a["time"]); out = {"test_window": None, "test_confirmed": None}
    for r in csv.DictReader(open("context/test-register.csv")):
        if not (P(r["start"]) <= t <= P(r["end"])): continue
        out["test_window"] = out["test_window"] or r["id"]
        why = None
        if r["marker"] and r["marker"] in a.get("paths", ""): why = f"path marker '{r['marker']}'"
        elif r["caselog"]:
            # v2: the NEAREST line, preferring one at or just after the alert (the case log is written after each step).
            #     v1 took the first line within 2 s, so P9 at 13:53:48 was cited as "13:53:46 POS P8".
            best = None
            for l in open(r["caselog"]):
                m = re.match(r"(\d\d:\d\d:\d\d) ", l)
                if not m: continue
                d = (P(a["time"][:11] + m[1] + a["time"][19:]) - t).total_seconds()
                if -2 <= d <= 2 and (best is None or (d < 0, abs(d)) < (best[0] < 0, abs(best[0]))): best = (d, l)
            if best: why = f"case log line '{best[1].strip()[:40]}'"
        if why: out.update(test_confirmed=r["id"], test_evidence=why); break
    return out
def e_account(a):
    if FAIL == "db": raise ConnectionError("log store unreachable (simulated outage)")
    if not a.get("source") or not a.get("user"): return {"account_seen_from_source_before": "n/a"}
    import psycopg
    with psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres connect_timeout=3") as c:
        n = c.execute("""SELECT count(*) FROM logs_auth WHERE user_name=%s AND source_ip=%s AND event_action='login_success' AND "@timestamp" < %s::timestamptz - interval '1 day'""",
                      (a["user"], a["source"], a["time"])).fetchone()[0]
    return {"account_seen_from_source_before": n}
ENRICH = [("asset", e_asset), ("intel", e_intel), ("change", e_change), ("test", e_test), ("account", e_account)]
def enrich(a, aid, only=None):
    e, inc = {}, []
    for name, f in ENRICH:
        if only and name not in only: continue
        try: e.update(f(a))
        except Exception as x:
            inc.append(name); db.execute("INSERT OR IGNORE INTO retries(alert_id, source, error, at) VALUES (?,?,?,?)", (aid, name, str(x)[:80], now()))
    return e, inc
# ---------------- decide, group, act ----------------
SEV = {"critical": 4, "high": 3, "medium": 2, "low": 1}
def entity(a): return a.get("source") or a.get("indicator") or f"{a['host']}:{a.get('user')}"
def decide(a, e, inc=()):
    if e.get("change"): return "explained", f"change record {e['change']}"
    # v2: if a source that could EXPLAIN the alert is down, hold it and retry. v1 opened CASE-0007 during the change-record
    #     outage, stating "no change record explains it" about our own eradication (CHG-0108).
    if {"change", "test"} & set(inc): return "held", f"enrichment incomplete ({', '.join(inc)}): retry before deciding"
    if e.get("test_confirmed"): return "explained", f"test {e['test_confirmed']} confirmed by {e['test_evidence']}"
    if e.get("test_window"): return "case", f"inside test window {e['test_window']} but NOT confirmed (no marker, no case-log match)"
    return "case", "no change record or registered test explains it"
PLAY = {"R1": [("collect crontab + audit records for the path", "read-only")],
        "R2": [("look up source in intel and the other rules", "read-only"), ("block source at the firewall", "change")],
        "R3": [("disable the account's sessions and force a password reset", "change")],
        "R4": [("pivot: everything this indicator touched", "read-only")],
        "R5": [("disable the account's sessions and force a password reset", "change"), ("block source at the firewall", "change")]}
def open_case(a):
    cid = None
    t = P(a["time"]); key = entity(a)
    row = db.execute("SELECT c.id, c.opened, c.severity FROM cases c WHERE c.key=? AND c.status != 'closed' ORDER BY c.opened DESC LIMIT 1", (key,)).fetchone()
    if row and abs((t - P(row[1])).total_seconds()) <= 1800:
        cid = row[0]
        if SEV[a.get("severity", "high")] > SEV[row[2]]: db.execute("UPDATE cases SET severity=? WHERE id=?", (a.get("severity", "high"), cid))
    else:
        cid = f"CASE-{db.execute('SELECT count(*)+1 FROM cases').fetchone()[0]:04d}"
        db.execute("INSERT INTO cases VALUES (?,?,?,?,?,?)", (cid, key, t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), a.get("severity", "high"), f"{a['rule']}: {key}", "open"))
        opened.append(cid)
    for act, kind in PLAY.get(a["rule"][:2], []):
        db.execute("INSERT OR IGNORE INTO actions(case_id, action, kind, status) VALUES (?,?,?,?)",
                   (cid, act, kind, "done (automatic)" if kind == "read-only" else "awaiting approval"))
    return cid
def held(): return db.execute("SELECT count(*) FROM alerts WHERE decision='held'").fetchone()[0]
new = dup = expl = 0; opened = []
if __name__ != '__main__': sys.argv = sys.argv[:1] + ['/dev/null']
for line in open(sys.argv[1]):
    a = json.loads(line); aid = hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()[:16]
    if db.execute("SELECT 1 FROM alerts WHERE id=?", (aid,)).fetchone(): dup += 1; continue
    new += 1; e, inc = enrich(a, aid); d, why = decide(a, e, inc); cid = None
    if d == "case":
        cid = open_case(a)
    elif d == "explained": expl += 1
    db.execute("INSERT INTO alerts VALUES (?,?,?,?,?,?,?,?)", (aid, now(), json.dumps(a), d, why, cid, json.dumps(e, default=str), ",".join(inc)))
db.commit()
if __name__ == "__main__": print(f"{sys.argv[1]}: {new} new alert(s), {dup} already seen · explained {expl} · held {held()} · cases opened {len(opened)}" + (f" · simulated outage: {FAIL}" if FAIL else ""))
