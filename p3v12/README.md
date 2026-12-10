# P3-V12 · Comparing Detection Proposals

Stage 3 · Security Foundations · Lesson 43 of 98

*Not every detection is worth building. Compare two proposals by the value they actually deliver.*

**Book and video:** chapter P3-V12 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare two detection proposals with evidence, and recommend one.

## Before you start

Your lab VM. Take a snapshot first. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `scenarios.sh`
- `evaluate.py`
- `proposal-comparison.md`
- `cost_model.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Replay the seven scenarios with both proposals' audit rules recording: `sudo bash scenarios.sh`.
2. Score both proposals: `python3 evaluate.py`. Read every line, including the misses.
3. Fill in `proposal-comparison.md`: the six questions for each proposal, with measured, assumed, and estimated numbers in separate columns.
4. Change one assumption, such as how often the vendor updates (which drives false alarms). Does your recommendation change?
5. Write a short recommendation: which one first, why, and what remains undetected.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] The comparison answers all six questions for both proposals.
- [ ] Every number is labeled measured, assumed, or estimated.
- [ ] Your recommendation says what remains undetected.

## If it doesn't work

- **Your results differ from the video's.** Compare with the kit's `results.txt`. Timing can change which file a slow attack touches first.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
