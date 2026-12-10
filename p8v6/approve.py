#!/usr/bin/env python3
"""approve.py CASE "ACTION" approve|reject APPROVER "REASON": the human step. Changes to systems only run after this.
LAB: approved 'change' actions are recorded as approved and NOT executed here (containment was done and tested in P8-V4)."""
import sqlite3, sys, datetime as dt
cid, act, verdict, who, why = sys.argv[1:6]
db = sqlite3.connect("cases.db")
row = db.execute("SELECT status, kind FROM actions WHERE case_id=? AND action=?", (cid, act)).fetchone()
if not row: sys.exit(f"no such action on {cid}")
if row[0] != "awaiting approval": sys.exit(f"{cid}: '{act}' is '{row[0]}', not awaiting approval")
if who.lower() in ("soar", "automation", "system"): sys.exit("an approver must be a named person")
st = ("approved: recorded, not executed in lab" if verdict == "approve" else "rejected") + f" ({why})"
db.execute("UPDATE actions SET status=?, approver=?, decided=? WHERE case_id=? AND action=?",
           (st, who, dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), cid, act)); db.commit()
print(f"{cid}: '{act}' → {st} by {who}")
