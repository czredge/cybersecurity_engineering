# P8-V2 · Investigation

Stage 8 · Operations and Response · Lesson 84 of 98

*Logs from five systems, one incident. Reconstruct the attack timeline from the evidence.*

**Book and video:** chapter P8-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Reconstruct a simulated incident from collected evidence, and score it.

## Before you start

A disposable lab VM with sshd, dnsmasq, auditd, and the moto cloud emulator. Time: about 90 minutes, including the video.

## Files

In this folder:

- `answer-key/` (1 file)
- `collected/` (7 files)
- `investigate.py`
- `investigate_v1.py`
- `investigation-worksheet.md`
- `INVESTIGATION.md`
- `out/` (6 files)
- `score.py`
- `sim/` (2 files)

## Steps

The options below are the ones used in the video.

1. Get the simulation approved in `sim-plan.yaml`, then run it. It writes an answer key that the investigation never reads.
2. Note each source's time format and precision, and normalize everything to UTC, keeping the file and line each event came from.
3. Reconstruct the timeline with `python3 investigate.py`, which reads only the collected evidence.
4. Join sources with named pivots: the same process ID, the same second and argument, the same key.
5. Write the findings, gaps, and blind periods, with upper bounds marked.
6. Score yourself against the answer key: `python3 score.py`.

## About this kit

Reconstruct a simulated compromise (SIM-2026-012) from identity, endpoint, network and cloud evidence.

```bash
sudo bash sim/simulate_incident.sh   # LAB ONLY; authorised plan + window checked. Writes collected/ and the hidden answer-key/
python3 investigate.py               # timeline from collected/ only → out/investigate-run.txt, out/timeline.json
python3 score.py                     # AFTER the investigation: compare with answer-key/truth.txt
```

- Needs the Stage 5 lab (`p5v2`: sshd on 2222, dnsmasq on 127.0.0.2, the moto cloud-API emulator with its request recorder) and auditd. All keys are fake lab keys.
- `collected/`: the raw evidence as collected on 2026-11-04 (16:00 local).
  - sshd.log has no timestamps (sshd -E);
  - dnsmasq logs local time with no year;
  - the cloud recorder only has X-Amz-Date (UTC, whole seconds);
  - audit records are printed in local time.
- `investigate_v1.py` + `out/*-v1*`: the first version scored 6/7. It missed `id`/`hostname` (a trailing space in the arguments) and the crontab spool write (the audit record's path is relative). v2 scored 7/7.
- `INVESTIGATION.md`: timeline, pivots, findings, gaps. `investigation-worksheet.md`: template.
- **Left in place on purpose** for P8-V4 and P8-V5: vetadmin's crontab line (`# P8-V2-SIM beacon`, runs /bin/true) and `~vetadmin/.aws/credentials` (fake key). Emulator state is lost when the container restarts.

## You're done when

- [ ] Every timeline line cites its source and line.
- [ ] Every join names its pivot.
- [ ] Upper bounds, gaps, and blind periods are marked, and the score is recorded.

## If it doesn't work

- **A command never matches.** Check for trailing spaces in parsed arguments.
- **A file write is missing.** The audit path may be relative. Resolve it against the working directory.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
