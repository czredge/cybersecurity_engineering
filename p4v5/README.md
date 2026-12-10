# P4-V5 · Data Protection

Stage 4 · Infrastructure Security · Lesson 50 of 98

*Encryption only counts if you can get the data back. Protect sensitive files and test the restore.*

**Book and video:** chapter P4-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Protect sensitive files, and prove you can restore data and permissions.

## Before you start

A disposable lab VM, with `restic`, `age`, and `acl` installed. Time: about 90 minutes, including the video.

## Files

In this folder:

- `access_check.sh`
- `backup-paths.txt`
- `backup-v1.sh`
- `backup.sh`
- `classify.py`
- `data-policy.csv`
- `data-worksheet.md`
- `disaster_drill.sh`
- `outputs/` (12 files)
- `protect.sh`
- `restore_test.sh`
- `setup_lab45.sh`

## Steps

The options below are the ones used in the video.

1. Set up and assess: `sudo bash setup_lab45.sh`, `python3 classify.py`, then `sudo bash access_check.sh`. Save the findings.
2. Protect, and check again: `sudo bash protect.sh`, then `sudo bash access_check.sh`.
3. Back up with the first version, then test the restore:

```
sudo bash backup-v1.sh
sudo bash restore_test.sh       # explain what it finds
```

4. Fix the cause, then back up and test until every file matches: `sudo bash backup.sh`, then `sudo bash restore_test.sh`.
5. Run the disaster drill until data and permissions are both identical: `sudo bash disaster_drill.sh`. It refuses to run until the restore test passes.
6. Record your restore time.

## You're done when

- [ ] Access matches the policy for every person and folder.
- [ ] The restore test matches every file.
- [ ] The drill restores data and permissions, and you've recorded the time.

## If it doesn't work

- **The restore test reports missing files.** A backup path is wrong. Check `backup-paths.txt`; the kit's first version has a typo on purpose.
- **Permissions differ after the drill.** Use `rsync -a -A -X` to copy back.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
