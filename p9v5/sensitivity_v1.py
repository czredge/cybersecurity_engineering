#!/usr/bin/env python3
"""sensitivity.py: move each assumption to its low and high value, one at a time, and record the year-2 cost of B and C and which is cheaper.
The assumptions at the top of the list are the ones worth measuring first."""
import copy, yaml, opmodel as M
Y = yaml.safe_load(open("assumptions.yaml")); base = M.plan(M.V)
bB, bC = base["B supplier 24/7 on-call"]["year2"], base["C managed detection (MDR)"]["year2"]
rows = []
for sec, items in Y.items():
    if not isinstance(items, dict) or "value" in items: continue
    for k, a in items.items():
        if a["low"] == a["high"]: continue
        res = {}
        for end in ("low", "high"):
            v = copy.copy(M.V); v[k] = a[end]; p = M.plan(v)
            res[end] = (p["B supplier 24/7 on-call"]["year2"], p["C managed detection (MDR)"]["year2"], p["A business hours"]["req06"])
        swing = max(abs(res["high"][0] - res["low"][0]), abs(res["high"][1] - res["low"][1]))
        flip = any(r[0] < r[1] for r in res.values())
        rows.append((swing, k, a, res, flip))
print(f"base year 2: B ${bB:,.0f} · C ${bC:,.0f}\n\n{'assumption':26} {'label':9} {'range':>14}   {'B year 2 (low → high)':>24}   {'C year 2 (low → high)':>24}  B cheaper?")
for swing, k, a, res, flip in sorted(rows, reverse=True):
    print(f"{k:26} {a['label']:9} {str(a['low']) + '–' + str(a['high']):>14}   {res['low'][0]:>10,.0f} → {res['high'][0]:>10,.0f}   {res['low'][1]:>10,.0f} → {res['high'][1]:>10,.0f}  {'YES at one end' if flip else 'no'}")
