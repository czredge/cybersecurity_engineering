# Detection value review: DET-004 before (v1) and after (v5/v6) tuning

Date 2026-11-04 · lab · each number is marked [measured], [from P7-V6] or [assumption]

| | v1 (before) | v5/v6 (after) | Source |
|---|---|---|---|
| Data needed | logs_auth: 5.9 MB / 121 days, ≈ 49 kB/day | same stream; v6 also needs client.ip (**not collected yet**, P7-V9) | [measured] |
| Alerts on the store (120 days) | 506 (4.22/day) | 1 (0.01/day) | [measured] |
| Real incident caught (INC-0042) | yes | yes | [measured] |
| Labelled tests T1–T4 | 4/4 | 3/4 (T4 given up) | [from P7-V6] |
| Analyst effort / month | 10.5 h · 21.1 h · 42.2 h | ≈ 0 h | [assumption: 5 · 10 · 20 min per alert] |
| Scheduled run cost (every 5 min, 15-min window) | 3.6 ms/run ≈ 1.0 s/day | 0.3 ms/run ≈ 0.1 s/day | [measured, median of 5] |
| Back-test over 120 days | 0.5 s | 7.9 s | [measured]: the tuned query is slower over long ranges |
| Supporting index (user, action, time) | no gain (3.6 → 3.4 ms) | no gain | [measured]; costs 2.0 MB (+34 % of the table) → **not added** |
| Engineering to tune | — | ≈ 4 h, 7 versions | [estimate, not timed] |
| Ongoing maintenance | low (simple logic) | drift check daily, client.ip dependency, 1 blind spot to cover elsewhere | [from P7-V6/P7-V9] |

## Verdict
- **Value went up after tuning.** The analyst cost of v1 (10–42 h a month, depending on minutes per alert) is far larger than any platform cost here. v5 keeps the one real incident.
- **The price:** one test case given up (T4), a new dependency (client.ip) that isn't met yet, and a daily data check. Until client.ip exists, v6 is blind (P7-V9). So the "after" value is only real once action 4 of the coverage report is done.
- **Platform cost isn't one number.** The tuned rule is ~10× cheaper per scheduled run but ~16× slower as a 120-day back-test, and an index that looked obvious bought nothing.
- **Utility evidence is thin:** one real incident in 120 days of mostly generated data. Re-measure alerts/day, true positives and triage time after 30 days of real traffic.

## Other cost seen this stage
- R4's exfil.example match turned out to be our own lab test. It took a hunt (~1 h, HUNT-001) to explain. A reserved test domain costs nothing and prevents that.

## Re-run
`python3 value.py` (whole store) · `python3 runcost.py` (scheduled windows, creates and drops a temporary index)
