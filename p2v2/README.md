# P2-V2 · Python Fundamentals

Stage 2 · Automation and AI · Lesson 14 of 98

*Python is the most useful second skill in IT. Pull live data from an API and turn it into a clean report.*

**Book and video:** chapter P2-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Retrieve data from an API and produce a report.

## Before you start

Your lab VM with Python 3 (included in Ubuntu). Time: about 60 minutes, including the video.

## Files

In this folder:

- `kev_report.py`
- `kev_sample.json`

## Steps

1. Run the report against the offline sample first:

```
$ python3 kev_report.py kev_sample.json
INFO loaded 6 entries from kev_sample.json
```

   It prints the total, the entries added in the last 30 days, and the top vendors, and writes the recent entries to a CSV file.
2. Open the CSV it names, and check that the rows match the report.
3. Run it against CISA's live Known Exploited Vulnerabilities catalog:

```
python3 kev_report.py https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
```

   The numbers are much larger, and change over time.
4. Break it on purpose:

```
$ python3 kev_report.py missing.json; echo "exit=$?"
ERROR could not load catalog from missing.json: [Errno 2] No such file or directory: 'missing.json'
exit=1
```

## About this kit

- `kev_sample.json` holds six fictional entries in the same format as CISA's feed. "Recent" means added in the 30 days before the catalog's `dateReleased`, so the sample gives the same answer whenever you run it: 3 recent entries.
- `missing.json` is deliberately not in this folder. Step 4 uses it to show what a failure looks like.
- The CSV is written to the folder you run the script from, as `kev_recent_<release date>.csv`.

## You're done when

- [ ] The report runs on the sample and on the live feed.
- [ ] The CSV matches the report.
- [ ] A missing file logs an error and exits 1.

## If it doesn't work

- **The live feed fails.** A proxy or firewall may block it. The script should log the error and exit 1, which is the behavior you're testing. Check the URL on cisa.gov; agency URLs sometimes move.
- **`ModuleNotFoundError: requests`.** Install it with `sudo apt install python3-requests`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
