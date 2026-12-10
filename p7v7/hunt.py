#!/usr/bin/env python3
"""hunt.py: hunt H-001 on the P5-V7 store. Each step = one question, one query, the real result, and what it means.
Hypothesis: the INC-0042 attacker went further than the alerts showed (other accounts, other addresses, SSH, data leaving)."""
import psycopg
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
q = lambda s, *a: db.execute(s, a or None).fetchall()
def step(n, question, rows, fmt, note):
    print(f"\n## {n}  {question}")
    for r in rows: print("   " + fmt(r))
    if not rows: print("   (no rows)")
    print(f"   → {note}")

# 0 scope: what data exists, and from when
step("S0", "What data covers the hunt window?", q("""
  SELECT 'auth', min("@timestamp")::date, max("@timestamp")::date, count(*) FROM logs_auth UNION ALL
  SELECT 'web',  min("@timestamp")::date, max("@timestamp")::date, count(*) FROM logs_web UNION ALL
  SELECT 'dns',  min("@timestamp")::date, max("@timestamp")::date, count(*) FROM logs_dns"""),
  lambda r: f"{r[0]:5} {r[1]} → {r[2]}  {r[3]:6} events", "auth 120 days, DNS 92, web 51: the look-back differs per source")

# 1 baseline: which addresses does each account normally use?
step("B1", "Baseline: addresses per account (logins and SSH, before 2026-11-03)", q("""
  SELECT user_name, count(DISTINCT source_ip), min(host(source_ip)), max(host(source_ip)), count(*) FROM logs_auth
  WHERE event_action IN ('login_success','ssh_login') AND "@timestamp" < '2026-11-03' GROUP BY 1 ORDER BY 1"""),
  lambda r: f"{r[0]:9} {r[1]:2} addresses ({r[2]} … {r[3]})  {r[4]} logins",
  "every account uses the same 20 clinic workstations: a new address for an account is unusual here")

# 2 first-seen: logins from an address that account never used in the previous 30 days
step("H1", "Logins from an address new for that account (30-day look-back)", q("""
  SELECT to_char(s."@timestamp",'YYYY-MM-DD HH24:MI:SS'), s.user_name, host(s.source_ip), s.event_action FROM logs_auth s
  WHERE s.event_action IN ('login_success','ssh_login') AND s."@timestamp" >= '2026-08-06'
    AND NOT EXISTS (SELECT 1 FROM logs_auth p WHERE p.user_name = s.user_name AND p.source_ip = s.source_ip
                    AND p.event_action IN ('login_success','ssh_login') AND p."@timestamp" BETWEEN s."@timestamp" - interval '30 days' AND s."@timestamp" - interval '1 second')
  ORDER BY 1"""), lambda r: f"{r[0]}  {r[1]:9} {r[2]:15} {r[3]}", "only alice from 198.51.100.23 (INC-0042) in 89 days: no second foothold address")

# 3 pivot: everything the attacker's address did, in every source
step("P1", "Pivot on 198.51.100.23: all sources", q("""
  SELECT 'auth', coalesce(event_action,'-'), coalesce(user_name,'-'), count(*), min("@timestamp")::time(0), max("@timestamp")::time(0) FROM logs_auth WHERE source_ip='198.51.100.23' GROUP BY 1,2,3
  UNION ALL SELECT 'web', url_path, '-', count(*), min("@timestamp")::time(0), max("@timestamp")::time(0) FROM logs_web WHERE source_ip='198.51.100.23' GROUP BY 1,2
  UNION ALL SELECT 'dns', '-', '-', count(*), null, null FROM logs_dns WHERE source_ip='198.51.100.23' ORDER BY 1,2"""),
  lambda r: f"{r[0]:5} {r[1]:14} {r[2]:6} {r[3]:4}  {r[4] or ''} → {r[5] or ''}", "one account (alice), web only, 16 s; no SSH, no other account")

# 4 pivot: alice everywhere on the day
step("P2", "Pivot on alice, 2026-11-03: all addresses and actions", q("""
  SELECT coalesce(event_action,'-'), host(source_ip), count(*), min("@timestamp")::time(0), max("@timestamp")::time(0) FROM logs_auth
  WHERE user_name='alice' AND "@timestamp"::date='2026-11-03' GROUP BY 1,2 ORDER BY 4"""),
  lambda r: f"{r[0]:14} {r[1]:15} {r[2]:4}  {r[3]} → {r[4]}", "her normal workstation logins continue; nothing after 09:56:45 from the attacker's address")

# 5 pivot: time window on the servers after the takeover
step("P3", "Pivot on time: real (non-generated) events 09:50-11:00 on the servers", q("""
  SELECT 'auth', host_name, coalesce(event_action,'-'), coalesce(user_name,'-'), host(source_ip), count(*), min("@timestamp")::time(0) FROM logs_auth
    WHERE NOT synthetic AND "@timestamp" BETWEEN '2026-11-03 09:50' AND '2026-11-03 11:00' AND source_ip IS DISTINCT FROM '198.51.100.23' GROUP BY 1,2,3,4,5
  UNION ALL SELECT 'web', host_name, url_path, '-', host(source_ip), count(*), min("@timestamp")::time(0) FROM logs_web
    WHERE NOT synthetic AND "@timestamp" BETWEEN '2026-11-03 09:50' AND '2026-11-03 11:00' AND source_ip IS DISTINCT FROM '198.51.100.23' GROUP BY 1,2,3,4,5
  UNION ALL SELECT 'dns', host_name, dns_question, '-', host(source_ip), count(*), min("@timestamp")::time(0) FROM logs_dns
    WHERE NOT synthetic AND dns_question IS NOT NULL AND "@timestamp" BETWEEN '2026-11-03 09:50' AND '2026-11-03 11:00' GROUP BY 1,2,3,4,5 ORDER BY 7"""),
  lambda r: f"{r[6]}  {r[0]:4} {r[1]:9} {r[2]:27} {r[3]:8} {r[4] or '-':12} ×{r[5]}",
  "an admin SSH login, a request and a DNS query to exfil.example (an alert-grade indicator) four times, 10:31-10:34")

# 6 pivot on the pattern: do the numbers line up?
step("P4", "Pivot on the 10:31-10:34 cluster: same second, same number?", q("""
  SELECT to_char(w."@timestamp",'HH24:MI:SS'), w.url_path, d.dns_question, s.user_name, split_part(split_part(s.original,' from ',2),' ',1) FROM logs_web w
  JOIN logs_dns d ON d.dns_question = 'm' || substr(w.url_path, 9) || '.exfil.example'
  JOIN logs_auth s ON s.event_action = 'ssh_login' AND NOT s.synthetic AND date_trunc('second', s."@timestamp") = date_trunc('second', w."@timestamp")
  WHERE w.url_path LIKE '/marker-%' ORDER BY 1"""),
  lambda r: f"{r[0]}  {r[1]:14} {r[2]:22} ssh {r[3]} from {r[4]}",
  "each burst = SSH + /marker-N + mN.exfil.example in the same second, curl, from 127.0.0.77: machine-made, matches P5-V3 verify.py")

# 7 bob, the other real login in the attack minute
step("P5", "bob logged in at 09:56:19, in the attack minute: what did he do?", q("""
  SELECT coalesce(event_action,'-'), host(source_ip), count(*), min("@timestamp")::time(0), max("@timestamp")::time(0) FROM logs_auth
  WHERE user_name='bob' AND NOT synthetic GROUP BY 1,2 ORDER BY 4"""),
  lambda r: f"{r[0]:14} {r[1]:15} {r[2]:4}  {r[3]} → {r[4]}", "his usual workstation, no failures, 4 reads; no data_access baseline exists to compare with")
n = q("SELECT count(*), min(\"@timestamp\")::date FROM logs_auth WHERE event_action='data_access'")[0]
print(f"   data_access events in the store: {n[0]}, all on {n[1]} → no baseline for 'normal' reading volume")
