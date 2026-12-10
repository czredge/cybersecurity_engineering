# Validation worksheet: when should the rule alert?

## 1. Authorisation (before anything runs)
Plan ID ____ · approved by (system owner, not the tester) ____ · hosts ____ · window ____ · payload ____ · stop conditions ____ · cleanup + leftover check ____ · who is notified ____

## 2. Case matrix (label before the run)

| ID | Group | Action | Expected | Why |
|---|---|---|---|---|
| | regression (procedures the rule came from) | | alert | |
| | new variant (other tools/syscalls, other paths) | | alert | |
| | look-alike negative (normal work on the same objects) | | no alert | |
| | edge (just above / just below a threshold or window) | | | |
| | missing telemetry (source off, rules removed, field dropped) | | unknown + health alert | |

## 3. Results — four outcomes, not two
- **PASS**: alert as expected, with healthy telemetry
- **FAIL**: fix the logic (or the label, with a written reason) and re-run the whole set
- **UNKNOWN**: telemetry unhealthy → no conclusion; does a health rule catch the gap?
- **BLIND SPOT**: "no alert" is correct per the spec, but the case is an attack → record it in the spec

## 4. Decisions to write into the spec
Accepted false positives (and why an exclusion would be worse) · blind spots · telemetry health dependency · evidence files · next review trigger

## 5. Check the checker
Run the health check / evaluator once against a known-good and a known-bad state before trusting its output.
