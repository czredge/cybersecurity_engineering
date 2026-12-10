#!/usr/bin/env python3
"""reqcheck.py REQUIREMENTS.yaml [RISK_ACCEPTANCES.csv]: are these requirements traceable, testable, owned and consistent with the BIA and appetite?"""
import csv, re, sys, yaml
REQ = yaml.safe_load(open(sys.argv[1])); A = yaml.safe_load(open("appetite.yaml")); BIA = yaml.safe_load(open("out/bia.yaml"))
ASSETS = {r["id"]: r for r in csv.DictReader(open("assets.csv"))}; RISKS = {r["id"]: r for r in csv.DictReader(open("risks.csv"))}
NOTES = set(re.findall(r"^\| (N\d+) ", open("scenario/interviews.md").read(), re.M))
if len(sys.argv) > 2:
    for r in csv.DictReader(open(sys.argv[2])): RISKS[r["id"]].update(treatment="accept", accepted_by=r["accepted_by"])
OWN = set(A["business_owners"]); R = []
def check(cid, name, bad):
    R.append(not bad); print(f"{'PASS' if not bad else 'FAIL'}  {cid:3} {name}" + (f"\n          " + "\n          ".join(bad[:6]) if bad else ""))
VAGUE = r"\b(secure|safe|never|always|robust|adequate|appropriate|as needed|best practice|high availability|user[- ]friendly|comply with)\b"
TECH = r"\b(Kubernetes|AWS|Azure|firewall|VPN|Splunk|ELK|Docker|SIEM)\b"
MEAS = r"\d+(\.\d+)?\s*(min|h|hours?|days?|%|s\b|/\d+|of \d+)|\b0 \w+|\b\d+ (test|prompt|deposit)s?\b"
def rating(r): s = int(r["L"]) * int(r["I"]); return next(k for k, (lo, hi) in A["risk_rating"]["bands"].items() if lo <= s <= hi), s
check("Q1", "every requirement has an ID, a 'shall' statement, a priority and a business owner",
      [f"{q['id']}: " + ", ".join(x for x, ok in (("no 'shall'", re.search(r"\bshall\b", q.get("statement", ""))), (f"owner '{q.get('owner')}' is not a business owner", q.get("owner") in OWN),
       ("priority", q.get("priority") in ("MUST", "SHOULD", "COULD"))) if not ok) for q in REQ
       if not (re.search(r"\bshall\b", q.get("statement", "")) and q.get("owner") in OWN and q.get("priority") in ("MUST", "SHOULD", "COULD"))])
check("Q2", "testable: no vague words, and an acceptance test with a measurable pass condition",
      [f"{q['id']}: " + "; ".join(([f"vague {sorted(set(m.lower() for m in re.findall(VAGUE, q['statement'], re.I)))}"] if re.search(VAGUE, q["statement"], re.I) else []) +
       ([] if re.search(MEAS, q.get("acceptance", "")) else ["no measurable acceptance"])) for q in REQ
       if re.search(VAGUE, q["statement"], re.I) or not re.search(MEAS, q.get("acceptance", ""))])
check("Q3", "design-neutral: says what's needed, not which product (that's P9-V3)", [f"{q['id']}: names {re.findall(TECH, q['statement'])}" for q in REQ if re.search(TECH, q["statement"])])
check("T1", "traceable: every requirement cites known assets, risks and interview notes or documents",
      [f"{q['id']}: " + "; ".join(x for x, ok in (("assets", q.get("assets") and set(q["assets"]) <= set(ASSETS)), ("risks", q.get("risks") and set(q["risks"]) <= set(RISKS)),
       ("sources", q.get("sources") and all(s in NOTES or not re.fullmatch(r"N\d+", s) for s in q["sources"]))) if not ok) for q in REQ
       if not (q.get("assets") and set(q["assets"]) <= set(ASSETS) and q.get("risks") and set(q["risks"]) <= set(RISKS) and q.get("sources"))])
crit = [a for a, r in ASSETS.items() if r["critical"] == "yes"]
check("T2", "every critical asset has a business owner and at least one requirement",
      [f"{a} ({ASSETS[a]['asset']}): " + ("owner not a business role; " if ASSETS[a]["business_owner"] not in OWN else "") + ("no requirement" if not any(a in q.get("assets", []) for q in REQ) else "")
       for a in crit if ASSETS[a]["business_owner"] not in OWN or not any(a in q.get("assets", []) for q in REQ)])
bad = []
for q in REQ:
    t = q.get("targets") or {}; p = t.get("process")
    if not p: continue
    b = BIA[p]
    if "rto_h" in t and isinstance(b["max_rto_h"], (int, float)) and t["rto_h"] > b["max_rto_h"]: bad.append(f"{q['id']}: RTO {t['rto_h']} h > BIA max {b['max_rto_h']} h for {p} ({b['name']}; driver {b['driver']})")
    if "rpo_h" in t and b["max_rpo_h"] is not None and t["rpo_h"] > b["max_rpo_h"]: bad.append(f"{q['id']}: RPO {t['rpo_h']} h > BIA max {b['max_rpo_h']} h for {p}")
check("B1", "recovery targets within the BIA's maximum RTO and RPO", bad)
need = {p for p, b in BIA.items() if isinstance(b["max_rto_h"], (int, float))}
check("B2", "every process with a finite MTD has an RTO requirement", [f"{p} ({BIA[p]['name']}): MTD {BIA[p]['mtd_h']} h, no requirement" for p in need if not any((q.get("targets") or {}).get("process") == p and "rto_h" in q["targets"] for q in REQ)])
bad = []
for k, r in RISKS.items():
    lvl, s = rating(r); reqs = [q["id"] for q in REQ if k in q.get("risks", [])]
    if r["treatment"] == "accept":
        if r["accepted_by"] not in A["authority"][lvl]: bad.append(f"{k} ({lvl}, {s}): accepted by '{r['accepted_by']}', who can't accept {lvl} (allowed: {A['authority'][lvl] or 'nobody: treat it'})")
    elif not reqs: bad.append(f"{k} ({lvl}, {s}): marked treat, but no requirement treats it")
check("R1", "every risk is treated by a requirement, or accepted by someone with the authority for its rating", bad)
seen = {}; bad = []
for q in REQ:
    for k, v in (q.get("targets") or {}).items():
        if k == "process": continue
        key = ((q["targets"].get("process") or ""), k)
        if key in seen and seen[key][1] != v: bad.append(f"{seen[key][0]} and {q['id']} set {k} for {key[0] or 'all'} to {seen[key][1]} and {v}")
        seen[key] = (q["id"], v)
check("C1", "no two requirements set different values for the same target", bad)
bad = []
for q in REQ:
    for k, v in (q.get("targets") or {}).items():
        if k == "process": continue
        mins = v * 60 if k.endswith("_h") else v
        acc = q.get("acceptance", "")
        nums = [float(n) * (60 if u.startswith("h") else 1) for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(min|h)\b", acc)]
        if mins not in nums: bad.append(f"{q['id']}: target {k}={v} but the acceptance test checks {nums or 'no time'} (minutes)")
check("A1", "each acceptance test checks the requirement's own target value (v2)", bad)
print(f"\n{sum(R)}/{len(R)} checks passed")
