# P8-V6 · Response Automation

Stage 8 · Operations and Response · Lesson 88 of 98

*Analysts spend hours copying data between tools. Automate alert enrichment and case creation with SOAR.*

**Book and video:** chapter P8-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Automate alert enrichment and case creation, with approvals for every change.

## Before you start

Your Stage 7 alerts and the P8-V1 test register. Time: about 75 minutes, including the video.

## Files

In this folder:

- `approve.py`
- `AUTOMATION.md`
- `cases.db`
- `context/` (7 files)
- `in/` (2 files)
- `out/` (8 files)
- `report.py`
- `retry.py`
- `soar.py`
- `soar_v1.py`

## Steps

The options below are the ones used in the video.

1. Give every alert a stable ID, and keep state in a small database, so re-runs and re-sends do nothing twice.
2. Enrich each alert from independent sources: assets, intelligence, change records, the test register, and account history.
3. Decide: explained alerts need a marker or a case-log line, not just a window.
4. Group alerts by source, indicator, or account within thirty minutes into cases at the highest severity.
5. Run read-only actions automatically, and require a named approver for any change.
6. Break it: take a source down, and check that alerts are held and retried. Keep both versions and their outputs.

## About this kit

```bash
python3 soar.py in/alerts-batch1.jsonl                 # enrich, decide, group, open cases, propose actions → cases.db
python3 soar.py in/alerts-batch1.jsonl                 # again: idempotent (0 new)
python3 soar.py in/alerts-batch2.jsonl --fail change   # simulated change-record outage → alert held, retry queued
python3 retry.py                                       # source back → held alert decided
python3 approve.py CASE-0001 "block source at the firewall" approve "Incident lead" "reason"
python3 report.py                                      # cases, explained alerts, actions, retry queue
```
- `context/`: assets, intel (P7-V2), change records (CHG-0107, CHG-0108), test register with case logs from the Stage 7 runs.
- `in/`: 108 real alerts (DET-001 over the 2026-11-04 audit export, plus P7-V4 R2–R5), and batch 2 (the eradication change, plus R5 re-sent).
- `AUTOMATION.md`: what it does, the cases and why, the failures found, the guard rails.
- `soar_v1.py`, `out/run3-outage-v1.txt`, `out/report-run1.txt`, `out/cases-v1.db`: the first version and what went wrong.
- The account enricher needs the P5-V7 store (127.0.0.1:5544).

Lab only: approved "change" actions are recorded, not executed. All names fictional; "(lab stand-in)" marks roles.

## You're done when

- [ ] A second run creates nothing new.
- [ ] Every explained alert cites a marker or case-log line.
- [ ] Alerts are held, not guessed, when a source is down.
- [ ] No change runs without a named human approval.

## If it doesn't work

- **A case opens for your own change.** The change-record source was down. Hold and retry instead of deciding.
- **The wrong case-log line is cited.** Take the nearest line, preferring one written just after the alert.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
