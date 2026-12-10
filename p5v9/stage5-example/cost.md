# Volume, cost and filtering

## Volume per source (collection plan)
Per-day figures in `collection-plan.csv` are **[estimated]** from 122 s of normal lab activity × 24 h (P5-V2, `evidence/collection-volume.txt`). Enrichment adds +138% to event size **[measured]** on 302 events (`evidence/enrich-size.txt`). Production rates are **[assumed]** to be 10× the lab (one clinic, about 20 staff): to be replaced with a week of real measurements.

## Filtering (P5-V8)
| Filter | What it drops | Saved | UC-A | UC-B | UC-C | UC-D | UC-E | Decision |
|---|---|---|---|---|---|---|---|---|
| F1 v1 | all DEBUG lines, all PAM session records | 39% [measured] | PASS | PASS | FAIL | PASS | FAIL | rejected: breaks token-failure and SSH-session evidence |
| F2 v2 | DEBUG except `auth:`; PAM sessions only for cron | 37% [measured] | PASS | PASS | PASS | PASS | PASS | adopted (`pipeline/agent-filter-v2.yaml`) |

Evidence: `evidence/filter-v1.txt`, `evidence/filter-v2.txt`. Daily volume with F2: 379 MB/day vs 605 MB/day **[estimated]** for the simulated P5-V8 sources.

## Retention cost
Snapshots compress about 13× (3.9 MB of dumps for about 53 MB live) **[measured]** in P5-V7; storage for 365 days of auth is the largest retained item.
