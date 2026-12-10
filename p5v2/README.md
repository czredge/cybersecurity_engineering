# P5-V2 · Collection Requirements

Stage 5 · Data Engineering · Lesson 56 of 98

*Collecting everything is expensive and still misses things. Build a collection plan tied to real security use cases.*

**Book and video:** chapter P5-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Create a collection plan tied to security use cases, and prove it with tests.

## Before you start

A disposable lab VM; the lab runs as root. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `setup.sh`
- `start.sh`
- `tests.sh`
- `check.py`
- `baseline.sh`
- `collection-plan.csv`
- `stop.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Pick four to six use cases from your Stage 4 residual-risk table.
2. Set up the lab, and test the defaults: `sudo bash setup.sh`, `sudo bash start.sh`, then `sudo bash tests.sh` and `python3 check.py`. Record what's missing.
3. Make the smallest change that covers each use case, such as one audit rule or one log setting. Run the tests until every use case passes, and keep the failures.
4. Measure normal activity: `sudo bash baseline.sh`. Label every per-day number **estimated**.
5. Fill in `collection-plan.csv`, including what you didn't plan for, and why. Then `sudo bash stop.sh`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every use case passes its test.
- [ ] Volume estimates are labeled.
- [ ] The plan says what you chose not to collect.

## If it doesn't work

- **The audit rule doesn't load.** Quote operators such as `>=` in the shell.
- **The egress test isn't seen by the firewall.** A proxy may carry it. Use a direct connection, and add proxy logs to the plan.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
