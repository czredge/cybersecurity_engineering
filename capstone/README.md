# Capstone · Build, Monitor and Defend It All

Professional Capstone · Lesson 98 of 98

*Nine stages, one environment. Build, secure, monitor and defend a small organization, then present it like a security engineer.*

**Book and video:** chapter Capstone of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build, secure, monitor, and defend a small organization's lab environment, then present it, including what it still can't detect or prevent.

## Before you start

Stages 1 to 9 complete, with their projects. Time: about 30 to 40 hours, plus the presentation.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `index.yaml`
- `CANNOT.md`
- `capstone_check.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Read the brief. Use your own fictional organization, or extend ExampleVet. Reserved addresses and `.example` domains only, and no secrets in the package.
2. Assemble the ten deliverables, and list every one and its files in `index.yaml`. Don't rewrite evidence for the occasion: failing results go in as they are.

| Deliverable | Learned in |
| --- | --- |
| Architecture and assets | Stages 3 and 9 |
| Risks and a threat model | Stages 3 and 9 |
| Hardened configuration, verified | Stage 4 |
| Automation that survives a restart | Stages 2 and 9 |
| Telemetry pipeline with health checks | Stages 5 and 6 |
| Detections tested end to end | Stages 7 and 9 |
| Incident report | Stage 8 |
| Recovery evidence | Stage 8 |
| Detection value assessment | Stages 7 and 9 |
| One-page management summary | Stage 9 |

3. Write an approved demonstration plan, like SIM-2026-015, with a window and markers. For each step, write the expected detection and prevention before you run it, and include at least one step that attacks the monitoring itself.
4. Run it, verify that each step happened, and compare expected with observed. Fix what you can, and run it again.
5. Write `CANNOT.md`: what isn't detected, what isn't prevented, what's weak, and what can't be caught by design.
6. Run `python3 capstone_check.py`, then read the summary as the owner would. Try the draft with planted mistakes too.
7. Clean up the lab after each run, and keep the cleanup record.
8. Present in fifteen minutes: the organization and what matters, what you built and how you know it works, the demonstration (expected against observed), what it can't detect or prevent and what fixing that would cost, and the decisions you need from the owner.

**Assessment:** the same six questions as every stage (understanding, implementation, verification, troubleshooting, communication, and judgment), plus honesty. A short, real list of what you can't catch beats a long list of what you claim to.

## You're done when

- [ ] All ten deliverables are listed in `index.yaml`, with their evidence.
- [ ] Every demonstration step has an expected result written first, and an observed result.
- [ ] `CANNOT.md` lists what isn't detected, isn't prevented, is weak, and can't be caught by design.
- [ ] The checker passes, you've read the summary as the owner, and the lab is cleaned up.

## If it doesn't work

- **Events during an outage never page.** The pipeline may baseline everything at restart. Keep state across restarts.
- **Nothing notices the pipeline stopped.** Add a watchdog that runs outside the pipeline and checks its heartbeat.
- **Your report says a step didn't page.** Check the pager log. Your matching may stop at the first match.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
