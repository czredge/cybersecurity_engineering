# P7-V3 · Detection Requirements

Stage 7 · Detection Engineering · Lesson 74 of 98

*Great detections start on paper. Write a detection spec before writing a single rule.*

**Book and video:** chapter P7-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write a detection specification, lint it against the environment, and turn every gap into a change request.

## Before you start

Your P7-V1 behavior description and your Stage 5 artifacts. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `spec-template.yaml`
- `attack_map.py`
- `spec_lint.py`
- `DET-001-cron-persistence.yaml`
- `spec-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Copy `spec-template.yaml`, and start from your behavior description. Fill in purpose, hypothesis, protected asset, ATT&CK (`attack_map.py` checks the IDs), and the rationale.
2. List the required telemetry: source, events, paths, fields, and freshness.
3. Measure the benign baseline, for example from the package log, and plan your positive and negative tests.
4. Complete the rest of the record: known false positives, blind spots, severity, investigation steps, owner, version, review date, maintenance triggers, and cost.
5. Lint it: `python3 spec_lint.py DET-001-cron-persistence.yaml`. It checks your collection plan, schema mapping, audit rules, filters, assets, and ATT&CK.
6. Turn every failure into a change request with an owner and a due date, and lint again. Use `spec-worksheet.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every field of the required record is filled in.
- [ ] The baseline is measured, not guessed.
- [ ] The linter shows no failures; every gap is an open change request with an owner.

## If it doesn't work

- **A required field isn't in the mapping.** Check what the parser really emits. It may be a documentation gap, or a field that can't exist.
- **The linter passes, but the evidence is dropped.** Check old pipeline filters against the new detection.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
