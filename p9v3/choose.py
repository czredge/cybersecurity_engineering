#!/usr/bin/env python3
"""choose.py [BUDGET] (v2): among sets that satisfy every MUST requirement, pick the set of controls that leaves the fewest risks above the appetite, then the lowest total residual, then the
lowest cost, within the budget. Exhaustive search over every combination. Residual = max(1, L - ΣdL) × max(1, I - ΣdI)."""
import csv, itertools, sys, yaml
BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 18000
C = yaml.safe_load(open("controls.yaml")); A = yaml.safe_load(open("appetite.yaml"))
K = {r["id"]: r for r in csv.DictReader(open("risks.csv"))}
band = lambda s: next(k for k, (lo, hi) in A["risk_rating"]["bands"].items() if lo <= s <= hi)
def residual(sel):
    ids = {c["id"] for c in sel}; out = {}
    for k, r in K.items():
        dL = sum(c["effects"].get(k, {}).get("dL", 0) for c in sel if set(c.get("requires", [])) <= ids)
        dI = sum(c["effects"].get(k, {}).get("dI", 0) for c in sel if set(c.get("requires", [])) <= ids)
        out[k] = max(1, int(r["L"]) - dL) * max(1, int(r["I"]) - dI)
    return out
def score(sel):
    res = residual(sel); return (sum(band(s) in ("High", "Very high") for s in res.values()), sum(res.values()), sum(c["cost"] for c in sel))
# v2: every MUST requirement needs a chosen control that satisfies it. v1 optimised the risk numbers alone and dropped C01 and C07.
R = yaml.safe_load(open("requirements.yaml")); MUST = {q["id"] for q in R if q["priority"] == "MUST"}
unsat = MUST - {r for c in C for r in c.get("satisfies", [])}
if unsat: print(f"no candidate control satisfies {sorted(unsat)}")
best, n = None, 0
for mask in range(1 << len(C)):
    sel = [c for i, c in enumerate(C) if mask >> i & 1]
    if sum(c["cost"] for c in sel) > BUDGET: continue
    if not (MUST - unsat) <= {r for c in sel for r in c.get("satisfies", [])}: continue
    n += 1; s = score(sel)
    if best is None or s < best[0]: best = (s, sel)
if best is None:   # v2 crashed here at $15,000; now it says what the MUST requirements cost at minimum
    sat = [[c for i, c in enumerate(C) if m >> i & 1] for m in range(1 << len(C))]
    need = MUST - unsat; cheapest = min(sum(c["cost"] for c in x) for x in sat if need <= {r for c in x for r in c.get("satisfies", [])})
    print(f"budget ${BUDGET:,}: no affordable set satisfies every MUST requirement. The cheapest set that does costs ${cheapest:,}."); sys.exit(2)
(s_high, s_sum, cost), sel = best; res = residual(sel); inh = {k: int(r["L"]) * int(r["I"]) for k, r in K.items()}
print(f"budget ${BUDGET:,} · {n:,} affordable combinations searched\nchosen: {' '.join(c['id'] for c in sel)} · cost ${cost:,} · above appetite: {s_high} · total residual {s_sum}")
print("untested in the chosen set: " + " ".join(c["id"] for c in sel if c["evidence"] == "untested" or c["evidence"].startswith("untested")))
print(f"left out: {' '.join(c['id'] + ' $' + format(c['cost'], ',') for c in C if c not in sel)}\n")
print(f"{'risk':4} {'inherent':14} {'residual':14} controls")
for k in K:
    cs = [c["id"] for c in sel if k in c["effects"]]
    print(f"{k:4} {inh[k]:>2} {band(inh[k]):11} {res[k]:>2} {band(res[k]):11} {' '.join(cs) or '-'}")
yaml.safe_dump({"budget": BUDGET, "chosen": [c["id"] for c in sel], "cost": cost, "residual": res}, open(f"out/choice-{BUDGET}.yaml", "w"), sort_keys=False)
