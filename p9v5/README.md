# P9-V5 · Operating Model and Economics

Stage 9 · Security Architecture · Lesson 96 of 98

*A security plan without costs is a wish list. Build an operating plan where every number has an assumption behind it.*

**Book and video:** chapter P9-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Present an operating plan with explicit assumptions.

## Before you start

Your P9-V3 control set and P9-V4 detection map. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `assumptions.yaml`
- `opmodel.py`
- `calendar.yaml`
- `sensitivity.py`
- `backup_fresh.py`
- `OPERATING-PLAN.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. List every recurring task, its owner, and the evidence that proves it was done.
2. Put every number in `assumptions.yaml`, with a label, a source, and a range.
3. Compare ways to answer the pager: `python3 opmodel.py`. Check coverage minute by minute over a week with `calendar.yaml`.
4. Find which numbers decide the choice: `python3 sensitivity.py`. Test pairs as well as one at a time.
5. Check that what the plan assumes is running really is, for example with `python3 backup_fresh.py`.
6. Write `OPERATING-PLAN.md` on one page: the choice, the cost, what's accepted, and what you'll measure next.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every number is labeled, with a source and a range.
- [ ] The deciding assumptions are named.
- [ ] Everything the plan relies on is checked as running, and the plan fits one page.

## If it doesn't work

- **An assumption changes nothing.** Remove it; it's dead weight.
- **A backup job never ran.** Check that its scheduler is running, and add a freshness check.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
