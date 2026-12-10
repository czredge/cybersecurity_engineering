# Triage record: Q3 (R4 indicator match, exfil.example)

| | |
|---|---|
| Alert | R4 indicator match · raised 2026-11-03 10:31:03 −05:00 · rule severity medium |
| Entity | exfil.example (4 DNS queries, router01 resolver) |
| Analyst / time | Security (lab) · 2026-11-04 |
| **Disposition** | **Benign true positive**: the rule matched correctly, and the activity was an authorised test |

## 1. Validate: did it happen?
- `logs_dns`: 4 queries (m19863, m19965, m20041, m20084.exfil.example), 10:31–10:34. **Yes.**

## 2. Context
- **Intel:** vendorx only, confidence 70, last seen 2026-10-15 (`context/intel-assessment.csv`): alert-grade, single source.
- **Asset:** router01, criticality high. The DNS client is the resolver (127.0.0.1), so the workstation **can't be identified** (HUNT-001 gap).
- **Test register:** STAGE5-VERIFY, 10:30–10:36, `vetsrv01+router01`.
- **Markers:** all 4 names have a `/marker-N` web request with the same N, in the same second. That's the test's signature (`p5v3/verify.py`).

## 3. Why benign, and why not just "inside a test window"
A test window alone isn't proof: an attacker can act during a test. The markers tie each query to the test script. If even one query had no matching marker, the disposition would be **inconclusive → escalate**.

## 4. Severity and priority
Severity low (no data left; registered activity) · confidence 0.9 · priority 2.7 (P4). Not urgent, but it closes with references.

## 5. What would change this disposition
- A query to exfil.example without a marker, or outside the test register.
- A second feed reporting the domain with fresh activity.
- Any data volume in the query names (long encoded labels).

## 6. Actions
- Close. Link HUNT-001 and this record.
- Follow-up (owner Security): tests must use a domain that no feed lists. Add markers to the test register so triage can check them.

Evidence: `out/triage-run.txt` (Q3), `logs_dns`, `logs_web`, `context/`.
