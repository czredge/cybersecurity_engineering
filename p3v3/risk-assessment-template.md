# Risk assessment: <system or organization>

Author: · Date: · Reviewed by: · Next review:

Fictional or lab data only.

## 1. Scope

What's in scope (assets from your inventory), what's out, and the period the assessment covers.

## 2. Scales (write them for this organization)

| Score | Likelihood (with today's controls) | Impact |
|---|---|---|
| 1 | Rare: not expected in years | Minor inconvenience |
| 2 | Unlikely | Some lost time or money, no lasting effect |
| 3 | Possible: could happen this year | A day without a key service; a few clients affected |
| 4 | Likely | Several days' disruption; many clients affected; legal advice needed |
| 5 | Almost certain: expected this year | Closed for days; harm to people or animals; every client notified |

Score bands used by `risk_register.py`: 15–25 HIGH, 8–14 MEDIUM, 1–7 LOW. Scores are ordinal judgments; use them to sort and discuss, not as measurements.

## 3. Risk register

One sentence per risk: **this threat** could use **this weakness** to cause **this harm** to **these assets**.

| ID | Risk statement | Existing controls (verified?) | L | I | Score | Rationale |
|---|---|---|---|---|---|---|
| R1 | | | | | | |
| R2 | | | | | | |
| R3 | | | | | | |
| R4 | | | | | | |
| R5 | | | | | | |

Keep the full register in `risks.csv` so `risk_register.py` can sort it and draw the heat map.

## 4. Treatment (top three)

| ID | Option (mitigate / transfer / avoid / accept) | Actions | Owner | Due | Residual L | Residual I | Residual score |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## 5. Assumptions to test

| Assumption | Affects | How to test | By |
|---|---|---|---|
| | | | |

## 6. For the manager (one page)

- **Top risks, in plain words:**
- **What I recommend, and what it costs (time, money, inconvenience):**
- **What remains after treatment, and what you're being asked to accept:**
- **Accepted by:** (name, role, date)

---

## ExampleVet example (from the video)

Current risk, from `python3 risk_register.py risks.csv` (real output):

```text
id   L  I  score  band    risk
R1   4  5     20  HIGH    Ransomware stops the clinic and destroys backups
R2   3  5     15  HIGH    Contractor laptop compromised gives admin to everything
R3   3  4     12  MEDIUM  Client records leak from exported spreadsheets
R5   3  3      9  MEDIUM  Booking site down after a bad change or full disk
R4   2  4      8  MEDIUM  Session tokens stolen from the session cache
R6   2  3      6  LOW     Guest Wi-Fi user reaches staff devices
```

Residual risk after the planned treatments (`--residual`): R1 9, R2 8, R5 6, R4 4, R3 4, R6 3.
