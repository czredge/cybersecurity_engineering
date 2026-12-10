# P8-V9 · Stage 8 Project

Stage 8 · Operations and Response · Lesson 91 of 98

*Your Stage 8 portfolio project: investigate a full compromise, contain it, recover, and present the lessons.*

**Book and video:** chapter P8-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Investigate a simulated compromise, preserve evidence, contain it, recover, and present the lessons learned.

## Before you start

The labs from P8-V1 to P8-V8. Time: about 20 to 25 hours.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `render_timeline.py`
- `check_package.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Run SIM-2026-013 under your own approved plan, or use the provided collection. Clean up the lab afterward.
2. Preserve the evidence first, in a register with hashes.
3. Build the package:

| Item | From | What it contains |
| --- | --- | --- |
| Incident timeline | P8-V2 | Generated from the record with `render_timeline.py`, so they can't drift |
| Case record | P8-V3 | Evidence IDs, findings with confidence, owners, escalations, handover |
| Containment rationale | P8-V4 | Options tested, kept, and rejected, with rollbacks |
| Recovery validation | P8-V5 | Sweep, verification, and what you couldn't verify |
| Stakeholder update | P8-V7 | Technical and management updates from the record |
| Improvement backlog | P8-V8 | Tasks with owners and acceptance tests |

4. Run `python3 check_package.py` and the P8-V7 communications checker, and score your timeline only after you've written it.
5. Read every claim against its source yourself.

**Rubric:** the same six questions as every stage, each scored 0, 1, or 2.

## You're done when

- [ ] Both checkers pass, and your timeline is scored.
- [ ] Evidence was registered before anything changed.
- [ ] Your lessons learned explain why some detections stayed silent.

## If it doesn't work

- **Durations don't match.** Compare seconds, not text.
- **Times ending in Z aren't checked.** The pattern may skip them; check the checker.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
