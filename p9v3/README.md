# P9-V3 · Control Selection

Stage 9 · Security Architecture · Lesson 94 of 98

*You can't buy every control. Choose the right ones and explain the risk you're accepting.*

**Book and video:** chapter P9-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Explain control choices and residual risks.

## Before you start

Your P9-V1 requirements and P9-V2 review. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `controls.yaml`
- `mfa_test.sh`
- `lock_test.py`
- `choose.py`
- `layers.py`
- `CONTROLS.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. List candidate controls of all four kinds in `controls.yaml`, each with its root cause, requirements, labeled cost, effect, and evidence.
2. Prototype the ones you'd bet on: for example `mfa_test.sh` for a second factor, `lock_test.py` for a backup copy the server can't destroy, and the assistant's database test.
3. Choose within the budget: `python3 choose.py`. Make every MUST requirement a constraint.
4. Check the layers: `python3 layers.py`. Explain each failure rather than changing numbers until it passes.
5. Write `CONTROLS.md`: what's chosen, what's left, its rating, who decides, and what the model can't see.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every control has a labeled cost and an evidence column.
- [ ] The choice meets every MUST requirement within budget.
- [ ] Every residual risk has a rating and a decider, and untested controls are named.

## If it doesn't work

- **The search drops a tested control.** It optimizes risk numbers alone. Add the requirements as constraints.
- **A control fails for one account.** Check how it's keyed, such as by group membership.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
