# Rules of engagement: EX-2026-11 (ExampleVet lab exercise)

Fictional example. Copy it for your own lab exercise and replace every field. No testing starts until this is signed.

## 1. Authorization

| | |
|---|---|
| System owner (authorizes) | Practice manager, ExampleVet (fictional) |
| Exercise lead | (your name) |
| Testers | (names) |
| Signed | owner: ____________ date: ______   lead: ____________ date: ______ |

Authorization must come from someone with authority over the systems. Laws such as the US Computer Fraud and Abuse Act and the UK Computer Misuse Act make unauthorized access a crime; good intentions are not a defense.

## 2. Scope

| In scope | Out of scope |
|---|---|
| `bookingapp.py` on 127.0.0.1:5001 (lab VM) | the lab router 10.20.0.1 |
| lab VMs in 10.20.0.0/24 that you own | anything on the internet, including ExampleVet-looking names |
| | other people's machines, Wi-Fi, accounts |

Machine-readable copy: `scope.conf`. Use `scope_guard.py` for every command that touches a target.

## 3. When

2026-11-02 09:00 to 2026-11-06 17:00 local time. Outside this window, nothing runs.

## 4. Methods

- **Allowed:** reading, logging in with lab test accounts, misuse tests (P3-V6), port checks on in-scope hosts.
- **Not allowed:** denial-of-service or load testing; real personal data; phishing or social engineering of people; changing or deleting data you didn't create; persistence; anything not listed here (ask first).

## 5. Stop conditions

Stop, record what you did, and call the contacts if:

- you find real personal data or credentials;
- a service slows down or fails;
- you touch, or might have touched, anything out of scope;
- you're unsure whether something is allowed.

## 6. Contacts

| Role | Name | How to reach |
|---|---|---|
| System owner | | |
| Exercise lead | | |
| Emergency (service down) | | |

## 7. Evidence

- Collect with `evidence.py collect CASE FILE "note"`: copied read-only, SHA-256 hashed, logged with UTC time and operator in `custody.csv`.
- Verify with `evidence.py verify CASE` before writing the report and before handing evidence over.
- Keep a copy of `custody.csv` (or its hash) where testers can't write.
- Work on copies; never edit collected evidence.

## 8. Privacy

- Collect only what proves a finding.
- Evidence containing personal or clinical data stays sealed in `evidence/`; reports quote it redacted, with the evidence ID and hash.
- Access: exercise lead and system owner only.
- Delete evidence (and VM snapshots containing it) by: ______ unless the owner asks to keep it.

## 9. Reporting

- Findings go to the system owner first, through the agreed channel, not chat or social media.
- Each finding: what, where, evidence ID and hash, impact, how sure you are, recommendation.
- Facts and assumptions are labeled separately. No blame.
- Flaws in third-party software: coordinated disclosure through the vendor's security contact (often listed in `/.well-known/security.txt`, RFC 9116), not public posts.

## Example finding (from P3-V6)

> **F1. Clients can read other clients' appointments (IDOR).** Logged in as test client C1001, a request for appointment A502 returned client C1002's appointment, including clinical notes (content redacted here; evidence EX-2026-11/m1-idor-response.txt, SHA-256 `a1a3291c58cb3647…`). **Impact:** any client could read any other client's pet health notes. **Confidence:** confirmed, reproduced. **Recommendation:** check appointment ownership on every request; return 404 otherwise (fix verified by misuse test M1).
