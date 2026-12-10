# P6-V6 · Reliability and Operations

Stage 6 · Analytics Platforms · Lesson 69 of 98

*Alerts arriving minutes late are alerts arriving too late. Diagnose an ingestion bottleneck step by step.*

**Book and video:** chapter P6-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Diagnose an ingestion bottleneck, fix it, and record the platform's capacity.

## Before you start

A disposable lab VM with the P6-V2 platform. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `step.sh`
- `loadgen.py`
- `monitor.py`
- `processor_v2.py`
- `processor_v3.py`
- `reconcile.py`
- `ops_check.py`
- `bottleneck-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Apply stepped load and measure every stage's rate, backlog, and lag: `bash step.sh`, which runs `loadgen.py` and `monitor.py`.
2. Find the first stage that can't keep up.
3. Profile it before changing anything, for example with Python's profiler under a burst.
4. Fix the biggest cost (compare `processor_v2.py` with `processor_v3.py`), and measure again.
5. Reconcile written against stored: `python3 reconcile.py`.
6. Turn measurements into alerts with `python3 ops_check.py`, and check they stay quiet on a healthy run.
7. Write down your capacity, and the hardware you measured it on, in `bottleneck-worksheet.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] You've named the bottleneck from measurements, and confirmed it with a profile.
- [ ] Reconciliation shows nothing missing and no duplicates.
- [ ] Your capacity figure includes the hardware.
- [ ] Your alerts fire under overload and stay quiet when healthy.

## If it doesn't work

- **Backlog jumps to impossible values.** The offset file is being read mid-write. Write atomically.
- **An alert fires on a healthy run.** Add a floor, such as 5 MB, so normal jitter doesn't alert.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
