# P7-V9 · Coverage and Effectiveness

Stage 7 · Detection Engineering · Lesson 80 of 98

*"We're covered" is a claim. Produce a coverage report that proves what you can actually detect.*

**Book and video:** chapter P7-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Produce a validation and coverage report from a live check.

## Before you start

Your Stage 7 detections and their test evidence. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `detections.yaml`
- `coverage.py`
- `dispositions.csv`
- `COVERAGE-REPORT.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. List every detection in `detections.yaml`: ATT&CK techniques, dependencies a script can check, test evidence, and blind spots.
2. Run the live check as found: `python3 coverage.py`.
3. Restore what's down, run again, and separate restarts from real gaps.
4. Set each detection's status: active, degraded, blind, or not built. Run it again as of a later date to see intelligence expire.
5. Count a technique as covered only if its detection is live and tested.
6. Rate alert usefulness from `dispositions.csv` only if there are enough alerts.
7. Write `COVERAGE-REPORT.md`, with actions, owners, and its own limits.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every dependency is checked live.
- [ ] Coverage counts only live, tested detections.
- [ ] Every gap has an action and an owner.

## If it doesn't work

- **Everything shows blind.** Check services and audit rules after a restart, and make them persistent.
- **One expired indicator degrades two rules.** The check is coarse. Say so in the report.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
