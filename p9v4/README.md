# P9-V4 · Detection Architecture

Stage 9 · Security Architecture · Lesson 95 of 98

*Does every risk actually reach a person who can act? Connect risks to logs, detections and response.*

**Book and video:** chapter P9-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Connect risks to collection, detections, and response, and validate each chain.

## Before you start

Your Stage 7 detections and P9-V3 controls. Time: about 90 minutes, including the video.

## Files

In this folder:

- `BLINDSPOTS.md`
- `coverage.py`
- `detection-map.yaml`
- `detections/` (1 file)
- `out/` (13 files)
- `pipeline.py`
- `risks.csv`
- `sim-plan.yaml`
- `validate.py`
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Write `detection-map.yaml`: for each risk, a behavior, its telemetry requirement (fields, latency, retention), the detection, who is paged, and a test.
2. Run the pipeline: `python3 pipeline.py`. Its first pass is a baseline.
3. Validate on the lab as you find it: `python3 validate.py`. Each behavior is validated, silent, blind, test failed, or not testable.
4. Add a detection that pages when a source goes quiet.
5. Fix each gap in configuration, and prove the fix survives a stop and start.
6. Count coverage from the risks' side: `python3 coverage.py`.

## About this kit

| File | What it is |
|---|---|
| `detection-map.yaml` | B0–B11: risk → technique → telemetry requirement (source, fields, latency, retention) → detection → response → test |
| `sim-plan.yaml` | SIM-2026-014, the authorised plan the validator checks before every run |
| `detections/rules.py` | DET-000 (source health), DET-007/009 (P8-V8), DET-008 v1/v2, DET-010 to DET-014 |
| `pipeline.py` | runs every rule every 30 s; pages the mapped owner (`out/pager.log`); first pass is a baseline. `--v2-admins` uses the admin group |
| `validate.py` | per behaviour: telemetry requirement check, registered test, wait for the page; VALIDATED / SILENT / BLIND / TEST FAILED / NOT TESTABLE |
| `coverage.py` | risks → behaviours → status; UNMAPPED risks |
| `BLINDSPOTS.md` | the three runs, the fixes, what's still weak, and the blind spots |
| `out/` | every real run, CHG-0112 diff and restart proof, CHG-0113 |

Run (lab VM): start the Stage 5 lab and Postgres, then `python3 pipeline.py --v2-admins &` and `python3 validate.py`, then `python3 coverage.py <output>`.
Lab changes left in place: CHG-0112 (start script audit watches), CHG-0113 (Postgres log_line_prefix), the emulator objects made by the tests.

## You're done when

- [ ] Every mapped behavior is validated, or its gap is named.
- [ ] Every fix survives a restart.
- [ ] Something pages when the telemetry itself goes quiet.

## If it doesn't work

- **A detection stays silent for one account.** It may have a user name hard-coded. Read the group instead.
- **A behavior is blind after restart.** The watch was added by a test script. Put it in the start script.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
