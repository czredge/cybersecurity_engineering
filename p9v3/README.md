# P9-V3 · Control Selection

Stage 9 · Security Architecture · Lesson 94 of 98

*You can't buy every control. Choose the right ones and explain the risk you're accepting.*

**Book and video:** chapter P9-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Explain control choices and residual risks.

## Before you start

Your P9-V1 requirements and P9-V2 review. Time: about 90 minutes, including the video.

## Files

In this folder:

- `appetite.yaml`
- `choose.py`
- `choose_v1.py`
- `CONTROLS.md`
- `controls.yaml`
- `layers.py`
- `out/` (18 files)
- `proto/` (17 files)
- `requirements.yaml`
- `risks.csv`
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. List candidate controls of all four kinds in `controls.yaml`, each with its root cause, requirements, labeled cost, effect, and evidence.
2. Prototype the ones you'd bet on: for example `mfa_test.sh` for a second factor, `lock_test.py` for a backup copy the server can't destroy, and the assistant's database test.
3. Choose within the budget: `python3 choose.py`. Make every MUST requirement a constraint.
4. Check the layers: `python3 layers.py`. Explain each failure rather than changing numbers until it passes.
5. Write `CONTROLS.md`: what's chosen, what's left, its rating, who decides, and what the model can't see.

## About this kit

| Path | What it is |
|---|---|
| `controls.yaml` | 20 candidate controls: type, root cause, requirements supported/satisfied, year-1 cost, effects on risks, evidence |
| `choose.py` | exhaustive selection within a budget; v2 makes every MUST requirement a constraint (`choose_v1.py` didn't) |
| `layers.py` | defence in depth: ≥ 2 control types per High/Very high risk, one preventive or detective |
| `CONTROLS.md` | the decision document: what was chosen and why, what's left, who decides |
| `proto/mfa/` | C01: test sshd on 2223 with key + TOTP for role-admins; `mfa_test.sh` logs in for real |
| `proto/backup/` | C03: object lock in the emulator, attacked with the server's own key |
| `proto/assistant/` | C07: RLS v1 (fails) vs token-scoped function v2, in Postgres |
| `proto/webhook/` | C10: HMAC signature, freshness and replay checks |
| `proto/detect/` | C11: DET-007 every 30 s on the live recording; measured latency |
| `risks.csv`, `requirements.yaml`, `appetite.yaml` | from P9-V1; risks.csv adds K12 (forged payment confirmations, from P9-V2 RC5) |
| `out/` | every real run |

Lab changes left in place: CHG-0111 (vetadmin added to role-admins, TOTP enrolled; the Stage 5 sshd has UsePAM no, so nothing changes there),
the `p9v3_booking` database, and the emulator buckets. The C01 test sshd is stopped and `/etc/pam.d/sshd` restored (`proto/mfa/down.sh`).

## You're done when

- [ ] Every control has a labeled cost and an evidence column.
- [ ] The choice meets every MUST requirement within budget.
- [ ] Every residual risk has a rating and a decider, and untested controls are named.

## If it doesn't work

- **The search drops a tested control.** It optimizes risk numbers alone. Add the requirements as constraints.
- **A control fails for one account.** Check how it's keyed, such as by group membership.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
