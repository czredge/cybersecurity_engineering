# P8-V4 · Containment

Stage 8 · Operations and Response · Lesson 86 of 98

*Pull the plug and you might break the business. Choose proportionate containment, and test it.*

**Book and video:** chapter P8-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Choose and test proportionate containment, with tested rollbacks.

## Before you start

Your INC-0043 record and the lab VM from P8-V2. Time: about 75 minutes, including the video.

## Files

In this folder:

- `contain.sh`
- `CONTAINMENT.md`
- `INC-0043.yaml`
- `keys/` (1 file)
- `metrics.md`
- `out/` (8 files)
- `quarantine/` (1 file)

## Steps

The options below are the ones used in the video.

1. Re-verify the evidence register, then save and hash the state you're about to change.
2. Write the tests as requirements: the attacker's key must be refused from any address, the admin must still get in, the exfiltration domain must not resolve, the booking system must, and cloud logging must be on. Run them first as a baseline.
3. Test each option with `contain.sh`: isolate the server, block the address, replace the key, sinkhole the domain, and restart cloud logging.
4. Record what each option stops and what it breaks, and reject the ones that fail a requirement.
5. Write and test a rollback for every applied control.
6. Record what you couldn't test, update the record, and define your timing metrics in `metrics.md`. Check it with the P8-V3 checker: `python3 ../p8v3/case_check.py INC-0043.yaml`.

## About this kit

```bash
sudo bash contain.sh   # LAB ONLY: starts the Stage 5 lab services, then applies, tests and rolls back containment options for INC-0043
```
- `CONTAINMENT.md`: options, operational impact, tested results, decisions. `metrics.md`: timing metric definitions and INC-0043 values.
- `INC-0043.yaml`: the P8-V3 record, updated (status contained, actions, decisions, metrics). `out/case-check.txt` holds the P8-V3 checker result.
  - The first run scored 13/14: an empty `recovered_utc: ""` is not a time. The key was left out instead.
- `out/`: containment log, test results, pre-containment state with SHA256SUMS. `quarantine/`: the removed key line. `keys/admin-new.pub`: the rotated admin key (the private key isn't in the kit).
- Needs `p5v2` (sshd 2222, dnsmasq 127.0.0.2, the moto emulator, nft) and `p8v3` (the evidence register).
- The emulator's state is lost on container restart, so contain.sh recreates the trail in the stopped state the incident left. It can't test key deactivation.

Lab only. All keys and names are fictional.

## You're done when

- [ ] Evidence was re-verified before and after.
- [ ] Every option was tested against the requirements, with a reason to keep or reject it.
- [ ] Every applied control has a tested rollback, and untestable steps are marked partial.

## If it doesn't work

- **The stolen key still works.** An address block doesn't contain a stolen credential. Replace the key.
- **A cloud key can't be tested.** The emulator doesn't check keys. Mark it partial, not done.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
