# P4-V6 · Cloud Security

Stage 4 · Infrastructure Security · Lesson 51 of 98

*Most cloud breaches are misconfigurations, not hacks. Review a cloud deployment and find what's exposed that shouldn't be.*

**Book and video:** chapter P4-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Review a cloud deployment for unnecessary exposure, and fix it in code.

## Before you start

Your lab VM with OpenTofu, checkov, and moto (a local AWS emulator). No cloud account is needed. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `cloud_review.py`
- `main.tf`
- `main-fixed.tf`
- `exceptions.csv`
- `console_change.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the emulator, and deploy the as-built configuration:

```
moto_server -p 4566 &
cd deploy && tofu init && tofu apply
```

2. Run both reviews, and save the outputs: `checkov -d .`, and `python3 cloud_review.py`.
3. Fix `main.tf`, then plan, apply, and review again, until only accepted exceptions remain. `main-fixed.tf` is the reference.
4. Triage the remaining checkov findings, and record each decision in `exceptions.csv`.
5. Make a console change with `python3 console_change.py`. Show that both `cloud_review.py` and `tofu plan` catch it.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Only accepted exceptions remain, each with a recorded decision.
- [ ] Both the review and the plan catch the console change.

## If it doesn't work

- **Connections to the emulator fail.** Check `moto_server` is running on port 4566, and `provider.tf` points to it.
- **A security group must be replaced.** Changing its description forces replacement; that's expected.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
