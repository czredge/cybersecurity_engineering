# P7-V4 · Detection Logic

Stage 7 · Detection Engineering · Lesson 75 of 98

*Single events, thresholds, sequences, correlation: pick the right detection logic for each attack.*

**Book and video:** chapter P7-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Implement logic that fits each scenario, and test it against labeled cases.

## Before you start

Your P7-V3 specification, the P7-V2 assessed indicators, and your Stage 5 store. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `spec_lint.py`
- `evaluate.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. For each scenario, say which kind of logic fits, and why.
2. Close what you can of your change requests, and lint the specification again with `spec_lint.py`.
3. Label the positive and negative cases before running anything. The video uses four procedures that must alert and four look-alikes that must not, including a real package install.
4. Run the evaluator: `python3 evaluate.py`. Fix the logic, not the cases, and keep each version.
5. Check the unit of detection: one alert per attacker action.
6. For thresholds, sequences, indicator matches, and correlation, run the rules on your Stage 5 store and record the real results.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every rule states why its kind of logic fits.
- [ ] All labeled cases pass, with one alert per action.
- [ ] Earlier versions and their results are kept.

## If it doesn't work

- **An approved change still alerts.** Judge the final file of a change, not each temporary write.
- **A renamed file shows a temporary name.** Prefer the created name in the parser, and keep the old one alongside.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
