# P6-V5 · Platform Protection

Stage 6 · Analytics Platforms · Lesson 68 of 98

*If attackers can reach your SIEM, they can erase their tracks. Test its access controls with real accounts.*

**Book and video:** chapter P6-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Verify access boundaries with test accounts, through every door.

## Before you start

A disposable lab VM with PostgreSQL 16. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `setup.sh`
- `make_keys.py`
- `test_access.py`
- `fix-view.sql`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Build the protected platform: `bash setup.sh`. It generates passwords, keys, and certificates; none are in the kit.
2. Create one test account per role and tenant, with API keys from `make_keys.py`.
3. Run the boundary tests: `python3 test_access.py`. For each account, test what it must be able to do, and what it must be refused.
4. Test every door: the database and the API, with and without TLS, and with expired and missing credentials.
5. Check that the audit log recorded the refusals.
6. Fix what fails (`fix-view.sql` is the video's fix for the leaking view), then run all the tests twice more.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every boundary passes, in two runs in a row.
- [ ] The audit log shows each refused request.

## If it doesn't work

- **A view shows another tenant's rows.** Views run with their owner's rights. Use `FORCE ROW LEVEL SECURITY`.
- **A test passes once, then fails.** The test changed the data it checks. Make tests clean up after themselves.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
