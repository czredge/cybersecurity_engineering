#!/usr/bin/env python3
"""investigate.py: look inside each flagged anomaly before judging it. For every flag: what is in it (real vs generated,
sources, actions), and the facts that might explain it (UTC hours, retention policy, legal holds, known incidents/tests)."""
import json, psycopg
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
q = lambda s, *a: db.execute(s, a or None).fetchall()
A = {a["id"]: a for a in json.load(open("out/anomalies.json"))}
def where(a):
    if a["level"] == "hour": return f"""date_trunc('hour', "@timestamp") = '{a['when']}:00'"""
    if a.get("days"): return f""""@timestamp"::date BETWEEN '{a['when']}' AND '{a['to']}'"""
    return f""""@timestamp"::date = '{a['when']}'"""
for k, a in A.items():
    s = a["stream"]; w = where(a)
    syn = dict(q(f"SELECT synthetic, count(*) FROM {s} WHERE {w} GROUP BY 1"))
    utc = q(f"""SELECT min("@timestamp" AT TIME ZONE 'UTC'), max("@timestamp" AT TIME ZONE 'UTC'), count(DISTINCT date_trunc('hour', "@timestamp" AT TIME ZONE 'UTC')),
                count(DISTINCT source_ip) FROM {s} WHERE {w}""")[0]
    real = q(f"""SELECT coalesce(event_action, url_path, dns_question, '-'), count(*) FROM {s} WHERE {w} AND NOT synthetic GROUP BY 1 ORDER BY 2 DESC LIMIT 4""")
    print(f"{k:3} {s} {a['level']} {a['when']}{' → ' + a['to'] if a.get('days') else ''}  count {a['count']} (z {a['z']})")
    print(f"     generated {syn.get(True, 0)} · real {syn.get(False, 0)} · distinct sources {utc[3]} · UTC span {utc[0]} → {utc[1]} · distinct UTC hours {utc[2]}")
    if real: print("     real events: " + ", ".join(f"{x} ×{n}" for x, n in real))
pol = json.load(open("lifecycle.json"))
print("\ncontext: retention", {s: v["retention_days"] for s, v in pol["streams"].items()}, "· legal holds", [(h["id"], h["from"], h["to"]) for h in pol["legal_holds"]])
print("context:", open("lifecycle-apply.txt").read().splitlines()[2])
print("context: US daylight saving time ended 2026-11-01 02:00 → 01:00 (America/New_York): the 01:00 hour happened twice")
