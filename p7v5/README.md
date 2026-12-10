# P7-V5 · Detection Validation

Stage 7 · Detection Engineering · Lesson 76 of 98

*A rule that never fires might be broken. Prove when your detection should alert, and when it shouldn't.*

**Book and video:** chapter P7-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Demonstrate when a rule should alert and when it shouldn't, including when telemetry is missing.

## Before you start

Your P7-V4 rules, and a disposable lab VM with auditd. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `sim-plan.yaml`
- `simulate.sh`
- `evaluate.py`
- `r1.py`
- `health.py`
- `validate_r23.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write and approve the simulation plan in `sim-plan.yaml`. `simulate.sh` checks it first and refuses to run outside the plan.
2. Label every case before the run: regression procedures, new variants, negatives, and missing-telemetry cases.
3. Run the simulation, then `python3 evaluate.py`. Fix the logic (`r1.py`), not the tests, and run again.
4. Add the health rule: `python3 health.py`. Check that it finds the gaps, and check the checker.
5. Test the edges of thresholds and sequences with labeled fixtures: `python3 validate_r23.py`.
6. Remove a source, and see what the rules do.
7. Write accepted false positives and blind spots into the specification.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every case is labeled before the run.
- [ ] Variants and edges are tested.
- [ ] Missing-telemetry cases are reported as unknown, with the health rule's evidence.
- [ ] Accepted false positives and blind spots are in the specification.

## If it doesn't work

- **Variants are missed.** The rule's syscall list only has what earlier procedures used. Add every syscall that can create, replace, link, or change a file.
- **The health check says zero rules.** Check its output format: `auditctl -l` prints `-k`, not `key=`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
