#!/usr/bin/env python3
"""rules.py: five kinds of detection logic, each on the scenario it fits. Real data: out/cron-events.jsonl (this lab) and the
P5-V7 store (logs_auth, logs_dns: INC-0042 and the Stage 5 exfil test, plus generated background history).
  R1 single event + exclusions   DET-001 new/changed cron job
  R2 threshold                   ≥ 10 failed logins from one source in 60 s
  R3 sequence                    ≥ 5 failures → success → data access, same user and source, within 2 min
  R4 indicator match             P7-V2 'alert' indicators; domains match their subdomains
  R5 correlation                 R3 alerts whose source is also an intel indicator → raise severity"""
import csv, datetime as dt, json, psycopg
P = lambda s: dt.datetime.fromisoformat(s)
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
alerts = []
def alert(rule, when, sev, **kw): alerts.append(dict(rule=rule, time=str(when)[:19], severity=sev, **kw))

# R1 single event with exclusions (package manager; approved change records)
# v2: one change = all cron events of one process. v1 judged events one by one: crontab's temporary file and its final file
#     gave two alerts, and the approved change still alerted on sed's temporary file (only the final rename matched the record).
CRON = ("/etc/crontab", "/etc/cron.d/", "/etc/cron.hourly/", "/etc/cron.daily/", "/etc/cron.weekly/", "/etc/cron.monthly/", "/var/spool/cron/")
WRITES = {"openat", "rename", "chown", "fchown", "chmod", "fchmod", "unlink", "unlinkat", "fsetxattr"}
chg = list(csv.DictReader(open("change_records.csv")))
groups = {}
for e in map(json.loads, open("out/cron-events.jsonl")):
    p = e["file.path"] or ""
    if e["event.action"] not in WRITES or not p.startswith(CRON) or p.endswith("/"): continue
    groups.setdefault(e["process.pid"], []).append(e)
for pid, es in groups.items():
    if es[0]["process.executable"] == "/usr/bin/dpkg": continue                                  # package manager
    t = P(es[0]["@timestamp"])
    renames = [e["file.path"] for e in es if e["event.action"] == "rename"]
    final = sorted(set(renames)) if renames else sorted({e["file.path"] for e in es})          # write-to-temp-then-rename → the destination
    if all(any(f == c["path"] and P(c["start"]) <= t <= P(c["end"]) for c in chg) for f in final): continue   # approved change
    alert("R1 cron change", t, "high", user=es[0]["user.id"], process=es[0]["process.executable"], paths=";".join(final), events=len(es))

# R2 threshold
for ip, first, n in db.execute("""SELECT host(source_ip), min("@timestamp"), max(c) FROM (
        SELECT source_ip, "@timestamp", count(*) OVER (PARTITION BY source_ip ORDER BY "@timestamp" RANGE BETWEEN interval '60 seconds' PRECEDING AND CURRENT ROW) c
        FROM logs_auth WHERE event_action = 'login_failure') x WHERE c >= 10 GROUP BY 1"""):
    alert("R2 brute force (threshold)", first, "medium", source=ip, max_failures_in_60s=n)

# R3 sequence
for u, ip, fails, ok_t, reads in db.execute("""
    WITH s AS (SELECT user_name, source_ip, "@timestamp" AS t FROM logs_auth WHERE event_action = 'login_success')
    SELECT s.user_name, host(s.source_ip),
      (SELECT count(*) FROM logs_auth f WHERE f.user_name = s.user_name AND f.source_ip = s.source_ip AND f.event_action = 'login_failure' AND f."@timestamp" BETWEEN s.t - interval '60 seconds' AND s.t),
      s.t,
      (SELECT count(*) FROM logs_auth d WHERE d.user_name = s.user_name AND d.source_ip = s.source_ip AND d.event_action = 'data_access' AND d."@timestamp" BETWEEN s.t AND s.t + interval '120 seconds')
    FROM s"""):
    if fails >= 5 and reads >= 1: alert("R3 takeover sequence", ok_t, "high", user=u, source=ip, failures_before=fails, reads_after=reads)

# R4 indicator match
intel = [r for r in csv.DictReader(open("intel-assessment.csv")) if r["decision"] == "alert"]
for r in intel:
    if r["type"] == "ipv4":
        n, first = db.execute("""SELECT count(*), min("@timestamp") FROM logs_auth WHERE source_ip = %s""", (r["value"],)).fetchone()
    elif r["type"] == "domain":
        n, first = db.execute("""SELECT count(*), min("@timestamp") FROM logs_dns WHERE dns_question = %s OR dns_question LIKE %s""", (r["value"], "%." + r["value"])).fetchone()
    else: continue
    if n: alert("R4 indicator match", first, "medium", indicator=r["value"], hits=n, sources=r["sources"], confidence=r["max_confidence"])

# R5 correlation: behaviour (R3) + intel (R4) on the same source
hit = {a["indicator"]: a for a in alerts if a["rule"].startswith("R4")}
for a in [a for a in alerts if a["rule"].startswith("R3")]:
    if a["source"] in hit:
        alert("R5 correlated", a["time"], "critical", user=a["user"], source=a["source"], why=f"R3 sequence + intel ({hit[a['source']]['sources']}, confidence {hit[a['source']]['confidence']})")

json.dump(alerts, open("out/alerts.json", "w"), indent=1, default=str)
for a in alerts: print(" · ".join(f"{k}={v}" for k, v in a.items()))
print(f"\n{len(alerts)} alerts: " + ", ".join(f"{r} {sum(1 for a in alerts if a['rule'].startswith(r))}" for r in ("R1", "R2", "R3", "R4", "R5")))
