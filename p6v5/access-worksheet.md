# P6-V5 worksheet: verify access boundaries with test accounts

## 1. Boundary matrix
One row per (account, door, action): must allow or must refuse. Doors: database, API, any UI; with and without TLS; valid, wrong, expired, missing credentials.

## 2. Protect
- Transport: TLS on every network connection; clients verify the server name (`verify-full`), never `verify=False`.
- Identity: one account per person or service; SCRAM passwords or certificates; no trust auth; secrets outside scripts and kits.
- Least privilege: per role, what it can and can't do. Evidence is write-once.
- Tenants: enforce in the store (row-level security), including for owners and views (`FORCE ROW LEVEL SECURITY`, or `security_invoker` views).
- API keys: hashed, scoped to a role, expiring, revocable.
- Audit: every request, allowed or denied; nobody who's audited can delete it.

## 3. Test (`test_access.py`)
Expected values from an independent source; tests remove what they create; run twice. Keep every run.

## 4. Record
For each failure: cause, fix, and the run that proved it.
