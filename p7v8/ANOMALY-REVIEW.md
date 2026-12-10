# Anomaly review: volume anomalies, P5-V7 store (2026-11-04)

**Method** (`anomaly.py`): daily and hourly event counts per stream, in local time (America/New_York). Missing days count as 0. Robust z = (x − median) / (1.4826 × MAD); flag if |z| ≥ 3.5. The detector knows nothing about retention, holds, time zones, tests or incidents.
**Rule for this review:** an anomaly is a question, not a verdict. Look inside before judging (`investigate.py`), and confirm each explanation against an independent fact.

| Flag | What | Inside it (real output) | Explanation | Confirmed by | Verdict |
|---|---|---|---|---|---|
| A1 | auth 07-06: 21 (z −21.8) | generated only; UTC 07-07 00:00–03:30 | first day of history: partitions are UTC days, so the first local day starts at 20:00 | setup_streams.py (FIRST = 2026-07-07 UTC) | data artifact |
| A14 | dns 08-04: 138 (z −42.6) | generated; UTC 08-05 00:00–03:57 | 90-day retention dropped everything before UTC 08-05 | lifecycle-apply.txt (29 DNS partitions deleted) | data artifact |
| A7, A8, A9 | web 09-14 low, 09-17→10-02 zero (16 days), 10-03 low | generated only | 30-day retention deleted UTC 07-07…10-03, **except** UTC 09-15/09-16 kept by legal hold INC-0031 → an island of 2 days | lifecycle.json holds + lifecycle-apply.txt (87 deleted, 2 on hold) | data artifact (policy) |
| A15 | dns 11-03: 662 (z −8.9) | data ends 18:59 local | lab history ends at UTC 11-03 23:59 | setup_streams.py (LAST = 2026-11-03) | data artifact |
| A12, A16 | web/dns 11-01 01:00: 123 / 69 | 2 distinct UTC hours inside one local hour | daylight saving time ended: 01:00 happened twice | calendar (first Sunday of November); UTC span 05:01–06:58 | benign (clock) |
| A2, A4, A10, A11 | z −3.5 … 4.2 | generated only, 11–20 sources, no real events | chance: ~2,900 hourly tests per stream; random data crosses 3.5 now and then | nothing unusual inside; z barely over threshold | no evidence of anything; no action |
| A6 | auth 11-03 10:00: 18 | 14 real: sshd start, 4 SSH logins | Stage 5 collection check (`p5v3/verify.py`) | HUNT-001 P4 (same second, same marker) | authorised test |
| A3, A5, A13 | auth day/hour, web hour 11-03 09:00 | real: 29 failures, 2 successes, 44 reads, 140 attacker web requests; also bob's normal session and 13 /metrics scrapes | INC-0042 (known) **plus** normal activity in the same hour | P7-V4 alerts R2–R5 | contains a known incident |

**Mistake kept:** `investigate_v1.py` selected the DST hour with `date_trunc('hour', ts) = '2026-11-01 01:00'`. That local time is ambiguous, PostgreSQL picked one of the two hours, and v1 saw only 63 of the 123 web events. `out/investigate-run-v1.txt` has the wrong numbers. v2 groups the same way the detector does.

## Evaluation
- 16 flags → 8 distinct explanations (rows in the table above), of which 1 is malicious (INC-0042, already alerted by rules).
- Even that flag isn't "malicious" as a whole: the 09:00 web hour holds 140 attacker requests, plus bob's 10 normal requests and 13 /metrics scrapes.
- 12 of 16 flags come from how the data is stored and timed (retention, hold, UTC partitions, DST, start/end) or from chance.

## Limitations (measured, `sensitivity.py`)
- A minimal takeover (5 failures + success + 3 reads = 9 events) gives day z 2.4 and hour z 3.0: **not flagged**. The hour needs +12 events, the day +20.
- Volume can't see *what* happened, only how much. The background is generated and evenly spread: no weekday/weekend or business-hours pattern. Real data needs seasonal baselines, or this detector would flag every Monday.
- Robust z across ~2,900 hours will always produce some chance flags. Raise the threshold or require persistence, and accept missing small changes.

## Follow-ups
1. Feed retention/hold events and DST dates to the detector as context (suppress known data-shape changes, but still report them). Owner Security, due 2026-11-20 [lab].
2. Volume anomalies = triage aid, not alerts; route to the hunting queue. Owner Security [lab].
3. Register tests (from HUNT-001), so A6-type flags explain themselves.
