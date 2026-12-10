# P6-V6 · Reliability and Operations

Stage 6 · Analytics Platforms · Lesson 69 of 98

*Alerts arriving minutes late are alerts arriving too late. Diagnose an ingestion bottleneck step by step.*

**Book and video:** chapter P6-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Diagnose an ingestion bottleneck, fix it, and record the platform's capacity.

## Before you start

A disposable lab VM with the P6-V2 platform. Time: about 90 minutes, including the video.

## Files

In this folder:

- `bottleneck-worksheet.md`
- `loadgen.py`
- `monitor.py`
- `ops_check.py`
- `out/` (14 files)
- `processor_v2.py`
- `processor_v3.py`
- `reconcile.py`
- `step.sh`

## Steps

The options below are the ones used in the video.

1. Apply stepped load and measure every stage's rate, backlog, and lag: `bash step.sh`, which runs `loadgen.py` and `monitor.py`.
2. Find the first stage that can't keep up.
3. Profile it before changing anything, for example with Python's profiler under a burst.
4. Fix the biggest cost (compare `processor_v2.py` with `processor_v3.py`), and measure again.
5. Reconcile written against stored: `python3 reconcile.py`.
6. Turn measurements into alerts with `python3 ops_check.py`, and check they stay quiet on a healthy run.
7. Write down your capacity, and the hardware you measured it on, in `bottleneck-worksheet.md`.

## About this kit

Uses the P6-V2 lab platform (`/home/student/labs/cybersecurity_engineering/p6v2`: OTel agent → gateway → processor → PostgreSQL on 5545 → detect.py). Fictional host and users.

| File | What |
|---|---|
| `loadgen.py RATE SECONDS` | sshd-style lines into the platform's source log |
| `monitor.py SECONDS OUT.csv` | per-stage rate, backlog, p95 lag, CPU (incl. Postgres) every 2 s |
| `step.sh NAME` | stepped load + monitor (`RATES`, `SECS`, `MON` env vars) |
| `processor_v2.py` / `processor_v3.py` | before / after: per-batch connect + executemany → persistent connection + COPY + atomic offset file |
| `reconcile.py SINCE` | written vs stored, missing, duplicates |
| `ops_check.py RUN.csv` | operational alert rules |
| `out/` | run1-v2 (50–800/s), run2-v2 (2k–10k/s), run3-v3 (2k–20k/s), run4-v3 (60 s at 10k/s), profile, reconciles, alerts, capacity |

Measurement caveats (real, kept): backlog spikes in run2/run3 (e.g. 154,628 KB) are reads of the processor's offset file while it was being truncated, fixed in v3; under heavy load the monitor's own sampling stretched to ~5–6 s; run4's processor CPU column tracked the wrong PID (a wrapper shell), so it reads 0.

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
