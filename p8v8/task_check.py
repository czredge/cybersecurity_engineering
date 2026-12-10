#!/usr/bin/env python3
"""task_check.py FINDINGS.yaml TASKS.yaml: are these engineering tasks, and do the ones marked done actually pass?
Every finding needs a task (or an accepted risk). Every task needs one finding, an owner role, a due date, a priority,
a concrete title and an acceptance test that can fail. Lab acceptance commands are run; 'done' must mean the test passes now."""
import re, subprocess, sys, yaml
F = yaml.safe_load(open(sys.argv[1])); T = yaml.safe_load(open(sys.argv[2]))
FIND = {f["id"] for f in F["findings"]}
ROLES = {"Security", "IT admin", "Cloud owner", "Privacy lead", "Practice manager"}   # INC-0043 ownership
VAGUE = r"\b(improve|better|careful|ensure|look into|review|properly|more)\b"
fails = 0; cache = {}
def out(tid, ok, msg):
    global fails; fails += (not ok); print(f"{'PASS' if ok else 'FAIL'}  {tid:6} {msg}")
for t in T:
    tid, a = t["id"], t.get("acceptance") or {}
    probs = []
    if len(t.get("findings", [])) != 1 or not set(t.get("findings", [])) <= FIND: probs.append(f"links {t.get('findings')} (want exactly one known finding)")
    if t.get("owner") not in ROLES: probs.append(f"owner '{t.get('owner')}' is not a role")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(t.get("due", ""))): probs.append("no due date")
    if t.get("priority") not in ("P1", "P2", "P3"): probs.append("no priority")
    v = re.findall(VAGUE, t["title"], re.I)
    if v: probs.append(f"vague title {v}")
    if t.get("status") == "accepted-risk":
        if not all(a.get(k) for k in ("accepted_by", "reason", "review")): probs.append("accepted risk without accepted_by/reason/review")
    elif not (a.get("cmd") or a.get("procedure")): probs.append("no acceptance test")
    out(tid, not probs, "structure" + (": " + "; ".join(probs) if probs else ""))
    if a.get("cmd"):
        if a["cmd"] not in cache: cache[a["cmd"]] = subprocess.run(a["cmd"], shell=True, capture_output=True, text=True, timeout=120).returncode == 0
        ok = cache[a["cmd"]]
        if t.get("status") == "done": out(tid, ok, f"done → acceptance {'passes' if ok else 'FAILS'}: {a['cmd']}")
        elif ok and not a.get("procedure"): out(tid, False, f"marked {t.get('status')} but its test passes: close it, or the test doesn't test the gap")
        else: print(f"open  {tid:6} acceptance {'passes here; ' + a['procedure'] if ok else 'fails (expected while open)'}")
    elif t.get("status") == "done": out(tid, False, "done with no runnable test")
covered = {f for t in T for f in t.get("findings", [])}
missing = sorted(FIND - covered, key=lambda x: int(x[1:]))
out("ALL", not missing, f"findings with a task: {len(FIND & covered)}/{len(FIND)}" + (f"; none for {missing}" if missing else ""))
n = len(T); print(f"\n{n} tasks · {sum(t.get('status') == 'done' for t in T)} done · {sum(t.get('status') == 'open' for t in T)} open · "
      f"{sum(t.get('status') == 'accepted-risk' for t in T)} accepted risk · {fails} problem(s)")
sys.exit(1 if fails else 0)
