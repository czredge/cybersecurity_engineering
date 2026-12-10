# P7-V6 · Tuning and Maintenance

Stage 7 · Detection Engineering · Lesson 77 of 98

*A noisy alert gets ignored, and then it misses the real attack. Tune it without going blind.*

**Book and video:** chapter P7-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Tune a noisy rule and explain the tradeoff.

## Before you start

Your Stage 5 store and your P7-V4 rules. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `tune.py`
- `DET-004-login-after-failures.yaml`
- `drift.py`
- `cases.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Freeze the tests first: the real incident plus labeled fixtures.
2. Measure version 1's noise on the baseline: `python3 tune.py`.
3. Find what makes the noise before choosing a fix.
4. Change one thing per version, and record its numbers and what it gave up in the changelog of `DET-004-login-after-failures.yaml`.
5. Prefer narrow conditions to blanket exclusions, and write any blind spot into the specification.
6. Simulate a data change (`python3 tune.py --proxy`), and check the data a rule depends on with `python3 drift.py --proxy`.
7. Group alerts across rules into cases: `python3 cases.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Tests are frozen before tuning.
- [ ] Every version has its noise, its test results, and what it gave up.
- [ ] Blind spots are written down, with where else they're covered.
- [ ] There's a check for each data change that would break the rule.

## If it doesn't work

- **Deduplication barely helps.** The noise isn't duplicates. Look at what each alert contains.
- **A test passes after a data change.** Check why. It may pass for the wrong reason.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
