# P6-V8 · Stage 6 Project

Stage 6 · Analytics Platforms · Lesson 71 of 98

*Your Stage 6 portfolio project: run your own Elastic security platform with tested access, health and capacity.*

**Book and video:** chapter P6-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Operate a small security platform with verified access controls, health monitoring, capacity notes, and a recovery runbook.

## Before you start

Your Stage 5 project, and the labs from P6-V1 to P6-V7. Time: about 15 to 20 hours.

## Files

In this folder:

- `check-draft-run1.txt`
- `check-draft.txt`
- `check-run1.txt`
- `check-run2.txt`
- `check_package.py`
- `draft-with-mistakes/` (63 files)
- `heartbeat_check.py`
- `stage6-example/` (63 files)
- `stage6-project-brief.md`

## Steps

1. Read `stage6-project-brief.md`. Use Elastic if you can; otherwise use stand-ins that test the same questions, and say so. Start from your Stage 5 project. Fictional data only.
2. Build the package:

| Part | What it contains |
| --- | --- |
| Architecture | Every component's owner and tested failure behavior; every flow's TLS and authentication |
| Residual risks | Every weak flow, with an owner and a review date |
| Tool map | From P6-V1 |
| Access tests | A test account per role and tenant; at least five must-refuse tests; two passing runs in a row |
| Health alerts | Each with a fault run where it fired and a healthy run where it stayed quiet, including one on the detector |
| Capacity | A hardware line, sustained rate, bytes per event, disk time |
| Recovery runbook | Measured recovery and a last-tested date per procedure; what isn't tested yet |
| Investigation and value | A worked investigation; measured cost, freshness, reliability, usability |
| Decisions and AI use | Your key decisions, and what AI got wrong |

3. Check it: `python3 check_package.py <your-folder>`. Try `draft-with-mistakes/` too.
4. Hand in the package, the checker output, your platform versions, and your hardware.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## About this kit

- `../stage6-project-brief.md`: brief and hand-in checklist.
- `stage6-example/`: the ExampleVet worked example, assembled from the real outputs of P6-V1 to P6-V7 (+ the detector heartbeat check and its tests, built for this package). Passes all checks.
- `draft-with-mistakes/`: the same package with nine typical mistakes. Fix it until the checker passes, and explain each fix.
- `check_package.py`: checks structure, cross-references and evidence, not quality. Needs Python 3 + PyYAML (`pip install pyyaml`).
- `heartbeat_check.py`: the detector heartbeat alert.
- `check-run1.txt`, `check-run2.txt`, `check-draft-run1.txt`, `check-draft.txt`: reference runs.

```bash
python3 check_package.py stage6-example --today 2026-11-04
```

## You're done when

- [ ] The checker passes.
- [ ] Every alert has a fault run and a healthy run.
- [ ] Every recovery procedure has a measured time and a last-tested date.

## If it doesn't work

- **Your fault test didn't cause a fault.** Check you stopped the real process, not a wrapper shell. Kill by PID.
- **A catch-up test reports the wrong event.** Use test IDs that are unique across everything in the store.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
