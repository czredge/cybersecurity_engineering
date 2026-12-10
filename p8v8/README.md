# P8-V8 · Continuous Improvement

Stage 8 · Operations and Response · Lesson 90 of 98

*An incident nobody learns from will happen again. Turn findings into engineering tasks with owners.*

**Book and video:** chapter P8-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Turn incident findings into engineering tasks with owners and tests.

## Before you start

Your INC-0043 record and updates. Time: about 90 minutes, including the video.

## Files

In this folder:

- `context/` (6 files)
- `data/` (9 files)
- `detections/` (3 files)
- `findings.yaml`
- `fix/` (1 file)
- `INC-0043.yaml`
- `out/` (16 files)
- `review/` (1 file)
- `task_check.py`
- `tasks-v1.yaml`
- `tasks.yaml`
- `tests/` (8 files)
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Run a blameless review, and list the findings in `findings.yaml`, each citing where it was seen.
2. Write one task per finding in `tasks.yaml`, with an owner role, a due date, a priority, and an acceptance test that fails today.
3. Check the tasks: `python3 task_check.py`. Compare with `tasks-v1.yaml`, the first draft.
4. For detections, test on incident data and a benign set: `bash tests/detections.sh`.
5. Retro-hunt over older data, and explain every alert.
6. Make each fix under a change record, and keep the before and after outputs of its test, such as `tests/c1_after_restart.sh` and `tests/admin_key_source.sh`.

## About this kit

All data fictional. No private keys in this kit (the tests reference lab key paths on the course VM; adapt them to yours).

| Path | What it is |
|---|---|
| `review/LESSONS.md` | the blameless review: what went well, findings → tasks |
| `findings.yaml` | L1–L12, each with its source in the record or an earlier video |
| `tasks-v1.yaml` | the first draft, kept with its mistakes (run 1: 7 problems) |
| `tasks.yaml` | the engineering tasks T-01–T-13 |
| `task_check.py` | checks task structure and **runs** each acceptance test |
| `detections/` | DET-007 trail tampering, DET-008 admin SSH from an unapproved source, DET-009 hex-encoded DNS labels |
| `data/` | incident (P8-V2 collection), benign (recovery-period cloud calls, admin logins from .10, booking lookups), earlier (retro-hunt) |
| `tests/` | the acceptance tests |
| `fix/inc0043.nft` | the persistent C1 control (CHG-0109); `out/CHG-0109.diff` is the start-script change |
| `context/` | approved admin sources; the test register with case logs and the new auto_explain column |
| `INC-0043.yaml` | the record: A7 done, lessons_learned added (`out/INC-0043-before.yaml` is the previous version) |
| `out/` | every real run: before and after for each fix |

Run: `python3 task_check.py findings.yaml tasks.yaml` (it runs tests that restart lab services and SSH in; lab only).

Mistakes kept: in the draft, T-05's test passed without testing anything: it checked the rule exists now, not after a restart.
The real restart test failed before CHG-0109 (out/c1-test-run1.txt) and passed after (run2). The checker can't tell a weak test from a strong one.
Ask of every acceptance test: would it have failed before the fix?

Also kept: my first register check failed every entry, because I'd copied the register without its case logs. My first handover test broke its own pipe.

## You're done when

- [ ] Every finding has a task with an owner, a due date, and a test.
- [ ] Each test failed before its fix and passes after.
- [ ] Every retro-hunt alert is explained.

## If it doesn't work

- **A test passes before the fix.** It tests the wrong thing. Make it reproduce the original problem.
- **A new detection alerts on your own test.** Register the test, with its case log.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
