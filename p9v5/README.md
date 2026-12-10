# P9-V5 · Operating Model and Economics

Stage 9 · Security Architecture · Lesson 96 of 98

*A security plan without costs is a wish list. Build an operating plan where every number has an assumption behind it.*

**Book and video:** chapter P9-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Present an operating plan with explicit assumptions.

## Before you start

Your P9-V3 control set and P9-V4 detection map. Time: about 75 minutes, including the video.

## Files

In this folder:

- `assumptions.yaml`
- `backup_fresh.py`
- `calendar.yaml`
- `OPERATING-PLAN.md`
- `opmodel.py`
- `out/` (15 files)
- `sensitivity.py`
- `sensitivity_v1.py`
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. List every recurring task, its owner, and the evidence that proves it was done.
2. Put every number in `assumptions.yaml`, with a label, a source, and a range.
3. Compare ways to answer the pager: `python3 opmodel.py`. Check coverage minute by minute over a week with `calendar.yaml`.
4. Find which numbers decide the choice: `python3 sensitivity.py`. Test pairs as well as one at a time.
5. Check that what the plan assumes is running really is, for example with `python3 backup_fresh.py`.
6. Write `OPERATING-PLAN.md` on one page: the choice, the cost, what's accepted, and what you'll measure next.

## About this kit

| File | What it is |
|---|---|
| `assumptions.yaml` | 23 numbers: value, unit, label (measured/estimated/assumed), source, low–high range |
| `opmodel.py` | the plan computed from the assumptions: labour, coverage scenarios A/B/C, year 1 and 2+, REQ-06 coverage over a simulated week. `key=value` arguments to try changes (e.g. `pages_per_week=10`) |
| `sensitivity.py` | one-at-a-time swings, then pairs (v2). `sensitivity_v1.py` only did one at a time |
| `backup_fresh.py` | DET-018: newest backup per repository must be < 26 h old |
| `calendar.yaml` | 12 recurring tasks, owners, proof |
| `OPERATING-PLAN.md` | the plan for the Practice owner |
| `out/` | every real run and measurement: restore drill, pipeline pass time, backup schedule finding, CHG-0114 diff |

Run: `python3 opmodel.py && python3 sensitivity.py && python3 backup_fresh.py`
Lab change left in place: CHG-0114 (the Stage 5 start script starts cron). Two backups were written today.

## You're done when

- [ ] Every number is labeled, with a source and a range.
- [ ] The deciding assumptions are named.
- [ ] Everything the plan relies on is checked as running, and the plan fits one page.

## If it doesn't work

- **An assumption changes nothing.** Remove it; it's dead weight.
- **A backup job never ran.** Check that its scheduler is running, and add a freshness check.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
