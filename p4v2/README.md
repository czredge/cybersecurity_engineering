# P4-V2 · Endpoint and Server Security

Stage 4 · Infrastructure Security · Lesson 47 of 98

*A fresh install is not a secure one. Harden Linux and Windows lab servers and check every change.*

**Book and video:** chapter P4-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Harden Linux and Windows lab systems, and handle configuration drift properly.

## Before you start

A Linux lab VM you can snapshot; optionally a Windows lab VM. Time: about 90 minutes, including the video.

## Files

In this folder:

- `check_linux.sh`
- `drift.py`
- `drift_simulate.sh`
- `harden_linux.sh`
- `hardening-worksheet.md`
- `outputs/` (10 files)
- `windows/` (2 files)

## Steps

The options below are the ones used in the video.

**Linux**

1. Take a snapshot. Record the starting state, harden, and check again:

```
sudo bash harden_linux.sh before
sudo bash check_linux.sh          # some of 7 controls fail
sudo bash harden_linux.sh harden
sudo bash check_linux.sh          # 7 of 7
```

2. Drift: record a baseline, simulate a change, and detect it:

```
sudo python3 drift.py baseline
sudo bash drift_simulate.sh
sudo python3 drift.py check
```

3. Fix the drift properly: find what changed it and why, and fix the cause. Re-applying the setting isn't remediation.

**Windows (lab VM only, untested by the course)**

4. Take a snapshot. In PowerShell as administrator, run `.\check-windows.ps1`, then `.\harden-windows.ps1`, then check again. Save both outputs.

**Worksheet**

5. In `hardening-worksheet.md`, for each control: what it does, the benchmark item it relates to, its operational impact, and any exception you'd justify.

## You're done when

- [ ] The Linux check passes 7 of 7, with before and after outputs saved.
- [ ] You've detected drift, and fixed its cause.
- [ ] Each control has a benchmark reference and an operational impact.

## If it doesn't work

- **A control fails right after hardening.** Check the effective state, not the file. In the video, Redis restarted before the old process released its port.
- **Windows says scripts are disabled.** In the lab only: `Set-ExecutionPolicy -Scope Process Bypass`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
