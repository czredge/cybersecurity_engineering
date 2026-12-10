# Compare two detection proposals

Lab (disposable VM, root, needs `auditd`): `sudo ./scenarios.sh`, then `python3 evaluate.py`, then `python3 cost_model.py`.
No lab? `python3 evaluate.py sample-run` reproduces the video's results (`results.txt`).

**Label every number:** **M** = measured (you ran it), **A** = assumed (someone's best guess; say whose), **E** = estimated (calculated from M and A).

## The proposals

| | Proposal A: process auditing | Proposal B: share watch + canary |
|---|---|---|
| Rule | `-a always,exit -F arch=b64 -S execve` | `-w <share> -p wa` + canary `records/C1000.txt` |
| Detections | A1 encryption tool 10+ times by one user · A2 download then run from /tmp | B1 20+ deletes/renames by one user · B2 canary touched |
| ATT&CK (v20) | T1486, T1105, T1059.004 | T1486 |

## The six questions

| Question | A | B | M/A/E |
|---|---|---|---|
| 1. What relevant threat does it address? (risk ID from P3-V3) | | | |
| 2. Which assets or business activities does it protect? | | | |
| 3. What evidence shows it works? (scenarios, results) | | | M |
| 4a. Collection and storage (busy hour, per year) | | | M → E |
| 4b. Setup and maintenance hours | | | A |
| 4c. Investigation: false alarms per year × minutes each | | | A |
| 5. Does it help analysts act sooner or decide better? How? | | | |
| 6. What remains undetected? | | | M |

## Benefit (estimates only)

- Which risk does it reduce, and does it reduce likelihood or impact?
- Impact estimate and its source, as a range (e.g. closed clinic $6,000–9,000/day, practice manager, fictional).
- What has to be true for the benefit to happen? (Someone sees the alert. Someone can act at 2 a.m.)

Don't: assign savings to each alert, or treat alert volume as success.

## Sensitivity

Change one assumption in `cost_model.py` (for example `--a-fp-per-year 12`). Does your recommendation change? Which assumption matters most, and how would you measure it instead of guessing?

## Recommendation (5–8 sentences)

Which first, and why. What you'll measure before the second. What remains undetected, and who owns that gap.
