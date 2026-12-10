# Indicator-based vs behaviour-based detection

Experiment: `tests/compare.py`, the same four cases against three behaviour detections (DET-002, DET-003, DET-004 v5) and one indicator detection (DET-006). Real output: `tests/compare-2026-11-04.txt`, and the same run dated 2026-12-05 in `tests/compare-2026-12-05.txt`.

| Case | Expected | Behaviour (any of DET-002/003/004) | Indicator (DET-006) |
|---|---|---|---|
| C1 INC-0042, real | alert | ALERT (all three) | ALERT |
| C2 same attack, new address | alert | ALERT (all three) | **missed** |
| C3 feed address, correct password first try, 5 reads | alert | **missed** (all three) | ALERT |
| C4 staff typo from a clinic PC | none | none | none |
| C1 again, dated 2026-12-05 | alert | ALERT | **missed**: every indicator older than 30 days |

## Indicator-based (DET-006)
**Strengths**
- Precise and cheap: an exact match, easy to explain ("three feeds reported this address, confidence 90").
- Catches an attacker who does nothing unusual (C3: right password, first try).
- Adds context to a behaviour alert (P7-V4 R5 raised INC-0042 to critical).

**Limitations**
- Blind to anything not in the feeds (C2: same attack, new address).
- Short-lived: all four alert-grade addresses fall out of force by 2026-12-05.
- Only as good as the assessment and our own hygiene: 1 of its 2 real matches was our own lab test using a feed domain (HUNT-001).
- DNS matches can't be tied to a workstation here.

## Behaviour-based (DET-001…004)
**Strengths**
- Survives new infrastructure (C2) and doesn't expire (C1 on 12-05).
- Can find attacks no one has reported.
- Encodes how the attack works (the order of failures, success and reads), so it ages slowly.

**Limitations**
- Needs complete telemetry: DET-003 goes silent without data_access, and DET-001 is blind without auditd.
- Needs tuning: DET-004 v1 cost 10–42 analyst h/month.
- Blind to an attacker who behaves normally (C3), and to the variants it was tuned away from (T4, S4, B3/B4).

## Conclusion
Use both, and correlate. Behaviour finds the attack; indicators confirm it and say who else saw it. Only their combination caught all of C1–C3. No single detection here caught every case.
