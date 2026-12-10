# P7-V9 · Coverage and Effectiveness

Stage 7 · Detection Engineering · Lesson 80 of 98

*"We're covered" is a claim. Produce a coverage report that proves what you can actually detect.*

**Book and video:** chapter P7-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Produce a validation and coverage report from a live check.

## Before you start

Your Stage 7 detections and their test evidence. Time: about 60 minutes, including the video.

## Files

In this folder:

- `audit-rules-cron.sh`
- `COVERAGE-REPORT.md`
- `coverage.py`
- `detections.yaml`
- `dispositions.csv`
- `evidence/` (6 files)
- `intel-assessment.csv`
- `out/` (3 files)

## Steps

The options below are the ones used in the video.

1. List every detection in `detections.yaml`: ATT&CK techniques, dependencies a script can check, test evidence, and blind spots.
2. Run the live check as found: `python3 coverage.py`.
3. Restore what's down, run again, and separate restarts from real gaps.
4. Set each detection's status: active, degraded, blind, or not built. Run it again as of a later date to see intelligence expire.
5. Count a technique as covered only if its detection is live and tested.
6. Rate alert usefulness from `dispositions.csv` only if there are enough alerts.
7. Write `COVERAGE-REPORT.md`, with actions, owners, and its own limits.

## About this kit

```bash
python3 coverage.py --today 2026-11-04     # live dependency checks → status per detection, ATT&CK coverage, alert usefulness
```
Needs the P5-V7 store (127.0.0.1:5544), auditd, and the cron watches from `audit-rules-cron.sh` (lab only, as root). The checker only reads; it starts nothing.

- `detections.yaml`: the inventory. Each detection lists its dependencies, last test evidence (paths into the earlier Stage 7 labs), and blind spots.
- `dispositions.csv`: what each alert so far turned out to be.
- `COVERAGE-REPORT.md`: the report built from the runs below.
- `out/coverage-run1-as-found.txt`: after a container restart, everything is BLIND (store down, auditd stopped, 0/7 rules).
- `out/coverage-run2-restored.txt`: after starting the store and auditd and loading the 7 watches.
- `out/coverage-run3-on-2026-11-15.txt`: the same, dated 11 days later. exfil.example ages past 30 days.

The evidence paths assume the earlier lab folders (`p7v4`…`p7v7`) sit next to this one. The kit includes copies of those evidence files under `evidence/`.

## You're done when

- [ ] Every dependency is checked live.
- [ ] Coverage counts only live, tested detections.
- [ ] Every gap has an action and an owner.

## If it doesn't work

- **Everything shows blind.** Check services and audit rules after a restart, and make them persistent.
- **One expired indicator degrades two rules.** The check is coarse. Say so in the report.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
