# Control selection for ExampleVet 2027 (FICTIONAL), for the Practice owner's decision · 2026-11-06

**Ask:** approve 14 controls for **$17,795** in 2027 (budget $18,000). Then decide two residual risks, items R1 and R2 below. Funding both costs $1,840 more.
Inputs: P9-V1 requirements and risks, P9-V2 root causes RC1–RC7, `controls.yaml` (20 candidates, costs [estimated], effects [assumed: reviewer judgement]).
Selection by `choose.py` (exhaustive search). v2 requires every MUST requirement to be met. v1 optimised the risk numbers alone and dropped the tested second factor (C01) and the assistant fix (C07).

## What we chose, and why

| Root cause | Chosen | Type | Why this and not the alternative | Evidence |
|---|---|---|---|---|
| RC3 single-factor admin | C01 second factor on every admin login | preventive | REQ-08 asks for exactly this; $570 | **tested** 5/5. Run 1 found vetadmin outside role-admins (fixed, CHG-0111) |
| | C15 router policy loaded at start | preventive | $190; same pattern as CHG-0109, which survived a real restart | untested |
| | C11 logs in a minute, detection every 30 s, on-call alert | detective | REQ-06. C12 (managed 24/7, $9,600) does more but costs 2.1× and would push C05 out | **tested** detection 27 s and 10 s; paging untested |
| | C16 runbook + supplier response time | response | REQ-07; $600 | untested |
| RC2 backups killable | C03 object-locked copy, separate pruning account | recovery | REQ-05; $1,000 | **tested** (emulator): original survives 3 of 3 |
| | C13 monthly restore test | recovery | REQ-04 | untested |
| RC1 one server for all clinics | C05 read-only copy at each clinic, 15-min sync, quarterly drill | recovery | REQ-01, REQ-02; the biggest single cost ($4,520), and the only candidate that meets both | untested |
| RC4 assistant | C07 token-scoped function, no table grant | preventive | REQ-10. Row-level security on a session setting (v1) failed: the assistant could change the setting | **tested** 4/4 SQL checks |
| | C08 injection and medical test sets per release | detective | REQ-11; tests the model, which C07 can't | untested |
| RC5 webhooks | C10 signed, fresh, unique webhooks | preventive | $570 | **tested** 6/6 |
| RC7 untrue claims | C14 design claims as code, daily verify | detective | REQ-13 (Eastgate gate) | P9-V2 verify.py (2/7 today) |
| other | C18 drug register report, C19 card scan, C20 booking drill | det, det, rec | REQ-12, REQ-09, REQ-03 | untested |

Left out: C12 (cost), C02 (adds nothing once C01 is in, by the model), C04, C09 and C17 (see residuals), and C06 ($200, see below).
At $15,000 no set meets every MUST requirement: the minimum is **$16,750**. At $20,000 the search adds C04 and C09 ($19,635).

## Residual risk: what's left, in plain terms

| # | Residual | Rating after controls | Who must decide |
|---|---|---|---|
| R1 | **Rebuilding the server still needs secrets stored on it** (C04, $340, not funded). Clinics can read records from their local copies (C05), but a full rebuild could stall | inside K1 (Low by the model); the model doesn't see this | Practice owner: fund C04 (+$340, $135 over budget) or accept |
| R2 | **Client names and phone numbers would go to the model provider with no agreement** (C09, $1,500, not funded). No P9-V1 requirement covers this: that's a requirements gap | not in the risk register | Privacy lead, before launch: fund C09 or send no identifiers |
| R3 | The lab database accepts TCP logins without a password (C17) | tested FAIL today; kept for lab compatibility | production must not: IT supplier |
| R4 | **8 of the 14 chosen controls are untested.** Every residual rating assumes they work | all | each owner: the acceptance tests in REQ-01 to REQ-13 |
| R5 | K1 and K2 rely on recovery controls only, and K5 on detection only (`layers.py`: 3 FAIL) | K1 3, K2 4, K5 5 | see below |
| R6 | Object lock keeps the original, but an attacker can still add junk versions. A restore must pick by date. REQ-05's wording ("overwrite attempts fail") doesn't match how the control works | K11 Low | P9-V1 wording fix: "the original stays readable" |
| R7 | The webhook replay list is in memory, so it's lost on restart; the 5-minute window still limits replays | K12 Low | build: keep it in the database |

**Layers (R5), explained, not tuned away:**
- K1 (server loss): the catalogue doesn't credit C01 or C11 against ransomware, though most ransomware arrives through admin access. I've kept the numbers and stated the judgement here.
- K2 (lost notes) is a recovery risk by nature.
- K5's preventive control is the design itself: cards are entered only on the provider's page (P9-V2).

**Use the last $205:** add C06 (printed emergency sheet, $200). The model gives it no credit because K1 is already at its floor. But it adds a response layer that works when everything electronic fails.

## Limits of this method
Costs are estimates, effects are judgements, and a score can't go below 1, so the search stops valuing extra controls once a risk hits the floor.
The search is only as good as those numbers, and it found that out twice (v1 dropped C01; v2 still won't value C17). Read the residuals. Don't just read the score.
