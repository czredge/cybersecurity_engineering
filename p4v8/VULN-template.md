# VULN-YYYY-NNN — <one line: what can happen, to what>

| Field | Value |
|---|---|
| Status | Open · In progress · Fixed (unverified) · **Closed — remediation verified** · Risk accepted (until …) |
| Asset | service / host · where it runs · owner (a role, not "IT") |
| Data at risk | what an attacker gets |
| Found by | tool + version, date, raw count and unique count |
| Related advisories | CVE / GHSA IDs; link to the triage table for the rest |
| Weakness | CWE |
| CVSS (as published) | score · vector · source · date read |
| Exploitation signals | EPSS (value, date) · public exploit? · CISA KEV (yes/no, date checked) — write "not checked" rather than guessing |
| Priority | P1 / P2 / P3 / P4 · due date from your policy |

## What's wrong
Two or three sentences a manager can follow.

## Validation (is it real here?)
How you tested it, and the real output. If you couldn't validate, say so and why.

## Why this priority
Severity, exploitability, exposure, impact *here*. Why not one level higher or lower?

## Remediation tried
| # | Change | Result |
|---|---|---|
| 1 | | PASS / FAIL + evidence file |

## Verification evidence
1. Re-scan:
2. The validation test, re-run:
3. The service still works:
4. What's deployed:

## Follow-up actions
- [ ] Credentials or data that may already be exposed (rotate / notify / check logs)
- [ ] Regression test in the pipeline
- [ ] Anything unchecked above

## Timeline
| Date | Event |
|---|---|
