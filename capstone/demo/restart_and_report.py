#!/usr/bin/env python3
"""After demo.py: wait for pages, restart the pipeline (as an operator would), wait again, then compare expected with observed."""
import datetime as dt, json, re, subprocess, time
import sys
steps = json.load(open("out/steps.json")); wait = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5
ANALYZE_ONLY = "--analyze-only" in sys.argv
if not ANALYZE_ONLY: print(f"outage: waiting {wait} s before restarting the pipeline", flush=True); time.sleep(wait)
if not ANALYZE_ONLY: subprocess.Popen(["python3", "pipeline.py", "--v2-admins"], stdout=open("out/pipeline-after-restart.log", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
if not ANALYZE_ONLY: print("pipeline restarted; waiting 70 s", flush=True); time.sleep(70)
pages = [l for l in open("out/pager.log").read().splitlines()] if __import__("os").path.exists("out/pager.log") else []
def paged(det, after, must=None):   # v2: keep searching for a page whose detail matches; v1 stopped at the first page of the same rule
    for l in pages:
        t = dt.datetime.fromisoformat(l.split()[0].replace("Z", "+00:00"))
        if f" PAGE {det} " in l and t >= after and (must is None or must in l): return l, int((t - after).total_seconds())
    return None, None
rows = []
for i, s in enumerate(steps):
    t0 = dt.datetime.fromisoformat(s["at"]); det = re.search(r"DET-\d+", s["expect_detect"] or ""); nxt = None
    must = {"S9": "StopLogging", "S12": "DeleteTrail"}.get(s["id"])
    hit, lat = paged(det[0], t0, must) if det else (None, None)
    prevented = None if not s["expect_prevent"] else (not s["happened"])
    rows.append((s["id"], s["technique"], s["what"], "yes" if s["happened"] else "no", s["expect_detect"] or "not mapped",
                 f"paged {lat} s" if hit else "no page", "-" if prevented is None else ("prevented" if prevented else "NOT prevented")))
print(f"\n{'step':4} {'technique':10} {'what':48} {'happened':8} {'expected':26} {'observed':12} prevention")
for r in rows: print(f"{r[0]:4} {r[1]:10} {r[2][:48]:48} {r[3]:8} {r[4][:26]:26} {r[5]:12} {r[6]}")
det = sum(1 for r in rows if r[5].startswith("paged")); happened = sum(1 for r in rows if r[3] == "yes")
print(f"\n{happened} of {len(rows)} steps happened · {det} paged · {happened - det} not paged")
json.dump(rows, open("out/observed.json", "w"))
