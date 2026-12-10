# P9-V1 · Business Requirements and Risk

Stage 9 · Security Architecture · Lesson 92 of 98

*Security architecture starts with the business, not the firewall. Turn a business scenario into security requirements.*

**Book and video:** chapter P9-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Translate a business scenario into testable security requirements.

## Before you start

Your earlier stage projects, for their measurements. Time: about 90 minutes, including the video.

## Files

In this folder:

- `appetite.yaml`
- `assets.csv`
- `bia.py`
- `bia_v1.py`
- `decisions.md`
- `gaps.py`
- `impact-model.yaml`
- `inputs/` (1 file)
- `out/` (11 files)
- `reqcheck.py`
- `reqcheck_v1.py`
- `requirements-v1.yaml`
- `requirements.yaml`
- `risks-v1-accept.csv`
- `risks.csv`
- `scenario/` (2 files)
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Read the scenario and the interview notes. Ask each owner what happens at each hour of an outage, and label every number with its source.
2. List the assets in `assets.csv`, each with a business owner, a custodian, and its confidentiality, integrity, and availability needs.
3. Build the business impact over time, and derive MTD, RTO, and RPO on one clock: `python3 bia.py`.
4. Record the risk appetite: who may accept which risks, and score the risks.
5. Write the requirements: each a testable "shall", with an owner, a priority, traces, and an acceptance test with a number. Compare with the bad first draft in `requirements-v1.yaml`.
6. Check them with `python3 reqcheck.py`, then compare them with your measurements: `python3 gaps.py`. Record your design decisions in `decisions.md`.

## About this kit

| File | What it is |
|---|---|
| `scenario/business-brief.md`, `scenario/interviews.md` | the business scenario and 15 interview notes (N1–N15) |
| `assets.csv` | critical assets with business owners, custodians, data and C/I/A needs |
| `impact-model.yaml` | impact over time per process, each number labelled and sourced |
| `appetite.yaml` | impact scale, unacceptable level, risk rating bands, who may accept what |
| `bia.py` | impact levels → MTD → max RTO and RPO (v2; `bia_v1.py` double-counted the decision time) |
| `risks.csv` | K1–K11: likelihood × impact, treatment or acceptance |
| `requirements-v1.yaml` + `risks-v1-accept.csv` | the first draft, kept with its mistakes |
| `requirements.yaml` | REQ-01–REQ-13: testable, owned, traced, design-neutral |
| `reqcheck.py` | 10 checks (v2 adds A1: each acceptance test checks its own target). `reqcheck_v1.py` has 9 |
| `gaps.py` | each requirement against what's been measured: MET / GAP / GAP-EST / UNVERIFIED / NONE |
| `inputs/measured.csv` | measured and estimated capability from Stages 2, 4, 5 and 8, each with its source |
| `decisions.md` | how the conflicts were resolved |
| `out/` | every real run |

Run: `python3 bia.py && python3 reqcheck.py requirements.yaml && python3 gaps.py`

## You're done when

- [ ] Every number is labeled with its source.
- [ ] MTD, RTO, and RPO are derived on one clock.
- [ ] Every requirement passes the checker, and the gaps against measurements are listed.

## If it doesn't work

- **The RTO looks too short.** You may have counted the decision time twice. Start the clock at the loss.
- **An estimate meets the target.** Estimates never meet a requirement. Mark it unverified, and add the decision time.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
