# ExampleVet security: capstone summary for the Practice owner · 6 November 2026 · FICTIONAL

**What we built.** A lab copy of the practice's systems, with controls, a live detection pipeline and tested recovery.
In a controlled attack today, all 12 attacker steps ran and 9 paged the on-call person [src: demo/report-run2.txt "12 of 12 steps happened · 9 paged"], the fastest 1 s after the step [src: demo/report-run2.txt "paged 1 s"].

**What it still misses.** Three steps went unseen: a password file read, a scheduled task added, and 6 clinical files read [src: demo/report-run2.txt "3 not paged"].
Two weren't prevented, because the protections exist only as tested prototypes: a supplier login without a second factor, and a backup deleted [src: demo/report-run2.txt "NOT prevented"].
Only 2/7 claims about today's systems held when checked [src: d03/verify-run2.txt "2/7 claims"].

**What it costs.** The controls fit the $18,000 budget [src: d09/OPERATING-PLAN.md "$18,000"]. Running them is about $12,400 a year more [src: d09/OPERATING-PLAN.md "$12,400 a year in labour"], before night cover.

**What we found by testing, not by reading.** The detection pipeline lost every event during a restart, until it was fixed today. The nightly backup had never run [src: d08/measure-backup-schedule.txt "files-*.tgz produced: 0"]; it runs now [src: d08/backup-fresh-run2.txt "PASS"].

Night cover from the supplier would cost $30,966 a year.

**Decisions needed:** night cover (two quotes), deploying the second factor and backup lock for real, and the three detection gaps in demo/CANNOT.md.
