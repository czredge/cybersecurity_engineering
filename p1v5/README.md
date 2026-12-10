# P1-V5 · Storage and Recovery

Stage 1 · Systems Foundations · Lesson 5 of 98

*A snapshot saved you once, so it's a backup, right? Not quite. Restore a deleted file and learn why snapshots alone will fail you.*

**Book and video:** chapter P1-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Restore a deleted folder, prove it with hashes, and explain why a snapshot alone isn't a backup strategy.

## Before you start

Your lab VM from P1-V4. Take a snapshot first. Time: about 45 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `i.txt`
- `file1.txt`
- `file2.txt`
- `file3.txt`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Create a test folder with three files:

```
mkdir -p ~/restore-test && cd ~/restore-test
for i in 1 2 3; do echo "test file $i" > file$i.txt; done
```

2. Record their hashes: `sha256sum file*.txt | tee ~/hashes-before.txt`
3. Back the folder up to a separate location:

```
sudo mkdir -p /backup
sudo tar -czf /backup/restore-test.tar.gz -C ~ restore-test
tar -tzf /backup/restore-test.tar.gz      # list what's inside
```

4. Delete the original: `cd ~ && rm -rf ~/restore-test`. Confirm it's gone with `ls ~/restore-test`.
5. Restore and time it: `time tar -xzf /backup/restore-test.tar.gz -C ~`
6. Prove the restore:

```
$ cd ~/restore-test && sha256sum -c ~/hashes-before.txt
file1.txt: OK
file2.txt: OK
file3.txt: OK
```

7. In your notes, explain in three or four sentences why your VM snapshot alone isn't a backup strategy.

**Optional:** add a second virtual disk to the VM and use it for `/backup`. That makes the separate location real.

## You're done when

- [ ] Every file reports `OK` against the original hashes.
- [ ] You've recorded how long the restore took.
- [ ] Your notes explain why a snapshot isn't a backup.

## If it doesn't work

- **`sha256sum: hashes-before.txt: No such file`.** Use the full path `~/hashes-before.txt`, and run the check inside `~/restore-test`.
- **A file reports `FAILED`.** The restored file differs. Check that you restored the right archive, and that you didn't edit the files after hashing.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
