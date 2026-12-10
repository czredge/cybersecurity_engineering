# ExampleVet 2027 security operating plan (FICTIONAL; for the Practice owner) · 2026-11-06

**In one line:** the $18,000 budget buys the controls (P9-V3) but not the people to run them.
Running costs **$12,400 a year in labour** before anyone answers a page at night. Choose how pages get answered, then fund it.

## The three options (`opmodel.py`, from `assumptions.yaml`)

| | Year 1 | Year 2+ | REQ-06 (a person paged within 15 min) | What happens at 3 am |
|---|---|---|---|---|
| A: business hours only | $29,081 | $16,566 | **31% of the week** | the page waits; mean 827 min, worst 62 h (Friday 18:00 → Monday 08:00) |
| B: supplier 24/7 on-call | $43,481 | $30,966 | 100% | supplier answers; ack SLA 30 min [assumed] |
| C: managed detection (MDR) | $38,111 | $23,696 | 100% | provider triages; ack 15 min [assumed] |

Budget $18,000/yr. Year 1 includes P9-V3's $17,795 (less the $1,425 of labour costed here instead).
Only A fits in year 2, and A meets REQ-06 for less than a third of the week.

**Recommendation:** C, if its real quote beats the break-even against the supplier's real quote (`out/breakeven.txt`). Ask for both quotes first.
At the assumed $1,200/month retainer, C wins below $16,870/yr. At $800/month, below $12,070/yr.
- C is cheaper than B in every one-at-a-time test (`out/sensitivity-run2.txt`).
- One pair flips it: a supplier retainer of $800/month with an MDR price of $14,400/year makes B cheaper ($26,166 vs $28,496).
- So the two quotes are the numbers that decide this. Everything else moves the total, not the choice.

If the owner chooses A, the plan has to say plainly: **REQ-06 is accepted as unmet for 69% of the week**. That's a High-rated risk (K3), so only the Practice owner can grant a time-limited exception (P9-V1 appetite).

## What the numbers rest on
23 numbers, each labelled:
- **measured:** P9-V3's cost, the budget, validate.py's 4.5 min, the 2.0 s lab restore;
- **estimated:** the supplier's restore time and quotes not yet received;
- **assumed:** most of them.

The largest swings (year 2, B), in order:
1. supplier on-call price;
2. pages per week (assumed 2; real traffic has never been measured);
3. incidents per year;
4. MDR price;
5. hours per incident.

**Measure these first:** pages per week after 30 days of the live pipeline, and two written quotes.
MDR is priced flat in this model, so it doesn't vary with page volume. Real contracts often price by volume or by device: ask.

## Things measured today that change the plan
- **The nightly backup has never run.** `/etc/cron.d/vet-backup` has been in place since Stage 2, but no cron daemon was running: 0 of 4 expected nights produced a file. The newest restic snapshot was 93 h old.
  - Nothing alerted. This is K2, which P9-V4 left unmapped.
  - Fixed: CHG-0114 starts cron with the lab, and a new DET-018 (`backup_fresh.py`) fails if a backup is over 26 h old.
  - Still open: the restic repository has no schedule at all. DET-018 will page about it tomorrow, as it should.
- **The detection pipeline stopped when the session ended** (P9-V4 run 1). In production, it needs its own supervision, plus an external dead-man's switch that pages if the pipeline itself goes quiet. DET-000 can't watch itself.
- A full end-to-end validation takes 4.5 min of machine time. Re-running it after every change is cheap. Reading the result is the cost.

## Calendar and owners
`calendar.yaml`: 12 recurring tasks, each with an owner role and the evidence that proves it was done.
Most fall to the IT supplier, so the supplier contract has to name them, or they won't happen. The backup proves it.

## Not in this plan
- Hardware refresh, licences outside security, and the Eastgate fit-out.
- Staff training time, apart from drills.
- Privacy review of an MDR provider seeing logs that contain client data (needed if C is chosen).
