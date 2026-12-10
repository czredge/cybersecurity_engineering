# P9-V1 · Business Requirements and Risk

Stage 9 · Security Architecture · Lesson 92 of 98

*Security architecture starts with the business, not the firewall. Turn a business scenario into security requirements.*

**Book and video:** chapter P9-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Translate a business scenario into testable security requirements.

## Before you start

Your earlier stage projects, for their measurements. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `assets.csv`
- `bia.py`
- `requirements-v1.yaml`
- `reqcheck.py`
- `gaps.py`
- `decisions.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Read the scenario and the interview notes. Ask each owner what happens at each hour of an outage, and label every number with its source.
2. List the assets in `assets.csv`, each with a business owner, a custodian, and its confidentiality, integrity, and availability needs.
3. Build the business impact over time, and derive MTD, RTO, and RPO on one clock: `python3 bia.py`.
4. Record the risk appetite: who may accept which risks, and score the risks.
5. Write the requirements: each a testable "shall", with an owner, a priority, traces, and an acceptance test with a number. Compare with the bad first draft in `requirements-v1.yaml`.
6. Check them with `python3 reqcheck.py`, then compare them with your measurements: `python3 gaps.py`. Record your design decisions in `decisions.md`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every number is labeled with its source.
- [ ] MTD, RTO, and RPO are derived on one clock.
- [ ] Every requirement passes the checker, and the gaps against measurements are listed.

## If it doesn't work

- **The RTO looks too short.** You may have counted the decision time twice. Start the clock at the loss.
- **An estimate meets the target.** Estimates never meet a requirement. Mark it unverified, and add the decision time.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
