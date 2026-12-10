# P4-V4 · Application Security Fundamentals

Stage 4 · Infrastructure Security · Lesson 49 of 98

*A password in your code is a breach waiting to happen. Find an exposed secret and fix it properly, including the Git history.*

**Book and video:** chapter P4-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Identify and fix an exposed application secret, and record every copy.

## Before you start

Your lab VM with Python, Git, `gitleaks`, `pip-audit`, and `git-filter-repo`. Time: about 75 minutes, including the video.

## Files

In this folder:

- `appsec-worksheet.md`
- `attack_demo.sh`
- `booking-mini-fixed.bundle`
- `booking-mini-flawed.bundle`
- `forge_session.py`
- `gitleaks-examplevet.toml`
- `outputs/` (14 files)
- `pre-commit`
- `rotate_secrets.sh`
- `verify_fix.sh`

## Steps

The options below are the ones used in the video.

1. Clone the flawed app, start it, and run the attack demo:

```
git clone booking-mini-flawed.bundle booking-mini
bash attack_demo.sh
```

   It reads the secrets from `/debug/config` and forges an admin session.
2. Scan with and without the ExampleVet rules, and compare:

```
gitleaks detect --source booking-mini
gitleaks detect --source booking-mini --config gitleaks-examplevet.toml
```

3. Fix it, in this order: rotate (`bash rotate_secrets.sh`), move the secrets out of the repository, remove the debug endpoint, clean the history with `git filter-repo`, and install the kit's `pre-commit` hook.
4. Verify: `bash verify_fix.sh`, until all eight checks pass.
5. List every copy of the secret you found, such as clones, `__pycache__` files, and backups, and the ones you can't reach.

## You're done when

- [ ] All eight checks in `verify_fix.sh` pass.
- [ ] Your list names every copy found, and every copy you can't reach.

## If it doesn't work

- **A custom rule matches your placeholder text.** Add a rule-level allowlist, as the video did.
- **Old secrets still appear in a scan.** Check compiled `__pycache__` files and other clones. History rewriting only cleans this repository.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
