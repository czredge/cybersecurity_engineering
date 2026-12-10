# P6-V5 · Platform Protection

Stage 6 · Analytics Platforms · Lesson 68 of 98

*If attackers can reach your SIEM, they can erase their tracks. Test its access controls with real accounts.*

**Book and video:** chapter P6-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Verify access boundaries with test accounts, through every door.

## Before you start

A disposable lab VM with PostgreSQL 16. Time: about 75 minutes, including the video.

## Files

In this folder:

- `access-worksheet.md`
- `api.py`
- `fix-view.sql`
- `make_keys.py`
- `out/` (9 files)
- `setup-data.sql`
- `setup.sh`
- `setup.sql`
- `test_access.py`
- `tls/` (3 files)

## Steps

The options below are the ones used in the video.

1. Build the protected platform: `bash setup.sh`. It generates passwords, keys, and certificates; none are in the kit.
2. Create one test account per role and tenant, with API keys from `make_keys.py`.
3. Run the boundary tests: `python3 test_access.py`. For each account, test what it must be able to do, and what it must be refused.
4. Test every door: the database and the API, with and without TLS, and with expired and missing credentials.
5. Check that the audit log recorded the refusals.
6. Fix what fails (`fix-view.sql` is the video's fix for the leaking view), then run all the tests twice more.

## About this kit

A protected copy of the platform's store: PostgreSQL 16 with TLS required (lab CA), SCRAM passwords, least-privilege roles, two tenants with row-level security, an HTTPS search API with hashed expiring API keys, and an audit log. Fictional ExampleVet data: North = real lab events from P5 (copied from the P5-V7 store), South = generated, labelled.

| Step | Command |
|---|---|
| build (CA, certs, cluster, roles, policies) | `bash setup.sh` |
| load events | north: copy from the P5-V7 store (`out/north-events.tsv`); south: `out/south-events.tsv` (generated); cases: see `setup-data.sql` |
| issue API keys | `python3 make_keys.py` |
| start the API | `python3 api.py` (HTTPS :8443) |
| test every boundary | `python3 test_access.py` |

Real runs (2026-11-03): `out/access-run1.txt` 15/24 (summary view leaked South to the North manager: views run with the owner's rights and owners bypass RLS; every API test failed certificate verification: lab CA lacked key usage), `access-run2.txt` 21/24 (certificates reissued), `access-run3.txt` 23/24 (FORCE RLS; D1 failed because the test's own inserts accumulated), `access-run4/5.txt` 24/24. `out/audit-sample.txt`, `out/server-log-sample.txt`.
Not in the kit: private keys, passwords, API keys (`setup.sh` and `make_keys.py` generate them). `tls/v1/` holds the first, rejected certificates (public parts only).

## You're done when

- [ ] Every boundary passes, in two runs in a row.
- [ ] The audit log shows each refused request.

## If it doesn't work

- **A view shows another tenant's rows.** Views run with their owner's rights. Use `FORCE ROW LEVEL SECURITY`.
- **A test passes once, then fails.** The test changed the data it checks. Make tests clean up after themselves.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
