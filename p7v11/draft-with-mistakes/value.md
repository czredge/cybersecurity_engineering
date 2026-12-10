# Value

- **DET-004 before/after tuning** (P7-V10, `evidence/value-run.txt`, `evidence/runcost.txt`):
  - alerts: 506 → 1 in 120 days [measured];
  - analyst time: 10.5–42.2 h/month → ≈ 0 [measured alerts × assumed 5–20 min];
  - scheduled run: 3.55 → 0.31 ms [measured];
  - INC-0042 still caught; one test given up (T4).
- **Cross-rule duplicates:** INC-0042 raised 5 alerts, grouped into 1 case (`evidence/cases-dedupe.txt`) [measured].
- **Indicator cost of a false match:** about 1 h of hunting to explain exfil.example as our own test [estimated, HUNT-001].
- **Usefulness so far:** 6 alerts, 5 true positives (one incident) and 1 test artefact. Too few to rate any rule; re-measure after 30 days of real traffic.
