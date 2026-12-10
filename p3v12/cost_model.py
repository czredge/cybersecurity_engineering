#!/usr/bin/env python3
"""cost_model.py: a transparent cost model for two detection proposals.
Every number is tagged measured / assumed / estimated. Change an assumption and rerun:
  python3 cost_model.py                       # defaults from the video
  python3 cost_model.py --a-fp-per-year 12    # e.g. vendor updates monthly, not weekly
"""
import argparse
p = argparse.ArgumentParser()
p.add_argument("--a-busy-hour-kb", type=float, default=290, help="measured: lab busy hour, proposal A")
p.add_argument("--b-busy-hour-kb", type=float, default=168, help="measured: lab busy hour, proposal B")
p.add_argument("--a-setup-h", type=float, default=16); p.add_argument("--b-setup-h", type=float, default=8)
p.add_argument("--a-maint-h-month", type=float, default=2); p.add_argument("--b-maint-h-month", type=float, default=1)
p.add_argument("--a-fp-per-year", type=float, default=52, help="assumed: vendor update scripts weekly")
p.add_argument("--b-fp-per-year", type=float, default=4, help="assumed: 2 migrations/year x 2 alerts each")
p.add_argument("--triage-min", type=float, default=20)
p.add_argument("--rate", type=float, default=90, help="assumed: contractor $/hour (fictional)")
a = p.parse_args()

def model(kb, setup, maint, fp):
    gb = kb * 24 * 365 / 1024 / 1024          # estimated: every hour as busy as the lab busy hour (an upper-bound guess)
    triage = fp * a.triage_min / 60
    hours = setup + maint * 12 + triage
    return gb, triage, hours, hours * a.rate

rows = {"A": model(a.a_busy_hour_kb, a.a_setup_h, a.a_maint_h_month, a.a_fp_per_year),
        "B": model(a.b_busy_hour_kb, a.b_setup_h, a.b_maint_h_month, a.b_fp_per_year)}
print(f"{'':<34}{'A':>14}{'B':>14}   kind")
print(f"{'log volume per year (GB)':<34}{rows['A'][0]:>14.1f}{rows['B'][0]:>14.1f}   estimated (from measured busy hour)")
print(f"{'triage hours per year':<34}{rows['A'][1]:>14.1f}{rows['B'][1]:>14.1f}   assumed alerts x assumed minutes")
print(f"{'people hours, year 1':<34}{rows['A'][2]:>14.1f}{rows['B'][2]:>14.1f}   estimated")
print(f"{'people cost, year 1 ($)':<34}{rows['A'][3]:>14,.0f}{rows['B'][3]:>14,.0f}   estimated at ${a.rate:.0f}/h (assumed)")
print("\nMeasured in the lab (evaluate.py): both detected 2/3 malicious scenarios, 1/4 benign false alarms; both missed exfil-upload.")
print("Benefit is an estimate for risk R1 (closed clinic $6,000-9,000/day, fictional), not savings per alert.")
