# P8-V2 · Investigation

Stage 8 · Operations and Response · Lesson 84 of 98

*Logs from five systems, one incident. Reconstruct the attack timeline from the evidence.*

**Book and video:** chapter P8-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Reconstruct a simulated incident from collected evidence, and score it.

## Before you start

A disposable lab VM with sshd, dnsmasq, auditd, and the moto cloud emulator. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `sim-plan.yaml`
- `investigate.py`
- `score.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Get the simulation approved in `sim-plan.yaml`, then run it. It writes an answer key that the investigation never reads.
2. Note each source's time format and precision, and normalize everything to UTC, keeping the file and line each event came from.
3. Reconstruct the timeline with `python3 investigate.py`, which reads only the collected evidence.
4. Join sources with named pivots: the same process ID, the same second and argument, the same key.
5. Write the findings, gaps, and blind periods, with upper bounds marked.
6. Score yourself against the answer key: `python3 score.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every timeline line cites its source and line.
- [ ] Every join names its pivot.
- [ ] Upper bounds, gaps, and blind periods are marked, and the score is recorded.

## If it doesn't work

- **A command never matches.** Check for trailing spaces in parsed arguments.
- **A file write is missing.** The audit path may be relative. Resolve it against the working directory.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
