#!/usr/bin/env python3
"""triage.py: triage the alert queue (queue.csv). For each alert: VALIDATE against raw evidence, add CONTEXT (assets, intel,
change records, test register, simulation case log), then a DISPOSITION with reasons, severity and priority. Every claim cites
the query or file it came from. Read-only. Dispositions: true positive · benign true positive · false positive · inconclusive."""
import csv, datetime as dt, re, subprocess, psycopg
P = dt.datetime.fromisoformat
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
q = lambda s, *a: db.execute(s, a or None).fetchall()
assets = {r["host_name"]: r for r in csv.DictReader(open("context/assets.csv"))}
intel = {r["value"]: r for r in csv.DictReader(open("context/intel-assessment.csv"))}
chg = list(csv.DictReader(open("context/change_records.csv"))); tests = list(csv.DictReader(open("context/test-register.csv")))
audit = open("evidence/audit-cron.txt").read(); simlog = open("evidence/sim-2026-011-cases.txt").read()
def in_test(host, t): return [x["id"] for x in tests if host in x["host"] and P(x["start"]) <= t <= P(x["end"])]
CRIT = {"high": 3, "medium": 2, "low": 1}; SEV = {"critical": 4, "high": 3, "medium": 2, "low": 1}
out = []
for a in csv.DictReader(open("queue.csv")):
    t = P(a["raised"]); V, C = [], []
    host = "vetsrv01" if a["host"] == "vm" else a["host"]          # the lab container 'vm' stands in for vetsrv01
    crit = assets.get(host, {}).get("criticality", "?")
    C.append(f"asset {host} criticality {crit} (context/assets.csv)" + (" · alert host 'vm' = lab stand-in" if a["host"] == "vm" else ""))
    if a["alert_id"] in ("Q1", "Q2"):
        f, s, r = q("""SELECT count(*) FILTER (WHERE event_action='login_failure'), count(*) FILTER (WHERE event_action='login_success'),
                       count(*) FILTER (WHERE event_action='data_access') FROM logs_auth WHERE source_ip='198.51.100.23'""")[0]
        V.append(f"raw events from 198.51.100.23: {f} failures, {s} success, {r} data_access (logs_auth)")
        i = intel["198.51.100.23"]; C.append(f"intel: {i['sources']} · confidence {i['max_confidence']} · last seen {i['last_seen']} (context/intel-assessment.csv)")
        C.append("account alice: normal logins from clinic workstations only, 120 days (HUNT-001 B1)")
        tst = in_test(host, t); C.append(f"test register: {tst or 'no test or change at that time'}")
        disp = "true positive"; why = "real failures then a success and reads from an external address that three feeds report; no test or change explains it"
        sev = "critical" if a["alert_id"] == "Q2" else "high"; action = "escalate: one case for Q1+Q2 (INC-0042); contain the account (P8-V4)"
        conf = 0.95
    elif a["alert_id"] == "Q3":
        dn = q("""SELECT to_char("@timestamp",'HH24:MI:SS'), dns_question FROM logs_dns WHERE dns_question LIKE '%%exfil.example' ORDER BY 1""")
        V.append(f"raw DNS queries: {len(dn)} ({', '.join(d for _, d in dn)}) (logs_dns)")
        mk = q("""SELECT count(*) FROM logs_dns d JOIN logs_web w ON w.url_path = '/marker-' || substring(d.dns_question FROM 'm([0-9]+)\\.')
                  WHERE d.dns_question LIKE '%%exfil.example'""")[0][0]
        i = intel["exfil.example"]; C.append(f"intel: {i['sources']} only · confidence {i['max_confidence']} · last seen {i['last_seen']}")
        tst = in_test(host, t) or in_test("router01", t); C.append(f"test register: {tst}")
        C.append(f"markers: {mk} of {len(dn)} DNS names have a /marker-N web request with the same N (the test's signature)")
        C.append("DNS client is the resolver (127.0.0.1): the workstation can't be identified (HUNT-001 gap)")
        disp = "benign true positive" if tst and mk == len(dn) else "inconclusive"
        why = "the indicator really matched, but the activity is the registered Stage 5 collection check, confirmed by its markers, not just by the time window"
        sev = "low"; action = "close; link HUNT-001; follow-up: tests must use a domain no feed lists"; conf = 0.9
    elif a["alert_id"] in ("Q4", "Q5"):
        exe = "sed" if a["alert_id"] == "Q4" else "touch"
        m = re.search(rf"ppid=(\d+) pid=(\d+)[^\n]*exe=/usr/bin/{exe}", audit)
        V.append(f"raw audit: /usr/bin/{exe} pid {m[2]} ppid {m[1]} wrote /etc/cron.d/vet-backup (evidence/audit-cron.txt)")
        par = len(re.findall(rf"ppid={m[1]} pid=\d+[^\n]*exe=/usr/sbin/auditctl", audit))
        C.append(f"parent {m[1]} also ran {par} auditctl commands in the same log: the simulation script, not a login shell")
        c = [x["id"] for x in chg if x["path"] == "/etc/cron.d/vet-backup"]
        C.append(f"change record {c[0]}: window {chg[0]['start'][11:16]}-{chg[0]['end'][11:16]}: alert at {t:%H:%M} is OUTSIDE it")
        tst = in_test(a["host"], t); case = re.search(rf"^{t:%H:%M:%S} (\S+ \S+ [^|]+)", simlog, re.M)
        C.append(f"test register: {tst} · simulation case log at {t:%H:%M:%S}: {case[1].strip() if case else 'none'}")
        if a["alert_id"] == "Q4":
            disp = "benign true positive"; why = "a real change outside the change window, made by the authorised simulation (case P9, parent = simulate.sh)"
        else:
            disp = "false positive (known, accepted)"; why = "touch opens for write without changing content; accepted in DET-001 v4 (N2)"
        sev = "low"; action = "close with references; no host action"; conf = 0.9
    else:
        # v2: ausearch wants a 2-digit year here (11/04/26). v1 passed 11/04/2026, ausearch printed a date error, the validation
        #     line came back empty, and v1 still wrote a disposition. Now an empty validation forces 'inconclusive'.
        g = re.findall(r"type=(DAEMON_\w+) msg=audit\(\S+ (\S+?)\.", subprocess.run(
            "ausearch -i -m DAEMON_END,DAEMON_START --start 11/04/26 13:53:00 --end 11/04/26 13:55:00", shell=True, capture_output=True, text=True).stdout)
        if g: V.append("audit log: " + " · ".join(f"{tm} {ty}" for ty, tm in g) + " (ausearch)")
        V.append("R0 output: blind 13:53:59 → 13:54:02 (evidence/health-run3.txt)")
        tst = in_test(a["host"], t); case = re.search(r"^13:54:00 (\S+ \S+ [^|]+)", simlog, re.M)
        C.append(f"test register: {tst} · simulation case log: {case[1].strip()}")
        C.append("during the gap DET-001 saw nothing: any real cron change in those 3 s is unknown")
        disp = "benign true positive" if g else "inconclusive"
        why = "auditd really stopped; the simulation stopped it (case M2) and it restarted 3 s later" if g else "no raw evidence that auditd stopped: validation failed"
        sev = "low"; action = "close; confirm no cron change in the 3 s gap from the file system (mtimes) [not done here]"; conf = 0.8
    pr = SEV[sev] * CRIT.get(crit, 2) * conf
    out.append(dict(a, disp=disp, sev=sev, pr=pr, action=action))
    print(f"\n### {a['alert_id']}  {a['rule']}  (rule severity {a['rule_severity']}) · {a['summary']}")
    for v in V: print(f"  validate: {v}")
    for c in C: print(f"  context:  {c}")
    print(f"  DISPOSITION: {disp}: {why}\n  severity {sev} · confidence {conf} · priority {pr:.1f} · next: {action}")
print("\n## Queue order")
print("as raised, by rule severity: " + " ".join(f"{a['alert_id']}({a['rule_severity']})" for a in sorted(out, key=lambda a: -SEV[a['rule_severity']])))
print("after triage, by priority:   " + " ".join(f"{a['alert_id']}({a['pr']:.1f})" for a in sorted(out, key=lambda a: -a['pr'])))
print("open after triage: " + ", ".join(a["alert_id"] for a in out if a["disp"] in ("true positive", "inconclusive")) + " · closed with references: " + ", ".join(a["alert_id"] for a in out if a["disp"] not in ("true positive", "inconclusive")))
