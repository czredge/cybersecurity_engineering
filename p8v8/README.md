# P8-V8 · Continuous Improvement

Stage 8 · Operations and Response · Lesson 90 of 98

*An incident nobody learns from will happen again. Turn findings into engineering tasks with owners.*

**Book and video:** chapter P8-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Turn incident findings into engineering tasks with owners and tests.

## Before you start

Your INC-0043 record and updates. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `findings.yaml`
- `tasks.yaml`
- `task_check.py`
- `tasks-v1.yaml`
- `tests/detections.sh`
- `tests/c1_after_restart.sh`
- `tests/admin_key_source.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Run a blameless review, and list the findings in `findings.yaml`, each citing where it was seen.
2. Write one task per finding in `tasks.yaml`, with an owner role, a due date, a priority, and an acceptance test that fails today.
3. Check the tasks: `python3 task_check.py`. Compare with `tasks-v1.yaml`, the first draft.
4. For detections, test on incident data and a benign set: `bash tests/detections.sh`.
5. Retro-hunt over older data, and explain every alert.
6. Make each fix under a change record, and keep the before and after outputs of its test, such as `tests/c1_after_restart.sh` and `tests/admin_key_source.sh`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every finding has a task with an owner, a due date, and a test.
- [ ] Each test failed before its fix and passes after.
- [ ] Every retro-hunt alert is explained.

## If it doesn't work

- **A test passes before the fix.** It tests the wrong thing. Make it reproduce the original problem.
- **A new detection alerts on your own test.** Register the test, with its case log.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
