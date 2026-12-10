# Identity worksheet: restrict administrative access and verify the results

Lab only: a disposable Ubuntu VM where you are root. The scripts create lab users, change sudoers, run a second sshd on 127.0.0.1:2222 and edit `/etc/pam.d/sshd` (backed up and restored by `down`). Keep a second root session open. Passwords and TOTP secrets here are fictional and lab-only.

```bash
sudo apt-get install -y openssh-server sudo libpam-google-authenticator oathtool shellcheck
sudo ./identity_lab.sh before
sudo ./verify_access.sh            | tee my-before.txt     # expect 1 passed, 10 failed
sudo python3 access_review.py extit extit-adm alice clinicadmin dana backupsvc | tee my-review-before.txt
sudo ./identity_lab.sh harden      # or make each change yourself first (better)
sleep 31                           # DISALLOW_REUSE: a TOTP code can't be used twice in one 30 s window
sudo ./verify_access.sh            | tee my-after.txt      # expect 11 passed, 0 failed
sudo python3 access_review.py extit extit-adm alice clinicadmin dana backupsvc | tee my-review-after.txt
sudo ./identity_lab.sh down
```

Reference outputs from the video: `before.txt`, `after.txt`, `review-before.txt`, `review-after.txt`, `sshd-after.log`.

## 1. Before → after

| Test | Risk it represents | Control that fixed it | ATT&CK technique |
|---|---|---|---|
| T1 everyday account has sudo | | | |
| T2 shared account logs in | | | |
| T3 leaver logs in | | | |
| T5/T6 admin without MFA | | | |
| T10 service key opens a shell | | | |

## 2. Your own test

Add one test to `verify_access.sh` (for example: `alice` can't run `systemctl restart postgresql`; `extit` can't SSH as `extit-adm` with the everyday key). Show it failing before and passing after.

## 3. Decisions

- Sudo for admins: no password (MFA login is the gate) or password required? Why?
- Break-glass access: if the TOTP phone is lost, how does an admin get in? Who holds it, and how is its use detected?
- Key rotation: how often, and how will you know a key is old?

## 4. What remains, and what to monitor

Name two things these controls don't stop (hint: T1098.004, a live session after MFA) and the evidence you'd need to see them (P3-V11).

## 5. Risk

R2 was L3 × I5 = 15, planned to L2 × I4 = 8. What do your tests prove, and what would you still need to check on a real server?
