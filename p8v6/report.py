#!/usr/bin/env python3
"""report.py: what the automation did: cases, explained alerts, actions and approvals, incomplete enrichment."""
import collections, json, sqlite3
db = sqlite3.connect("cases.db")
print("## Cases")
for cid, key, opened, sev, title, st in db.execute("SELECT * FROM cases ORDER BY opened"):
    n, inc = db.execute("SELECT count(*), sum(incomplete != '') FROM alerts WHERE case_id=?", (cid,)).fetchone()
    reasons = collections.Counter(r for (r,) in db.execute("SELECT reason FROM alerts WHERE case_id=?", (cid,)))
    print(f"{cid} {opened} {sev:8} {st:6} alerts {n:3}  {title}" + (f"  · enrichment incomplete on {inc}" if inc else ""))
    for r, c in reasons.items(): print(f"        {c:3} × {r}")
print("\n## Explained (no case)")
for r, c in collections.Counter(r for (r,) in db.execute("SELECT reason FROM alerts WHERE decision='explained'")).most_common(): print(f"  {c:3} × {r}")
print("\n## Actions")
for cid, act, kind, st, ap in db.execute("SELECT case_id, action, kind, status, coalesce(approver,'') FROM actions ORDER BY case_id, id"):
    print(f"  {cid}  [{kind:9}] {st:18} {act}" + (f"  (by {ap})" if ap else ""))
print("\n## Retry queue")
rows = db.execute("SELECT alert_id, source, error, done FROM retries").fetchall()
for r in rows: print(f"  {r[0]} {r[1]:8} {'done' if r[3] else 'pending':8} {r[2]}")
if not rows: print("  (empty)")
tot = db.execute("SELECT count(*), sum(decision='case'), sum(decision='explained') FROM alerts").fetchone()
print(f"\nalerts {tot[0]} · in cases {tot[1]} · explained {tot[2]} · cases {db.execute('SELECT count(*) FROM cases').fetchone()[0]}")
