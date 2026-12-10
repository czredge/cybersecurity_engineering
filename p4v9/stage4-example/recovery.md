# Recovery procedures

## Targets
| System | RTO target | RPO target | Measured | Last tested |
|---|---|---|---|---|
| File share (records, treatment, invoices, exports) | 4 hours | 24 hours (nightly backup) | full restore of 81 files in 1.0 s **[measured]**, lab size; production share is about 40 GB, restore time **[estimated]** 45 min | 2026-11-02 |
| booking app (container) | 2 hours | n/a (stateless; data in the database) | redeploy by digest **[estimated]** 5 min | not yet: planned 2026-12 |

Last tested: 2026-11-02 (file share drill, `evidence/restore-drill.txt`).

## Procedure: restore the file share after loss or ransomware
1. Isolate: disconnect the server from the staff network (router rule `share-isolate`); don't power it off (evidence).
2. Confirm the backup is intact: `restic check` on the repository; note the newest snapshot time (this is your real RPO).
3. Restore into an empty folder, never over the live share: `restic restore latest --target /srv/restore-$(date +%F)`.
4. Compare with `restore_test.sh` (hashes) if any live data survived; otherwise spot-check 10 files with their owners.
5. Copy back with ACLs: `rsync -aAX /srv/restore-…/share/ /srv/examplevet/share/` (`-a` alone drops ACLs: first drill, `evidence/restore-drill-1.txt`).
6. Run `access_check.sh`: all 15 combinations must pass before staff reconnect.
7. Reconnect; record times for each step and update the Measured column.

## Procedure: redeploy the booking app
1. Find the last signed digest in the pipeline summary.
2. `./deploy.sh IMAGE@DIGEST` (verifies the signature; refuses tags).
3. Check health, log in, run `check_container.sh`: 12 of 12.

## What the drills found
- First drill: data identical, **74 ACL entries lost** (`rsync -a`). Fixed in step 5; second drill identical (`evidence/restore-drill.txt`).
- The backup repository is on the same host as the share. A root-level attacker can delete it: see residual R1.

## Not yet tested
App redeploy from scratch; cloud bucket restore with object versions. Both scheduled for 2026-12.
