# Security plan 2027: decisions needed (for the Practice owner) · 6 November 2026 · FICTIONAL

**Where we are.** The plan meets every must-have requirement on paper, for $17,795 of the $18,000 budget<sup>1</sup>.
Running it costs more than the budget: about $12,426 a year in staff and supplier time<sup>2</sup>, before anyone answers a page at night.

**Decisions for you (DR-001 to DR-003, DR-006)**
1. **How night-time alerts are answered.** Our recommendation is a managed detection service: $23,696 a year from year 2<sup>3</sup>, if a real quote confirms it.
   Business hours only costs $16,566, but an alert reaches a person within 15 minutes only 31% of the week<sup>4</sup>.
2. **Approve the controls** ($17,795) **and $200 for printed emergency sheets**<sup>5</sup><sup>1</sup>.
3. **Add $340** so the server can be rebuilt without secrets stored on it<sup>6</sup><sup>7</sup>.
4. **The supplier's design** goes back for a new version. Only 2 of its 7 claims about today's systems held<sup>8</sup>.

**Decided by others:** client details to the AI provider (Privacy lead, DR-004); requirement wording (Practice manager, DR-005).

**Exceptions awaiting your signature:** 3 (exceptions.yaml). Each risk is High or Very high, so only you can grant them, and none is in force yet.
EX-002 (lab database) and EX-003 (unscheduled backup) have proposed expiry dates. EX-001 applies only if you choose business hours.

**What's still unproven:** 8 of the 14 controls haven't been tested<sup>9</sup>.
The nightly backup had never run until today<sup>10</sup>.

---
Sources (lab files; each was checked to contain the quoted text by decision_check.py):
1. p9v3/out/choose-v2-18000.txt — "cost $17,795"
2. p9v5/out/opmodel-run3.txt — "12,426"
3. p9v5/out/opmodel-run3.txt — "23,696"
4. p9v5/out/opmodel-run3.txt — "16,566"
5. p9v3/CONTROLS.md — "C06 (printed emergency sheet, $200)"
6. p9v2/out/review-run4-v3.txt — "rebuilding srv needs"
7. p9v3/CONTROLS.md — "fund C04 (+$340"
8. p9v2/out/verify-run2.txt — "2/7 claims"
9. p9v3/CONTROLS.md — "8 of the 14 chosen controls are untested"
10. p9v5/out/measure-backup-schedule.txt — "files-*.tgz produced: 0"
