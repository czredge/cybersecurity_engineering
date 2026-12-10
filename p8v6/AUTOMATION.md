# Response automation (lab): what it does, what it won't do

`soar.py` turns raw alerts into enriched, grouped cases. Run 2026-11-05 ≈ 19:55Z on 108 real lab alerts from Stage 7–8 (`in/alerts-batch1.jsonl`), plus a second batch (`in/alerts-batch2.jsonl`).

| Step | What it does | Real result |
|---|---|---|
| Idempotency | stable alert ID = hash of the alert; seen IDs are skipped | batch 1: 107 new + 1 duplicate in the source; re-run: **0 new, 108 already seen**; R5 re-sent in batch 2: skipped |
| Enrichment | asset criticality, intel, change records, test register (**window + marker or case-log line**), account history (log store) | each source can fail alone → `incomplete` + retry queue |
| Decision | explained (confirmed test or change record) · case · **held** (an explaining source is down) | 76 explained · 32 alerts in 6 cases · 0 held after retry |
| Grouping | same entity (source, indicator, host:user) within 30 min → one case; severity raised to the highest | INC-0042: R2, R3, R4, R5 → **CASE-0001, critical** |
| Read-only actions | run automatically (pivot, intel lookup, collect crontab + audit records) | 7 done |
| Changing actions | **only after a named human approves** (`approve.py`): firewall block, session kill + password reset | 2 approved by the incident lead; recorded, not executed in the lab (P8-V4 did containment) |

## Cases it opened, and why
- **CASE-0001** INC-0042 (4 alerts, critical): nothing explains it.
- **CASE-0002** exfil.example: inside the STAGE5-VERIFY window, but an indicator alert has no path or case-log line to confirm it. An analyst closes it with the P8-V1 marker check. Automation stays conservative.
- **CASE-0003/4/5** (26 alerts): inside the window of SIM-0003, an earlier validation attempt whose case logs weren't kept. Every unregistered or unlogged test costs analyst time.
- **CASE-0006** INC-0043 (vetadmin crontab, 16:00:03 local): **inside SIM-2026-011's window, but not confirmed**. Window-only matching would have hidden the incident.

## Failures found by running it (kept: `soar_v1.py`, `out/run3-outage-v1.txt`, `out/report-run1.txt`)
1. **Outage → false case.** With the change-record system down, v1 opened CASE-0007: "no change record or registered test explains it". It was our own eradication change, CHG-0108. v2 **holds** the alert, and `retry.py` decides once the source is back ("explained: change record CHG-0108").
2. **Wrong evidence cited.** v1 took the first case-log line within ±2 s, so the P9 change at 13:53:48 was "confirmed by 13:53:46 POS P8". It was the right test but the wrong line. v2 takes the nearest line, preferring one at or after the alert.
3. **Weak marker (not fixed).** SIM-0003's marker is just `lab-`. Any file named lab-* in that window would be explained. Register specific markers.

## Guard rails
- No automatic closing and no automatic containment.
- An approver must be a named person: `approve.py … soar` → refused (`out/approve-guard.txt`).
- A second approval of a decided action → refused.
