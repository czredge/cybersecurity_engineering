# P8-V7 · Incident Communication

Stage 8 · Operations and Response · Lesson 89 of 98

*Engineers want details, executives want impact. Write incident updates that work for both.*

**Book and video:** chapter P8-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Write technical and management updates from the incident record, and check them.

## Before you start

Your INC-0043 record. Time: about 60 minutes, including the video.

## Files

In this folder:

- `comms_check.py`
- `comms_check_v1.py`
- `INC-0043.yaml`
- `out/` (5 files)
- `templates/` (2 files)
- `updates/` (3 files)
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Check the record first, including the handover, and fix what's stale.
2. Write the technical update: status and how it was verified, a UTC timeline citing evidence, findings with confidence, done and open actions with owners, unknowns, indicators, and the time of the next update.
3. Write the management update: what happened, what it means, what you need from the reader, and what happens next, in plain words and local time. Include one decision with an owner and a deadline.
4. Define every timing metric, and say which start point you use.
5. Run `python3 comms_check.py`, fix every overclaim, and keep both versions.
6. Read every claim against the record yourself.

## About this kit

Everything here is simulated and fictional (ExampleVet, `.example` domains, lab keys). No secrets.

| File | What it is |
|---|---|
| `INC-0043.yaml` | the incident record, the single source for every update (handover fixed in this video) |
| `updates/tech-update-3.md` | technical update for Security, IT admin and the cloud owner (UTC, evidence IDs, owners) |
| `updates/mgmt-update-3-v1.md` | first management draft, kept with its mistakes |
| `updates/mgmt-update-3.md` | corrected management update |
| `comms_check.py` | checks both updates against the record (v2: also checks the record's handover) |
| `comms_check_v1.py` | v1, whose overclaim report printed empty regex groups |
| `out/check-run1…4.txt` | real runs: 16/19 → 16/20 → 20/20 → 20/20 |
| `out/INC-0043-before.yaml` | the record with the stale handover |
| `templates/` | blank technical and management templates |
| `WORKSHEET.md` | the practical |

Run: `python3 comms_check.py INC-0043.yaml updates/tech-update-3.md updates/mgmt-update-3.md`

The checker tests facts it can see: times, statuses, risks, unknowns, jargon, sentence length.
It cannot tell whether a description of the data is accurate. Run 3 passed with "names and contact details"
when the record says only "client names, personal data". A human caught that. Read the update against the record yourself.

Timing metrics used (from the record, UTC): TTD (time to detect: first malicious event 20:59:59Z → alert 00:40:00Z = 3h40m01s),
TTA (time to acknowledge: alert → analyst on it, 1m), TTC (time to contain: alert → containment 00:53:08Z = 13m08s),
TTR (time to recover: containment → verified recovery 01:09:53Z = 16m45s; alert → recovery = 29m53s, as used in P8-V5).
State which start point you use whenever you quote one.

## You're done when

- [ ] Every fact matches the record.
- [ ] The management update has a decision, an owner, and a deadline, and no jargon.
- [ ] No overclaims remain, and you've read every claim against its source.

## If it doesn't work

- **The update lists done actions as next.** The record's handover is stale. Fix the record, then the update.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
