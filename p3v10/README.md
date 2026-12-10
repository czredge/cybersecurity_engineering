# P3-V10 · The Pyramid of Pain

Stage 3 · Security Foundations · Lesson 41 of 98

*Blocking an attacker's IP feels good and stops almost nothing. The Pyramid of Pain shows what actually hurts attackers.*

**Book and video:** chapter P3-V10 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare blocking an IP address with detecting the behavior, and improve the detection.

## Before you start

A disposable lab VM; the lab runs as root. Time: about 60 minutes, including the video.

## Files

In this folder:

- `blocklist.txt`
- `compare-worksheet.md`
- `demo-output.txt`
- `detect_mass_change.sh`
- `ioc_check.sh`
- `netlab.sh`
- `payload/` (1 file)
- `pyramid_demo.sh`
- `setup_lab7.sh`
- `simulate_ransomware.sh`
- `slow_variant.sh`

## Steps

The options below are the ones used in the video.

1. Start the lab network: `sudo bash netlab.sh up`.
2. Run the demo, and read every step's output: `sudo bash pyramid_demo.sh`.
3. Fill in the kit's `compare-worksheet.md`: for each approach, how the attacker evades it, what that costs them, false alarms, deployment, and maintenance.
4. Improve the detection so the slow variant (`slow_variant.sh`) is caught, and check whether the legitimate migration still causes a false alarm.
5. Clean up: `sudo bash netlab.sh down`.

## You're done when

- [ ] The worksheet compares both approaches on all five points.
- [ ] Your improved detection catches the slow variant, and you've recorded its false alarms.

## If it doesn't work

- **`netlab.sh up` fails.** It needs root and network namespaces. Run it on the lab VM, not inside a container without privileges.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
