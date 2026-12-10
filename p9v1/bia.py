#!/usr/bin/env python3
"""bia.py: business impact over time → impact level per time point → maximum tolerable downtime (MTD) → maximum RTO and RPO.
MTD = the last time point before impact reaches the unacceptable level (conservative: the grid is coarse).
Max RTO = MTD, with the clock starting at the loss (v2). Noticing and deciding (N15, 1 h) happen inside the RTO, so the recovery work itself
has only RTO minus that time. v1 subtracted the decision time from the MTD, and the acceptance tests then counted it again from the loss.
Max RPO = the data-loss tolerance the owner stated."""
import bisect, yaml
A = yaml.safe_load(open("appetite.yaml")); M = yaml.safe_load(open("impact-model.yaml")); H = M["hours"]
U, margin, bands = A["unacceptable_impact_level"], A["decision_margin_hours"], A["impact_levels"]["financial_usd"]
fin = lambda usd: bisect.bisect_right(bands, usd - 0.01) + 1
out = {}
print(f"{'process':44} " + " ".join(f"{h:>4}h" for h in H) + "   MTD    max RTO  (of which decide)  max RPO  driver")
for pid, p in M["processes"].items():
    lv = [max(fin(f), s, r) for f, s, r in zip(p["financial"], p["patient_safety"], p["regulatory"])]
    first = next((i for i, x in enumerate(lv) if x >= U), None)
    mtd = H[first - 1] if first else (None if first is None else 0)   # None → beyond the grid
    drv = None
    if first is not None:
        i = first; drv = [k for k, v in (("financial", fin(p["financial"][i])), ("patient_safety", p["patient_safety"][i]), ("regulatory", p["regulatory"][i])) if v >= U]
    rto = mtd
    out[pid] = dict(name=p["name"], levels=lv, mtd_h=mtd if first is not None else f">{H[-1]}", max_rto_h=rto if first is not None else f">{H[-1]}", decide_h=margin, work_budget_h=(rto - margin) if first is not None else None,
                    max_rpo_h=p["data_loss_tolerance_hours"], driver=drv, sources=p["sources"])
    print(f"{pid} {p['name'][:40]:40} " + " ".join(f"{x:>5}" for x in lv) +
          f"   {str(out[pid]['mtd_h']) + 'h':6} {str(out[pid]['max_rto_h']) + 'h':8} {str(margin) + 'h':18} {str(p['data_loss_tolerance_hours']) + 'h' if p['data_loss_tolerance_hours'] is not None else 'n/a':8} {','.join(drv) if drv else '-'}")
yaml.safe_dump(out, open("out/bia.yaml", "w"), sort_keys=False)
