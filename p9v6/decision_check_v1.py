#!/usr/bin/env python3
"""decision_check.py: decisions, exceptions, challenges and the management report, checked against the rules and the evidence.
Every quoted number must appear in the file it cites. Every decider and approver must hold the authority. Every exception must expire."""
import datetime as dt, os, re, sys, yaml
ROOT = "/home/student/labs/cybersecurity_engineering"; A = yaml.safe_load(open("appetite.yaml")); R = []
D = yaml.safe_load(open("decisions.yaml")); X = yaml.safe_load(open("exceptions.yaml")); Q = yaml.safe_load(open("challenges.yaml"))
CTRL = {c["id"] for c in yaml.safe_load(open(f"{ROOT}/p9v3/controls.yaml"))}
import csv; K = {r["id"]: int(r["L"]) * int(r["I"]) for r in csv.DictReader(open(f"{ROOT}/p9v3/risks.csv"))}
band = lambda s: next(k for k, (lo, hi) in A["risk_rating"]["bands"].items() if lo <= s <= hi)
def check(cid, name, bad): R.append(not bad); print(f"{'PASS' if not bad else 'FAIL'}  {cid:3} {name}" + ("".join(f"\n          {b}" for b in bad[:8])))
def has(f, text):
    p = os.path.join(ROOT, f)
    return os.path.exists(p) and text in open(p, errors="replace").read()
# decisions
check("D1", "every decision: 2+ options with consequences, a recommendation, a decider, a review point",
      [f"{d['id']}: " + ", ".join(x for x, ok in (("options", len(d.get("options", [])) >= 2 and all(o.get("consequence") for o in d["options"])),
       ("recommendation", d.get("recommendation")), ("decider", d.get("decider")), ("review", d.get("review"))) if not ok) for d in D
       if not (len(d.get("options", [])) >= 2 and all(o.get("consequence") for o in d["options"]) and d.get("recommendation") and d.get("decider") and d.get("review"))])
bad = []
for d in D:
    if d["decider"] not in A["business_owners"]: bad.append(f"{d['id']}: '{d['decider']}' isn't a business owner")
    big = max([o.get("cost_year1", 0) for o in d["options"]] + [o.get("cost_year2", 0) for o in d["options"]])
    if big >= 5000 and d["decider"] != "Practice owner": bad.append(f"{d['id']}: an option costs ${big:,}; over $5,000 needs the Practice owner (N2)")
check("D2", "deciders hold the authority (business owner; ≥ $5,000 → Practice owner)", bad)
bad = [f"{d['id']}: \"{e['contains']}\" not in {e['file']}" for d in D for e in d.get("evidence", []) if not has(e["file"], e["contains"])]
check("D3", f"decision evidence: every cited text is in its file ({sum(len(d.get('evidence', [])) for d in D)} citations)", bad)
# exceptions
bad = []
for x in X:
    lvl = band(K[x["risk"]])
    if lvl in ("High", "Very high") and x["approver"] != "Practice owner": bad.append(f"{x['id']}: {x['risk']} is {lvl} ({K[x['risk']]}); only the Practice owner can grant it, not {x['approver']}")
check("E1", "exception approvers hold the authority for the risk level", bad)
bad = []
for x in X:
    if x.get("granted"):
        if not x.get("expires"): bad.append(f"{x['id']}: granted without an expiry")
        elif (dt.date.fromisoformat(x["expires"]) - dt.date.fromisoformat(x["granted"])).days > 183: bad.append(f"{x['id']}: lasts {(dt.date.fromisoformat(x['expires']) - dt.date.fromisoformat(x['granted'])).days} days (max 6 months)")
    unknown = [c for c in x.get("compensating", []) if re.match(r"C\d\d\b", c) and c.split()[0] not in CTRL]
    if not x.get("compensating") or unknown: bad.append(f"{x['id']}: compensating controls missing or unknown {unknown}")
check("E2", "every granted exception expires within 6 months and names known compensating controls", bad)
# challenges
bad = []
for q in Q:
    if q.get("status") == "open":
        if not (q.get("owner") and q.get("due")): bad.append(f"{q['id']}: open without owner and due date")
    elif not q.get("evidence"): bad.append(f"{q['id']}: answered without evidence")
    else: bad += [f"{q['id']}: \"{e['contains']}\" not in {e['file']}" for e in q["evidence"] if not has(e["file"], e["contains"])]
check("Q1", f"challenges: answered with evidence that checks out, or open with an owner ({len(Q)})", bad)
# report
rep = open("REPORT.md").read(); bad = []
for line in rep.splitlines():
    srcs = re.findall(r'\[src: (\S+) "([^"]+)"\]', line)
    bad += [f"\"{t}\" not in {f}" for f, t in srcs if not has(f, t)]
    nums = re.findall(r"\$[\d,]+|\d+%", re.sub(r'\[src: [^\]]+\]', "", line))
    if nums and not srcs: bad.append(f"unsourced figures {nums}: {line.strip()[:70]}…")
check("M1", "report: every figure has a source on its line, and every source checks out", bad)
print(f"\n{sum(R)}/{len(R)} checks passed")
