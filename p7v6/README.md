# P7-V6 · Tuning and Maintenance

Stage 7 · Detection Engineering · Lesson 77 of 98

*A noisy alert gets ignored, and then it misses the real attack. Tune it without going blind.*

**Book and video:** chapter P7-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Tune a noisy rule and explain the tradeoff.

## Before you start

Your Stage 5 store and your P7-V4 rules. Time: about 75 minutes, including the video.

## Files

In this folder:

- `cases.py`
- `DET-004-login-after-failures.yaml`
- `drift.py`
- `out/` (5 files)
- `p7v4-alerts.json`
- `tune.py`
- `tuning-worksheet.md`

## Steps

The options below are the ones used in the video.

1. Freeze the tests first: the real incident plus labeled fixtures.
2. Measure version 1's noise on the baseline: `python3 tune.py`.
3. Find what makes the noise before choosing a fix.
4. Change one thing per version, and record its numbers and what it gave up in the changelog of `DET-004-login-after-failures.yaml`.
5. Prefer narrow conditions to blanket exclusions, and write any blind spot into the specification.
6. Simulate a data change (`python3 tune.py --proxy`), and check the data a rule depends on with `python3 drift.py --proxy`.
7. Group alerts across rules into cases: `python3 cases.py`.

## About this kit

Tune a noisy rule, DET-004 "successful login after failed logins", and keep it working when the data changes. Data: the P5-V7 Postgres store (127.0.0.1:5544). It holds 120 days of **generated** background (4 users, 20 clinic workstations), the real INC-0042 replay, and three labelled synthetic test fixtures that `tune.py` adds in memory. Nothing is written to the store. Everything is fictional (ExampleVet, documentation IPs).

```bash
python3 tune.py            # every version: noise on the background + the 4 labelled tests → out/tune-original.txt
python3 tune.py --proxy    # data change: from 2026-10-20 logins arrive via proxy 10.40.10.5 → out/tune-proxy.txt
python3 drift.py [--proxy] # data-change check: distinct client addresses per day
python3 cases.py           # duplicates across rules: 6 alerts → 2 cases (uses p7v4-alerts.json from P7-V4)
```

Results (2026-11-04):

| Version | Noise/day | Tests | Gave up |
|---|---|---|---|
| v1 | 4.21 | 4/4 | |
| v2 (dedupe per user-hour) | 3.95 | 4/4 | |
| v3 (same source) | 0.23 | 3/4 | T4 |
| v4 (≥3 failures) | 0 | 2/4 | T3, T4 |
| v4x (exclude clinic subnet) | 0 | 3/4 | T2 |
| v5 (≥3, or ≥1 from outside) | 0 | 3/4 | T4 (accepted blind spot) |

On the proxy data, v5 lost T3 and "caught" T4 only because every address became the proxy; v3's noise rose from 27 to 93. v6 uses `client.ip` and restores the original behaviour.

Caveats: the background is generated and very regular (uniform failures, no home logins). "0 noise" here doesn't predict production noise, so measure again after deployment. The proxy rollout is simulated in memory. `DET-004-login-after-failures.yaml` records every version, its numbers and the tradeoff.

## You're done when

- [ ] Tests are frozen before tuning.
- [ ] Every version has its noise, its test results, and what it gave up.
- [ ] Blind spots are written down, with where else they're covered.
- [ ] There's a check for each data change that would break the rule.

## If it doesn't work

- **Deduplication barely helps.** The noise isn't duplicates. Look at what each alert contains.
- **A test passes after a data change.** Check why. It may pass for the wrong reason.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
