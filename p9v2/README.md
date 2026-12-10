# P9-V2 · Architecture and Trust

Stage 9 · Security Architecture · Lesson 93 of 98

*The design diagram says it's secure. Find the failure paths it doesn't show.*

**Book and video:** chapter P9-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Review a design and identify its failure paths.

## Before you start

Your P9-V1 requirements and the lab VM. Time: about 90 minutes, including the video.

## Files

In this folder:

- `design.yaml`
- `diagram.py`
- `out/` (13 files)
- `REVIEW.md`
- `review.py`
- `review_v1.py`
- `review_v2.py`
- `TRIAGE.md`
- `verify.py`
- `WORKSHEET.md`

## Steps

The options below are the ones used in the video.

1. Model the design in `design.yaml`: trust zones, components, data flows (with data, authentication, and encryption), credentials, dependencies, and claims about what exists.
2. Check every claim against the lab: `python3 verify.py`.
3. Draw the diagram from the model: `python3 diagram.py`.
4. Review it as drawn, then as built: `python3 review.py`. List every path, not just the shortest.
5. Read every path hop by hop, and mark it real, residual, or artifact in `TRIAGE.md`.
6. Change the design, re-run, and see what disappears and what doesn't.
7. Write `REVIEW.md`: findings, root causes, the requirement each breaks, and what the next version must show.

## About this kit

| File | What it is |
|---|---|
| `design.yaml` | the supplier's design as a model: zones, components, flows, credentials, dependencies, restore needs, processes, monitoring, and claims about existing systems |
| `verify.py` | runs each claim's check against the lab (2/7 true) |
| `review.py` | failure paths: boundaries, third parties, SPOFs, common-mode, recovery cycles, attack paths, detection. `--as-built VERIFY.txt` applies false claims (v2) |
| `review_v1.py`, `review_v2.py` | v1 reviewed as drawn and showed only the shortest path per pair; v2 ignored a credential's rights (a grant scoped to the client's own rows still counted as full reach). v3 honours scoped grants on both credentials and flows |
| `out/design-scoped-grant.yaml`, `out/mutation-scoped-grant.txt` | worksheet step 6, done: scoping the assistant's grant removes 3 paths (v3); the LLM data finding stays |
| `diagram.py` | generates the data-flow diagram from the same model (`out/design-as-built.png`/`.svg`) |
| `TRIAGE.md` | the 9 attack paths read by hand: 4 real, 1 existing residual, 4 model artefacts |
| `REVIEW.md` | the review memo: 7 root causes, what each breaks, what the next version must show |
| `out/` | every real run |

Run: `python3 verify.py design.yaml > v.txt; python3 review.py design.yaml --as-built v.txt; python3 diagram.py design.yaml d.dot --highlight out/findings.yaml --as-built && dot -Tpng d.dot -o d.png`
The verify checks read the course lab VM's files; on your own lab, change the check commands.

## You're done when

- [ ] Every claim about existing systems is checked.
- [ ] The review is of the design as built.
- [ ] Every path is triaged, and findings are grouped into root causes tied to requirements.

## If it doesn't work

- **A check finds nothing wrong.** Check the right system: segmentation lives on the router, not the server.
- **A fix doesn't remove a path.** The model may express the same access twice, as a credential and as a flow. Fix both.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
