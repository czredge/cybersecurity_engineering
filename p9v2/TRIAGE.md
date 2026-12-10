# Triage of review.py --as-built findings (out/review-run3-as-built.txt): 20 findings

The reviewer finds candidates; people decide which are real. Each attack path was read hop by hop.

| Path (shortest form) | Verdict | Why |
|---|---|---|
| client → web (F2 none) → assistant (S6 all rows) → db | **real** | the assistant can read every client's rows; a prompt that talks it into another client's data needs no other weakness (REQ-10) |
| client → web → db (F7) | existing residual | needs code execution on web first; Stage 4 C6 covers it. Not new in this design |
| client → pay (F5) → … (2 paths) | **model artefact** | entering a card on the provider's page doesn't give the client control of the provider. F5 "auth none" means the client needs no login, not that the hop is open |
| pay → web (F6) → … (2 paths) | **model artefact as a path** | a forged webhook can mark a deposit as paid. It can't run code on web. The F6 finding itself is real (integrity) |
| supplier → bastion → srv / → bucket / → db (3 paths) | **real, one root cause** | as built, no second factor anywhere on the route (V1 FALSE) and the supplier key has no source restriction (V3 FALSE) |

9 paths → 4 real (2 root causes), 1 existing residual, 4 model artefacts.
The other 11 findings (boundary 1, third-party 1, dependency 4, common-mode 1, recovery 1, detection 3) were read and are all real.
They collapse into the 7 root causes in REVIEW.md.

What fixing the model would take: give each hop a "what does reaching this give you" value (a call, a login, code execution) instead of treating any reach as control.
That's a better model, and still a model.
