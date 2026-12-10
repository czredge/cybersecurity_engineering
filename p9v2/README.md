# P9-V2 · Architecture and Trust

Stage 9 · Security Architecture · Lesson 93 of 98

*The design diagram says it's secure. Find the failure paths it doesn't show.*

**Book and video:** chapter P9-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Review a design and identify its failure paths.

## Before you start

Your P9-V1 requirements and the lab VM. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `design.yaml`
- `verify.py`
- `diagram.py`
- `review.py`
- `TRIAGE.md`
- `REVIEW.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Model the design in `design.yaml`: trust zones, components, data flows (with data, authentication, and encryption), credentials, dependencies, and claims about what exists.
2. Check every claim against the lab: `python3 verify.py`.
3. Draw the diagram from the model: `python3 diagram.py`.
4. Review it as drawn, then as built: `python3 review.py`. List every path, not just the shortest.
5. Read every path hop by hop, and mark it real, residual, or artifact in `TRIAGE.md`.
6. Change the design, re-run, and see what disappears and what doesn't.
7. Write `REVIEW.md`: findings, root causes, the requirement each breaks, and what the next version must show.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every claim about existing systems is checked.
- [ ] The review is of the design as built.
- [ ] Every path is triaged, and findings are grouped into root causes tied to requirements.

## If it doesn't work

- **A check finds nothing wrong.** Check the right system: segmentation lives on the router, not the server.
- **A fix doesn't remove a path.** The model may express the same access twice, as a credential and as a flow. Fix both.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
