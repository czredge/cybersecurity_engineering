# P8-V5 · Eradication and Recovery

Stage 8 · Operations and Response · Lesson 87 of 98

*Cleaning up an attack means proving it's gone. Remove persistence and verify the system is clean.*

**Book and video:** chapter P8-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Recover a lab system and verify its state.

## Before you start

Your P8-V4 containment and the INC-0043 record. Time: about 75 minutes, including the video.

## Files

In this folder:

- `change_records.csv`
- `eradicate.sh`
- `INC-0043.md`
- `INC-0043.yaml`
- `known-changes.json`
- `out/` (9 files)
- `parse_audit.py`
- `quarantine/` (3 files)
- `r1.py`
- `RECOVERY.md`
- `sweep.py`

## Steps

The options below are the ones used in the video.

1. Sweep every persistence location for every local account: `python3 sweep.py`. Classify each changed file against a known fact, or flag it as unexplained.
2. Search the same files for the incident's indicators, because modification times can be reset.
3. Check that containment is still in place, and re-apply anything that was lost.
4. Under a change record, copy what you remove to quarantine with its hash, then remove it.
5. Rotate exposed credentials, and move secrets out of personal home directories.
6. Restore logging, and note what can't be verified.
7. Verify with the attacker's own steps and the business checks, run the sweep again, and re-verify the evidence register.

## About this kit

```bash
python3 sweep.py 2026-11-04T20:59:50Z   # persistence sweep: changes since the incident start + indicator search
sudo bash eradicate.sh                  # LAB ONLY: CHG-0108; checks containment, removes persistence, rotates the cloud key, restores logging, verifies (14 checks)
```
- `RECOVERY.md`: what was found, done and verified. `INC-0043.yaml`/`.md`: the record, now recovered (P8-V3 checker: 14/14; the first run scored 13/14).
- `known-changes.json`: the sweep's list of explained changes (from the INC-0043 timeline and the containment log).
- `quarantine/`: what was removed, with SHA256SUMS. The credentials file is a fake lab key.
- `out/`: sweeps before/after, recovery log, verification, DET-001 run over our own change (with and without CHG-0108).
- Needs `p5v2` (services), `p8v3` (evidence register, case checker), `p8v4/keys/admin-new` (the rotated admin key, not in this kit), and `r1.py`/`parse_audit.py` (P7-V5).

Lab only. The cloud is an emulator, so old-key deactivation and the bucket object's integrity can't be verified here. All names and keys are fictional.

## You're done when

- [ ] Every changed file is explained, and the indicator search is clean.
- [ ] Removed items are quarantined with hashes, under a change record.
- [ ] Every verification passes, and what you couldn't verify is written down.

## If it doesn't work

- **A control is missing after a restart.** Re-apply it, and add an action to make it persistent.
- **Your own change alerts.** Record it as a change, and check the detection still fires without the record.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
