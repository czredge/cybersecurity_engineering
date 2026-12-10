# Threat model: ExampleVet booking app (lab version)

Fictional system. Method: the four threat-modeling questions, STRIDE per element, misuse cases turned into tests.

## 1. What are we working on?

Clients log in to book, view and cancel their own pet appointments. Lab app: `bookingapp.py` (Flask) on 127.0.0.1:5001; in production it sits behind nginx on `vetapp01` with PostgreSQL (see P3-V2 `dataflow.mmd`, flows 1, 4 and 5).

| Element | Type | Trust zone |
|---|---|---|
| Client (browser) | external entity | internet |
| `/login` | process | vetapp01 |
| `/api/appointments/<id>` (GET, DELETE) | process | vetapp01 |
| `/admin/audit` | process | vetapp01 (**missing from the first diagram**) |
| Appointments store | data store | vetapp01 |
| Session cookie | data flow | crosses internet → vetapp01 |

**Trust boundary:** internet → app. Everything the client sends (email, password, appointment ID, cookie) is untrusted.

## 2. What can go wrong? (STRIDE per element)

| ID | STRIDE | Element | Threat | Misuse case (testable) |
|---|---|---|---|---|
| T1 | **S**poofing | `/login` | guessing or stuffing passwords | M3: 8 wrong guesses aren't slowed or blocked |
| T2 | **T**ampering | DELETE appointment | cancelling someone else's booking | (extend M1 to DELETE) |
| T3 | **R**epudiation | DELETE appointment | client denies cancelling; no record | M4: cancellation leaves no record of who |
| T4 | **I**nformation disclosure | GET appointment | reading another client's appointment by changing the ID (IDOR) | M1: Alex reads Sam's A502 |
| T5 | **I**nformation disclosure | `/login` | error messages reveal which emails have accounts | M2: different errors for unknown/known emails |
| T6 | **D**enial of service | `/login` lockout | attacker locks real clients out with wrong guesses | (trade-off of the T1 fix) |
| T7 | **E**levation of privilege | `/admin/audit` | client or anonymous user reaches an admin endpoint | found **after** the fix: no authentication at all |
| T8 | **I**nformation disclosure | session cookie | cookie sent without TLS or readable by scripts | check `Secure`, `HttpOnly`, `SameSite` |

## 3. What are we going to do about it?

| ID | Decision | Mitigation | Status | Evidence |
|---|---|---|---|---|
| T4, T2 | mitigate | check the appointment belongs to the session's client; return 404 otherwise | fixed in `--fixed` | M1 PASS |
| T5 | mitigate | one error message for both cases | fixed | M2 PASS |
| T1 | mitigate | limit attempts (5) per account | fixed | M3 PASS (HTTP 429) |
| T6 | accept for now / revisit | lockout can be abused; prefer backoff + MFA + monitoring | open | — |
| T3 | mitigate | audit record with client, appointment, time, IP | fixed | M4 PASS |
| T7 | mitigate | require staff authentication; better, remove from the public app | **open** | `curl /admin/audit` with no login returned the audit log |
| T8 | verify | cookie flags + HTTPS only | open | — |

Known residual issues in the lab app (deliberately left for learners): a login timing difference between unknown and known emails (password hashing only runs for known accounts), the hard-coded `secret_key`, and no CSRF protection.

## 4. Did we do a good job?

- All four misuse tests failed against the flawed app and passed against the fixed one (`misuse_tests.sh`).
- The model missed `/admin/audit` because it wasn't on the diagram. Model what exists (discovery, P3-V2), not what the documentation says, and revisit the model when the system changes.
- Next review: when the booking app adds online payments.
Contact: frontdesk@examplevet.com; DNS server 8.8.8.8
