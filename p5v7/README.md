# P5-V7 · Storage and Lifecycle

Stage 5 · Data Engineering · Lesson 61 of 98

*Keep logs too short and you lose evidence; keep them too long and you lose money. Set retention and test a restore.*

**Book and video:** chapter P5-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Implement retention, and test restoration.

## Before you start

Your lab VM with PostgreSQL 16 and moto. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `setup_streams.py`
- `lifecycle.json`
- `snapshot.py`
- `lifecycle.py`
- `snapshot_lifecycle.py`
- `restore.py`
- `restore_all_test.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Create the streams, partitioned by day: `python3 setup_streams.py`.
2. Write a retention policy per stream in `lifecycle.json`, with a reason, and a legal hold that really falls inside a deletion window.
3. Snapshot with manifests: `python3 snapshot.py`.
4. Apply retention to the data and the snapshots: `python3 lifecycle.py`, then `python3 snapshot_lifecycle.py`.
5. Destroy one partition, restore it through a scratch database, and verify rows and hash: `python3 restore.py`.
6. Time a full restore: `python3 restore_all_test.py`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Retention runs on data and snapshots, and the hold is respected.
- [ ] A partition restore verifies against its manifest.
- [ ] You've recorded the full restore time.

## If it doesn't work

- **The partition restore fails: relation does not exist.** A partition needs its parent. Restore through a scratch database with the stored schema.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
