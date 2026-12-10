# P7-V10 · Measuring Detection Value

Stage 7 · Detection Engineering · Lesson 81 of 98

*Did tuning make your detection better or just quieter? Measure its value before and after.*

**Book and video:** chapter P7-V10 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare detection value before and after tuning.

## Before you start

Your P7-V6 tuning results and your Stage 5 store. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `value.py`
- `runcost.py`
- `VALUE-REVIEW.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Pick a detection you tuned, and its before and after versions.
2. Measure alerts and test results for both: `python3 value.py`.
3. Measure run cost both as scheduled and as a back-test: `python3 runcost.py`. Test any optimization you think you need, with and without it.
4. Estimate analyst effort as a range, and label every number measured, carried, or assumed.
5. Write `VALUE-REVIEW.md`: what improved, what it cost, what it depends on, and when you'll measure again.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every cost has its source marked.
- [ ] Run cost is measured the way the rule runs.
- [ ] The verdict names its dependencies and a date to re-measure.

## If it doesn't work

- **A tuned query is slower.** Check how it runs: scheduled runs and back-tests can differ by an order of magnitude.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
