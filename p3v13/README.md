# P3-V13 · Detection Priorities and Blind Spots

Stage 3 · Security Foundations · Lesson 44 of 98

*The attacks you can't see are the ones that hurt. Find a detection blind spot and design a test to prove it.*

**Book and video:** chapter P3-V13 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify a blind spot, plan a validation exercise, and run it if you can.

## Before you start

A disposable lab VM; the validation runs as root. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `coverage.csv`
- `coverage_gaps.py`
- `validation-plan.md`
- `validate_exfil.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Fill in `coverage.csv` for your own scenario, from your P3-V9 mapping and P3-V11 evidence.
2. Rank the gaps: `python3 coverage_gaps.py coverage.csv`.
3. Pick one blind spot near the top, and write a validation plan from `validation-plan.md`: hypothesis, cases with expected results, scope, safety, success criteria, and owner.
4. If you can, run it. The video's example: `sudo bash validate_exfil.sh`.
5. Record what matched, what didn't, and what you'll change, then update `coverage.csv`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Your coverage file ranks every technique.
- [ ] Your validation plan has a hypothesis, cases, safety rules, and success criteria.
- [ ] If you ran it, results and changes are recorded.

## If it doesn't work

- **Everything ranks equally.** Check the risk links; the ranking weights coverage by the risk each technique belongs to.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
