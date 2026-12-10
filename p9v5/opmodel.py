#!/usr/bin/env python3
"""opmodel.py [key=value ...]: the operating plan, computed from assumptions.yaml. Three ways to cover the pager:
A business hours only (supplier best effort), B supplier 24/7 on-call retainer, C managed detection and response (MDR).
Labour = triage + incidents + maintenance + change validation. Year 1 = P9-V3 controls (minus labour costed here) + labour + coverage.
Year 2 = recurring platform + labour + coverage. REQ-06 coverage is computed over a simulated week, minute by minute."""
import sys, yaml
Y = yaml.safe_load(open("assumptions.yaml"))
V = {k: v["value"] for sec in Y.values() if isinstance(sec, dict) and "value" not in sec for k, v in sec.items()}
V["budget"] = Y["budget"]["value"]
for a in sys.argv[1:]:
    if a.startswith("--set"): continue
    k, v = a.split("="); V[k] = float(v)
def week_wait(bh_per_week):
    """minutes from a uniformly random moment to the next covered minute (08:00–18:00 Mon–Fri, widened to bh_per_week)"""
    day_h = bh_per_week / 5; start = 8 * 60; end = start + int(day_h * 60)
    cov = [(d < 5 and start <= m < end) for d in range(7) for m in range(1440)]; N = len(cov); waits = []
    for i in range(N):
        j = 0
        while not cov[(i + j) % N]: j += 1
        waits.append(j)
    return sum(w <= 15 for w in waits) / N, sum(waits) / N, max(waits)
def plan(v):
    r = v["supplier_rate"]
    labour = {"triage": v["pages_per_week"] * 52 * v["triage_min"] / 60 * r,
              "incidents": v["incidents_per_year"] * v["incident_hours"] * r,
              "restore tests": 12 * v["restore_test_h_month"] * r,
              "clinic drills": 4 * v["clinic_drill_h_quarter"] * r,
              "tuning": 12 * v["tuning_h_month"] * r,
              "change validation": v["changes_per_year"] * v["change_validation_h"] * r,
              "access reviews": 4 * v["access_review_h_quarter"] * v["internal_rate"],
              "verify review": 52 * v["verify_review_h_week"] * v["internal_rate"]}
    met, mean_wait, max_wait = week_wait(v["business_hours_per_week"])
    S = {"A business hours": dict(coverage=0, triage_share=1.0, req06=met, ack=f"mean wait {mean_wait:.0f} min, worst {max_wait / 60:.0f} h"),
         "B supplier 24/7 on-call": dict(coverage=12 * v["supplier_oncall_month"], triage_share=1.0, req06=1.0, ack=f"SLA {v['supplier_oncall_ack_min']:.0f} min"),
         "C managed detection (MDR)": dict(coverage=v["mdr_year"], triage_share=0.0, req06=1.0, ack="provider SLA (assumed 15 min)")}
    out = {}
    for name, s in S.items():
        lab = dict(labour); lab["triage"] *= s["triage_share"]; L = sum(lab.values())
        onboard = v["mdr_onboarding_h"] * r if name.startswith("C") else 0   # v2: run 1 forgot the provider's onboarding
        y1 = v["year1_controls"] - v["p9v3_labour_in_year1"] + v["backup_watch_setup_h"] * r + onboard + L + s["coverage"]
        y2 = v["recurring_platform"] + L + s["coverage"]
        out[name] = dict(labour=L, labour_detail=lab, coverage=s["coverage"], year1=y1, year2=y2, req06=s["req06"], ack=s["ack"])
    return out
if __name__ == "__main__":
    P = plan(V); B = V["budget"]
    print(f"budget ${B:,.0f}/yr\n\n{'scenario':28} {'labour':>9} {'coverage':>9} {'year 1':>9} {'year 2+':>9}  {'REQ-06 met':>10}  response")
    for n, p in P.items():
        print(f"{n:28} {p['labour']:>9,.0f} {p['coverage']:>9,.0f} {p['year1']:>9,.0f} {p['year2']:>9,.0f}  {p['req06']:>9.0%}   {p['ack']}")
    print("\nlabour detail (scenario B):")
    for k, x in P["B supplier 24/7 on-call"]["labour_detail"].items(): print(f"  {k:18} ${x:>7,.0f}")
    print("\nover budget:  " + "  ".join(f"{n.split()[0]}: year 1 {p['year1'] - B:+,.0f}, year 2 {p['year2'] - B:+,.0f}" for n, p in P.items()))
