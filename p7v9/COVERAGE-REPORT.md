# Detection validation and coverage report: ExampleVet lab, Stage 7

Date 2026-11-04 · prepared by Security (lab) · evidence: `coverage.py` runs in `out/` plus the test files each detection points to (`detections.yaml`)

## 1. Summary
- **As found (15:09), nothing was covered.** The lab container had restarted, so the store was down, auditd was stopped and no audit rules were loaded. None of the specs or tests showed this; only a live check did.
- **After restoring the services (run 2):** 2 detections ACTIVE (R2, R4), 3 DEGRADED (DET-001, R3, R5), 1 BLIND (DET-004), 1 NOT BUILT (DET-005).
- **ATT&CK:** T1110 covered. T1053.003, T1078 and T1213 partial. No technique is covered by a detection that is both ACTIVE and validated with negative tests, except R2.
- **Usefulness can't be rated yet:** 6 alerts, all from one day (one incident and one lab test).

## 2. Dependencies (live, run 2)
| Dependency | State | Affects |
|---|---|---|
| store reachable | OK (static lab store; newest event 2026-11-03, **not live-fed**, so freshness requirements can't be met in the lab) | all |
| auditd running / 7 cron watches | OK after restore; **FAIL as found** | DET-001 |
| Stage 5 filter F2 (CR-3) | FAIL: drops cron session records | DET-001 (investigation) |
| login failures, source_ip | OK: 5,966 failures, 0 nulls | R2, R3 |
| data_access collected continuously | FAIL: 1 day, 44 events | R3, R5 |
| client.ip field | FAIL: column doesn't exist; v6 was tested on an in-memory simulation only | DET-004 |
| intel ≤ 30 days | OK today; exfil.example reaches 31 days on 2026-11-15 (run 3) | R4, R5 |

## 3. Detections
| ID | Status (run 2) | Last tests | Gaps in testing | Known blind spots |
|---|---|---|---|---|
| DET-001 | DEGRADED (CR-3) | P7-V5: 11 pass, 1 accepted FP, 2 unknown caught by R0 | none major | systemd timers, containers, kernel-log-only events |
| R2 | ACTIVE | P7-V5 B1–B4 as designed | generated background only | slow, distributed, spraying |
| R3 | DEGRADED (data_access) | P7-V5 S1–S4 as designed | positive only on one real incident | address change; silent without data_access |
| R4 | ACTIVE | P7-V4: 2 matches | **no negative tests**; 1 of 2 matches was a lab test | anything not in feeds; DNS client unknown |
| R5 | DEGRADED | 1 alert on INC-0042 | **no negative tests** | inherits R3 + R4 |
| DET-004 | BLIND (client.ip) | P7-V6: 3/4 on simulated proxy data | real client.ip never tested | address change, spraying |
| DET-005 | NOT BUILT | hunt query only | — | — |

## 4. ATT&CK coverage (v20)
| Technique | Detections (status) | Coverage now |
|---|---|---|
| T1110 Brute Force | R2 (ACTIVE), R3 (DEGRADED), DET-004 (BLIND) | covered: one validated rule, with known blind spots |
| T1078 Valid Accounts | R3, R5 (DEGRADED), DET-004 (BLIND), DET-005 (NOT BUILT) | partial |
| T1053.003 Cron | DET-001 (DEGRADED) | partial: fires on install; execution evidence filtered |
| T1213 Data from Information Repositories | R3 (DEGRADED) | partial |
| T1053.006, T1048, T1021.004 … | none | **not covered** (named in specs and HUNT-001 as blind spots) |

"Covered" means a live, tested detection, not a mapping in a spreadsheet. This map lists only techniques we've written detections for. It isn't a measure of how much of ATT&CK is covered.

## 5. Alert usefulness
| Rule | Alerts | True positive | Other |
|---|---|---|---|
| R2, R3, R5, DET-004 | 1 each | 1 each (INC-0042) | — |
| R4 | 2 | 1 | 1 lab-test artefact (HUNT-001) |

One incident, five rules: all five alerts belong to one case (P7-V6 `cases.py`). Six alerts in one day can't show a false-positive rate. Measure again after 30 days of real traffic.

## 6. Actions
| # | Action | Fixes | Owner | Due |
|---|---|---|---|---|
| 1 | Start auditd + cron watches at boot, and alert (R0) when they're missing | DET-001 as found | Security | 2026-11-11 |
| 2 | Close CR-3 (keep cron session records 30 days) | DET-001 | Security | 2026-11-25 |
| 3 | Collect data_access continuously | R3, R5 | App owner | 2026-11-30 |
| 4 | Add client.ip to the auth schema; re-test DET-004 on real proxy data | DET-004 | Platform | 2026-11-30 |
| 5 | Negative tests for R4/R5; reserved test domain | R4, R5 | Security | 2026-11-20 |
| 6 | Re-run `coverage.py` daily; report status changes | all | Security | ongoing |
(owners and dates: lab placeholders)

## 7. Limits of this report
- The lab store isn't live, so freshness is reported, not enforced.
- The intel check is coarse: one expired indicator marks R4 and R5 DEGRADED, even though R5 only uses IP indicators.
- Test evidence comes from authorised lab simulations and generated background.
