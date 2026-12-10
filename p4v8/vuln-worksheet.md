# P4-V8 worksheet — Document a finding and verify remediation (LAB ONLY)

Everything runs on 127.0.0.1 with fictional data (ExampleVet, the partner gateway, the keys). Needs Python 3.10+ and `pip install pip-audit` (2.10.1 used in the video; it queries PyPI's advisory data, so it needs internet access to pypi.org).

## 0. Set up

```bash
git clone reminders.bundle reminders && cd reminders
git switch -c mywork 21fdb24          # the starting commit: urllib3 2.0.5, jinja2 3.1.2
cd .. && python3 -m venv venv-before && venv-before/bin/pip install -r reminders/requirements.txt
```

The bundle also holds the video's attempts and fix (`git log --oneline main`). Try it yourself before looking.

## 1. Discover

`pip-audit -r reminders/requirements.txt` and save the output. Then the JSON (`--format json`). How many rows? How many **unique** advisory IDs? (Video: 28 rows, 15 unique.) Your numbers may be higher: new advisories keep arriving.

## 2. Triage

For each unique advisory, fill a row in your own `triage.csv`: CVE, fixed-in version, *what it needs to be exploitable*, *does reminders.py do that?*, note. Read the advisory text, not just the title. Compare with the video's `triage.csv` afterwards.

## 3. Validate

```bash
python3 redirect_lab.py venv-before/bin/python reminders
```

Explain what each port plays, and which header the scanner doesn't know about.

## 4. Prioritise

Look up CVSS (osv.dev or the GitHub advisory), EPSS (first.org), and the CISA KEV catalog **for today**, and record each value with its source and date. Then set a priority with your organisation's policy (if you don't have one: P1 7 days, P2 30, P3 90, P4 next cycle; anything in KEV is at least P1) and write two sentences on why.

## 5. Remediate and verify

Try a fix, then re-run **all three**:

```bash
pip-audit -r reminders/requirements.txt
python3 redirect_lab.py <venv>/bin/python reminders
python3 functional_check.py <venv>/bin/python reminders
```

Record every attempt, including the ones that fail. Make a fresh venv for each dependency change so you're testing what's installed. Questions to answer:

- Does upgrading urllib3 alone pass the leak test? Why or why not?
- Why didn't `PoolManager(retries=False)` work on 2.0.5?

## 6. Record

Fill in `VULN-template.md` for your finding. Compare with `VULN-2026-014.md`. Your record is finished when someone who wasn't there could re-run your verification and get the same results.

## Deliverables

`audit-before`, `triage.csv`, validation output, your completed record, `audit-after`, leak-test and functional-check outputs, and your fix commit.
