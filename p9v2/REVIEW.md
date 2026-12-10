# Design review: ExampleVet 2027 target design v0.9 (IT supplier) · FICTIONAL · 2026-11-06

**Reviewer's summary:** don't build v0.9 as drawn. It meets 0 of the 5 P9-V1 requirements it touches.
It also says 5 things about today's systems that aren't true in the lab.

Method:
1. Model the design (`design.yaml`).
2. Check its claims about existing systems against the lab (`verify.py`: 2/7 true).
3. Find failure paths (`review.py`), as drawn and then as built (17 → 20 findings).
4. Triage by hand (`TRIAGE.md`).
5. Group the findings into root causes.

## Root causes (each: what fails, what it breaks, what the design must show instead)

| # | Root cause | Evidence | Breaks | The next version must show |
|---|---|---|---|---|
| RC1 | All three clinics depend on one Northside server, its DNS and the VPN hub | 4 dependency findings | REQ-01, REQ-13 | how a vet at each clinic reads today's clinical history within 1 h with Northside gone |
| RC2 | Every backup copy can be destroyed from the server, and the server's rebuild needs secrets stored on it | common-mode + recovery cycle; V4, V5 FALSE | REQ-05, REQ-01, REQ-04 | a copy no server credential can delete; recovery secrets held off the server |
| RC3 | Supplier admin is single-factor end to end, as built | 3 paths; V1, V3 FALSE | REQ-08 | a second factor on every admin hop, tested (not "Stage 4 C1") |
| RC4 | The assistant can read every client's data and sends it to a model provider with no agreement | path + third-party finding | REQ-10, N1 | access limited to the signed-in client's rows; what leaves for the provider, and the Privacy lead's approval |
| RC5 | Payment webhooks aren't authenticated | boundary finding F6 | deposit integrity (REQ-09 scope) | signature or other verification of every webhook |
| RC6 | Logs reach the collector once a night | 3 detection findings | REQ-06 | delivery within minutes for server, bastion and web |
| RC7 | Today's controls aren't what the design says, and some don't survive a restart | V4, V5, V7 FALSE (router policy gone after the 2026-11-05 restart) | trust in every "existing" box | each existing claim with a check that runs (like `verify.py`) |

## What's good in v0.9
- Card data stays on the provider's page (F5): ExampleVet never handles the card number (REQ-09).
- The SMS partner has an agreement on file.
- C1 (P8 CHG-0109) really did survive a restart: the container restarted overnight, and the block was back (`out/c1-after-real-restart.txt`).

## Not decided here
How to fix each root cause, and at what cost within the $18,000 budget, is P9-V3 (control architecture) and P9-V5 (operating model).
This review only says what each fix has to show.
