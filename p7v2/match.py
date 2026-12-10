#!/usr/bin/env python3
"""match.py v1|v2: match assessed indicators (not discarded) against the stored telemetry (P5-V7 store: logs_auth, logs_web, logs_dns).
v1: exact match on the value. v2: domains also match their subdomains (an indicator for a zone covers every name in it)."""
import csv, sys, psycopg
V = sys.argv[1] if len(sys.argv) > 1 else "v2"
A = [a for a in csv.DictReader(open("out/assessment.csv")) if a["decision"] != "discard"]
c = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres")
res = []
for a in A:
    if a["type"] == "ipv4":
        q = [(s, c.execute(f"""SELECT count(*), min("@timestamp")::text, max("@timestamp")::text, bool_or(not synthetic) FROM {s} WHERE source_ip = %s""", (a["value"],)).fetchone()) for s in ("logs_auth", "logs_web", "logs_dns")]
    elif a["type"] == "domain":
        cond, arg = ("dns_question = %s", a["value"]) if V == "v1" else ("(dns_question = %s OR dns_question LIKE %s)", None)
        args = (a["value"],) if V == "v1" else (a["value"], "%." + a["value"])
        q = [("logs_dns", c.execute(f"""SELECT count(*), min("@timestamp")::text, max("@timestamp")::text, bool_or(not synthetic) FROM logs_dns WHERE {cond}""", args).fetchone())]
    else: continue
    for s, (n, first, last, real) in q:
        if n: res.append((a["decision"], a["type"], a["value"], s, n, first[:19], last[:19], "real" if real else "generated"))
print(f"{V}: {len(A)} indicators checked (discarded ones skipped)")
for r in res: print("  " + "  ".join(str(x) for x in r))
print(f"{len({r[2] for r in res})} indicator(s) found in telemetry")
