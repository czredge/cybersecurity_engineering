#!/usr/bin/env python3
"""coverage.py [--today YYYY-MM-DD]: validation and coverage check for the Stage 7 detections in detections.yaml.
Every dependency is checked LIVE (services, rules, fields, data, intel age), not read from the specs. Then: status per detection,
ATT&CK coverage, and alert usefulness from dispositions.csv."""
import csv, datetime as dt, re, subprocess, sys, yaml
TODAY = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else dt.date.today()
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout
def db():
    import psycopg
    return psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres connect_timeout=3")
def q(s):
    with db() as c: return c.execute(s).fetchall()
def chk_store():
    try: n = q("SELECT max(\"@timestamp\")::date FROM logs_auth")[0][0]; return True, f"reachable; newest auth event {n} (static lab store, not live-fed)"
    except Exception as e: return False, f"not reachable: {str(e).splitlines()[0][:70]}"
def chk_auditd():
    pid = re.search(r"pid (\d+)", sh("auditctl -s")); return (bool(pid) and pid[1] != "0"), f"auditd pid {pid[1] if pid else '?'}"
def chk_rules():
    n = sh("auditctl -l").count("-k cron_file"); return n == 7, f"{n}/7 cron_file watches loaded"
def chk_f2():
    return False, "CR-3 open: Stage 5 filter F2 drops cron session records (execution evidence)"
def chk_fail():
    try: n = q("SELECT count(*) FROM logs_auth WHERE event_action='login_failure'")[0][0]; return n > 0, f"{n} login_failure events"
    except Exception: return False, "store not reachable"
def chk_src():
    try: t, nul = q("SELECT count(*), count(*) FILTER (WHERE source_ip IS NULL) FROM logs_auth WHERE event_action IN ('login_failure','login_success')")[0]; return nul == 0, f"source_ip null in {nul}/{t} login events"
    except Exception: return False, "store not reachable"
def chk_access():
    try: d, n = q("SELECT count(DISTINCT \"@timestamp\"::date), count(*) FROM logs_auth WHERE event_action='data_access'")[0]; return d >= 7, f"data_access on {d} day(s), {n} events: not collected continuously"
    except Exception: return False, "store not reachable"
def chk_client():
    try: cols = {r[0] for r in q("SELECT column_name FROM information_schema.columns WHERE table_name='logs_auth'")}; return "client_ip" in cols, "no client_ip column in logs_auth (v6 was tested on an in-memory simulation)" if "client_ip" not in cols else "client_ip present"
    except Exception: return False, "store not reachable"
def chk_intel():
    rows = [r for r in csv.DictReader(open("intel-assessment.csv")) if r["decision"] == "alert"]
    ages = sorted(((TODAY - dt.date.fromisoformat(r["last_seen"])).days, r["value"]) for r in rows)
    old = [f"{v} ({a} d)" for a, v in ages if a > 30]; soon = [f"{v} ({a} d)" for a, v in ages if 20 <= a <= 30]
    return not old, f"{len(rows)} alert indicators; >30 days: {', '.join(old) or 'none'}; 20-30 days: {', '.join(soon) or 'none'}"
CHECKS = dict(store_reachable=chk_store, auditd_running=chk_auditd, cron_rules_loaded=chk_rules, filter_f2_cr3=chk_f2, auth_failures_present=chk_fail,
              source_ip_populated=chk_src, data_access_continuous=chk_access, client_ip_field=chk_client, intel_fresh=chk_intel)
res = {k: f() for k, f in CHECKS.items()}
print(f"# Coverage check · {TODAY} · run {dt.datetime.now():%H:%M:%S}\n\n## Dependencies (live)")
for k, (ok, d) in res.items(): print(f"{'OK  ' if ok else 'FAIL'}  {k:24} {d}")
inv = yaml.safe_load(open("detections.yaml"))
print("\n## Detections")
status = {}
CRIT = {"store_reachable", "auditd_running", "cron_rules_loaded", "client_ip_field"}
for d in inv:
    bad = [x for x in d["depends"] if not res[x][0]]
    s = "NOT BUILT" if not d["depends"] else "BLIND" if any(x in CRIT for x in bad) else "DEGRADED" if bad else "ACTIVE"
    status[d["id"]] = s
    print(f"{s:9}  {d['id']:8} {d['name'][:58]:58} failing: {', '.join(bad) or '-'}")
    print(f"           tests ({d['tests']['date']}): {d['tests']['summary']}")
print("\n## ATT&CK coverage (v20 IDs)")
tech = {}
for d in inv:
    for t in d["attack"]: tech.setdefault(t, []).append(d["id"])
for t, ds in sorted(tech.items()):
    live = [x for x in ds if status[x] == "ACTIVE"]; deg = [x for x in ds if status[x] == "DEGRADED"]
    print(f"{t:10} {', '.join(f'{x} [{status[x]}]' for x in ds)}   → {'covered' if live else 'partial' if deg else 'NOT covered now'}")
print("\n## Alert usefulness (dispositions.csv)")
al = list(csv.DictReader(open("dispositions.csv"))); by = {}
for a in al: by.setdefault(a["rule"], []).append(a["disposition"])
for r, ds in by.items():
    tp = sum(x.startswith("true positive") for x in ds); print(f"{r:8} alerts {len(ds)} · true positive {tp} · other: {', '.join(x for x in ds if not x.startswith('true')) or '-'}")
print(f"all {len(al)} alerts come from 2026-11-03 (1 incident + 1 test): too few to rate any rule's precision")
