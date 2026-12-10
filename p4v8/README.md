# P4-V8 · Vulnerability Management

Stage 4 · Infrastructure Security · Lesson 53 of 98

*Finding a vulnerability is the easy part. Document it, fix it, and prove the fix worked.*

**Book and video:** chapter P4-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Document a finding, and verify its remediation.

## Before you start

Your lab VM with Python and `pip-audit`. Time: about 75 minutes, including the video.

## Files

In this folder:

- `functional_check.py`
- `outputs/` (6 files)
- `redirect_lab.py`
- `reminders.bundle`
- `triage.csv`
- `VULN-2026-014.md`
- `VULN-template.md`
- `vuln-worksheet.md`

## Steps

The options below are the ones used in the video.

1. Clone the reminders service, and scan it:

```
git clone reminders.bundle reminders && cd reminders
pip-audit -r requirements.txt
```

2. Count the unique advisories (rows repeat), and triage each one in `triage.csv`.
3. Validate the one that matters: `python3 redirect_lab.py`. Does the key really leak?
4. Set a priority using CVSS, EPSS, and the KEV catalog, and write down why. If you can't reach a source, say so.
5. Fix it, then verify three ways: `pip-audit` is clean, `redirect_lab.py` shows no leak, and `python3 functional_check.py` passes.
6. Fill in the finding record from `VULN-template.md`, including what didn't work.

## You're done when

- [ ] Every unique advisory is triaged.
- [ ] The fix passes the scan, the leak test, and the functional check.
- [ ] The finding record includes the failed attempts.

## If it doesn't work

- **The leak continues after upgrading.** That's the lesson: check the code, not just the version.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
