# P8-V1 · Alert Triage

Stage 8 · Operations and Response · Lesson 83 of 98

*Every SOC analyst's first question: is this alert real? Triage one and explain your decision.*

**Book and video:** chapter P8-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Triage a queue of alerts, and explain each disposition.

## Before you start

Your Stage 7 alerts and the Stage 5 store. Time: about 60 minutes, including the video.

## Files

In this folder:

- `context/` (4 files)
- `evidence/` (4 files)
- `out/` (2 files)
- `queue.csv`
- `TRIAGE-Q3.md`
- `triage-worksheet.md`
- `triage.py`
- `triage_v1.py`

## Steps

The options below are the ones used in the video.

1. Load the queue: `queue.csv` holds six real lab alerts.
2. For each alert, find the raw events behind it, not the alert text.
3. Add context: asset criticality, account history, intelligence (with sources, confidence, and age), change records, and the test register.
4. Confirm any benign explanation with something specific to the activity, such as a marker or a case-log line, not just a time window.
5. Run `python3 triage.py`, and compare it with `triage_v1.py` to see why empty validation must be inconclusive.
6. For each alert, record the disposition, severity, confidence, priority, what would change your mind, and the next step. Group related open alerts into one case.

## About this kit

Triage a queue of six real lab alerts (`queue.csv`) from Stage 7: INC-0042 (2026-11-03), the Stage 5 collection check, and the P7-V5 authorised simulation (2026-11-04).

```bash
python3 triage.py > out/triage-run.txt     # validate → context → disposition → severity → priority, with references
```
Needs the P5-V7 store (127.0.0.1:5544) and auditd's log for Q6. Read-only.

- `context/`: assets, intel assessment (P7-V2), change records (P7-V4), test register.
- `evidence/`: audit records and case log of SIM-2026-011 (P7-V5), R0 output, the simulation plan.
- `TRIAGE-Q3.md`: one full disposition, written out.
- `triage_v1.py` + `out/triage-run-v1.txt`: v1 passed ausearch a 4-digit year. ausearch rejected it, Q6's validation came back **empty**, and v1 still wrote a disposition. v2 marks an alert inconclusive when validation finds nothing.
- `triage-worksheet.md`: template.

The test register was written for this lab from the P5-V3 and P7-V5 records (follow-up 2 of HUNT-001). The host "vm" is the lab container standing in for vetsrv01. All data is fictional.

## You're done when

- [ ] Every disposition cites raw evidence.
- [ ] Every benign explanation is confirmed by something specific to the activity.
- [ ] Every disposition says what would change it, and open alerts are grouped into a case.

## If it doesn't work

- **Validation returns nothing.** Check the query, such as the date format, before deciding. Empty means inconclusive.
- **A test window covers the alert.** A window isn't proof. Match the test's markers.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
