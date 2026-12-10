# Notes: KEV report job

## Schedule
kev_report.py runs at 02:00 from alice's crontab and writes to ~/kev.log.

## Known issue (fixed)
The job failed under cron because it used a relative path to kev_sample.json and cron starts in the home directory. Fixed by changing into the project folder first.
