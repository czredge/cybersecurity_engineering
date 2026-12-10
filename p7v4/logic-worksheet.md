# Logic worksheet: implement appropriate logic for a scenario

## 1. Pick the kind

| Kind | Use when | Weakness |
|---|---|---|
| Single event | The event itself is rare and meaningful | Needs good exclusions; noisy if the event is common |
| Threshold | One is normal, many in a window isn't | Slow attacks stay under it; the number needs a baseline |
| Sequence | The order of steps is the evidence | Needs a shared key (user, source, host) and complete telemetry for every step |
| Indicator match | Intelligence names a specific value | Short-lived; only as good as the assessment (P7-V2) |
| Correlation | Two weak or medium signals together are strong | Depends on both inputs; harder to test and explain |

Scenario: ______________________  Kind: __________  Why this kind (not the others): ______________________

## 2. Label cases before running

| ID | Positive / negative | What you do | Expected alerts |
|---|---|---|---|
| | | | |

Include at least one negative that **looks like** the attack (e.g. a package installing a cron file, an approved change).

## 3. Implement, run, evaluate

- Unit of detection: what is one alert? (one process's change, one source per window, one user session...) ______
- Results: __/__ cases as expected. For each miss: cause → fix → re-run.

## 4. Record it in the spec

Update the logic outline, assumptions and version in your detection specification, then re-run `spec_lint.py`.

## Query-language equivalents (sketches, NOT run; field names follow ECS)

ES|QL threshold (R2):
```
FROM logs-auth-*
| WHERE event.action == "login_failure"
| STATS failures = COUNT(*) BY source.ip, bucket = BUCKET(@timestamp, 1 minute)
| WHERE failures >= 10
```
Note: fixed 1-minute buckets can split a burst across two buckets. `rules.py` uses a sliding 60 s window.

EQL sequence (R3):
```
sequence by user.name, source.ip with maxspan=3m
  [authentication where event.outcome == "failure"] with runs=5
  [authentication where event.outcome == "success"]
  [file where event.action == "access"]
```
