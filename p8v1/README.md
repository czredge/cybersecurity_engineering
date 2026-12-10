# P8-V1 · Alert Triage

Stage 8 · Operations and Response · Lesson 83 of 98

*Every SOC analyst's first question: is this alert real? Triage one and explain your decision.*

**Book and video:** chapter P8-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Triage a queue of alerts, and explain each disposition.

## Before you start

Your Stage 7 alerts and the Stage 5 store. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `queue.csv`
- `triage.py`
- `triage_v1.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Load the queue: `queue.csv` holds six real lab alerts.
2. For each alert, find the raw events behind it, not the alert text.
3. Add context: asset criticality, account history, intelligence (with sources, confidence, and age), change records, and the test register.
4. Confirm any benign explanation with something specific to the activity, such as a marker or a case-log line, not just a time window.
5. Run `python3 triage.py`, and compare it with `triage_v1.py` to see why empty validation must be inconclusive.
6. For each alert, record the disposition, severity, confidence, priority, what would change your mind, and the next step. Group related open alerts into one case.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every disposition cites raw evidence.
- [ ] Every benign explanation is confirmed by something specific to the activity.
- [ ] Every disposition says what would change it, and open alerts are grouped into a case.

## If it doesn't work

- **Validation returns nothing.** Check the query, such as the date format, before deciding. Empty means inconclusive.
- **A test window covers the alert.** A window isn't proof. Match the test's markers.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
