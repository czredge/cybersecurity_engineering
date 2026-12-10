# Data protection worksheet: protect sensitive files and test restoration

Lab only: disposable Ubuntu VM, as root. `setup_lab45.sh` creates users `alice`, `bob`, `carol` and groups if missing, and a share at `/srv/examplevet/lab45/share` with fictional data. `disaster_drill.sh` deliberately damages that share.
Needs: `acl restic age rsync bc python3`.

```bash
sudo ./setup_lab45.sh
sudo python3 classify.py | tee my-classify-before.txt     # expect 7 findings
sudo ./access_check.sh   | tee my-access-before.txt       # expect 7 passed, 8 failed
sudo ./protect.sh
sudo python3 classify.py && sudo ./access_check.sh        # expect 0 findings, 15 passed
sudo ./backup-v1.sh                                      # the first version: read its output carefully
sudo ./restore_test.sh                                   # what's missing, and why?
# fix backup-paths.txt; compare backup-v1.sh with backup.sh
sudo ./backup.sh && sudo ./restore_test.sh               # expect 81 of 81
sudo RSYNC_OPTS=-a ./disaster_drill.sh                   # what's different?
sudo ./protect.sh && sudo ./backup.sh && sudo ./disaster_drill.sh   # expect data + ACLs identical
```

Real outputs from the video: `outputs/`. `restore_test.sh` never touches the live share; `disaster_drill.sh` refuses to run if `restore_test.sh` fails.

## 1. Classification

| Folder | Policy class | Classes found by content | Finding | Fix |
|---|---|---|---|---|
| | | | | |

What would `classify.py` miss? (Hint: scanned PDFs, other phone formats, names without IDs.)

## 2. Access

For two FAIL rows in your before-run, explain the business harm, then show the PASS after.

## 3. Retention and encryption

Which exports were deleted, and why is that a security control? Where is the finance manager's private key in your lab, and where should it be?

## 4. Backups

1. Why did `backup-v1.sh` exit 0? What would have noticed the missing folder without a restore test?
2. Your measured restore time, and the age of your newest snapshot (`restic snapshots`).
3. What would an attacker with root on this server do to these backups (T1490)? Design the production version: where the repository lives, which credentials the server has, and who holds the password.

## 5. Drill

What did the first drill restore correctly, and what not? How does `access_check.sh` after a restore prove the restore is complete?
