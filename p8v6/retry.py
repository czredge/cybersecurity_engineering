#!/usr/bin/env python3
"""retry.py [--fail SOURCE]: re-run the enrichment sources that failed, then decide alerts that were held."""
import json, sys
import soar                                   # same enrichers, decision rules and case store
db = soar.db; done = 0
for aid, source in db.execute("SELECT alert_id, source FROM retries WHERE done=0").fetchall():
    raw, e, inc, dec = db.execute("SELECT raw, enrich, incomplete, decision FROM alerts WHERE id=?", (aid,)).fetchone()
    a = json.loads(raw); e = json.loads(e); inc = [x for x in inc.split(",") if x]
    add, still = soar.enrich(a, aid, only={source})
    if still: print(f"{aid} {source}: still failing"); continue
    e.update(add); inc = [x for x in inc if x != source]
    db.execute("UPDATE retries SET done=1 WHERE alert_id=? AND source=?", (aid, source)); done += 1
    cid = None
    if dec == "held":
        dec, why = soar.decide(a, e, inc)
        if dec == "case": cid = soar.open_case(a)
        db.execute("UPDATE alerts SET decision=?, reason=?, case_id=? WHERE id=?", (dec, why, cid, aid))
        print(f"{aid} {source}: enriched → {dec}: {why}")
    db.execute("UPDATE alerts SET enrich=?, incomplete=? WHERE id=?", (json.dumps(e, default=str), ",".join(inc), aid))
db.commit(); print(f"{done} retr{'y' if done == 1 else 'ies'} completed · held now {soar.held()}")
