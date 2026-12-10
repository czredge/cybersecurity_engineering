# P3-V7 · The Security Lifecycle

Stage 3 · Security Foundations · Lesson 38 of 98

*When an incident hits, who does what? Map the controls and the owners behind every stage of the security lifecycle.*

**Book and video:** chapter P3-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map controls and owners to an incident scenario, and pick the three gaps to fix first.

## Before you start

Your lab VM. Take a snapshot first; the lab encrypts test files. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `setup_lab7.sh`
- `detect_mass_change.sh`
- `simulate_ransomware.sh`
- `restore_and_verify.sh`
- `incident-scenario.md`
- `controls.csv`
- `lifecycle_map.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Set up the lab: `sudo bash setup_lab7.sh`. It creates 36 fictional files, a backup, and its hash manifest.
2. Optional, to see the video's run: `bash detect_mass_change.sh` (OK), `bash simulate_ransomware.sh`, `bash detect_mass_change.sh` again (ALERT), then `bash restore_and_verify.sh`.
3. Choose a scenario: this ransomware case, a lost manager laptop, or a stolen contractor password. Write a short timeline in the kit's `incident-scenario.md`.
4. List controls for all six functions in `controls.csv`, each with an owner and a status: tested, untested, or missing.
5. Run `python3 lifecycle_map.py controls.csv`. A control only counts with an owner and tested evidence.
6. Pick the three gaps you'd fix first, and say why.
7. Optional, and worth it: run a 30-minute tabletop exercise with a friend, using your timeline.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every function has controls with owners and statuses.
- [ ] You've chosen three gaps, with reasons.

## If it doesn't work

- **The simulation seems to do nothing.** Check you ran setup first. The video's first version failed silently too, which is why the kit's version reports every step.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
