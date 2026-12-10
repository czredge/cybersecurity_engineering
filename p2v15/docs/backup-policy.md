# Backup policy (lab)

## Schedule
Backups run nightly at 01:30 from cron on each lab server and are sent to lab-backup01.

## Retention
We keep 7 daily, 4 weekly, and 6 monthly snapshots. Older snapshots are pruned automatically after each backup.

## Restore tests
A restore test is done on the first Monday of each month. Results are recorded in the change log.
