#!/usr/bin/env python3
"""kev_report.py: summarize CISA's Known Exploited Vulnerabilities (KEV) catalog.

Usage:
    python3 kev_report.py kev_sample.json
    python3 kev_report.py https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json

The source can be a local file or an https URL. The report prints the total,
the entries added in the 30 days before the catalog's release date, and the top
vendors. The recent entries are written to kev_recent_<release date>.csv.

Exit codes: 0 success, 1 the catalog couldn't be loaded or read.
"""
import csv
import json
import logging
import sys
import urllib.request
from collections import Counter
from datetime import date, timedelta

WINDOW_DAYS = 30
TOP_VENDORS = 5

logging.basicConfig(format="%(levelname)s %(message)s", level=logging.INFO)
log = logging.getLogger("kev")


def load(source):
    """Return the catalog as a dict, from a file or an https URL."""
    if source.startswith("https://"):
        req = urllib.request.Request(source, headers={"User-Agent": "kev-report-lab/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    with open(source, encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[0])
        print("usage: python3 kev_report.py <file or https URL>", file=sys.stderr)
        return 1
    source = argv[1]
    try:
        catalog = load(source)
        entries = catalog["vulnerabilities"]
        released = date.fromisoformat(catalog["dateReleased"][:10])
    except Exception as e:  # report any load or format problem, then fail
        log.error("could not load catalog from %s: %s", source, e)
        return 1
    log.info("loaded %d entries from %s", len(entries), source)

    since = released - timedelta(days=WINDOW_DAYS)
    recent = [v for v in entries if date.fromisoformat(v["dateAdded"]) > since]
    recent.sort(key=lambda v: v["dateAdded"], reverse=True)
    vendors = Counter(v["vendorProject"] for v in entries)

    print(f"Catalog version {catalog.get('catalogVersion', '?')}, released {released}")
    print(f"Total entries:   {len(entries)}")
    print(f"Added in the {WINDOW_DAYS} days before release: {len(recent)}")
    print(f"Top {TOP_VENDORS} vendors:")
    for vendor, n in vendors.most_common(TOP_VENDORS):
        print(f"  {n:5d}  {vendor}")

    out = f"kev_recent_{released}.csv"
    fields = ["cveID", "vendorProject", "product", "dateAdded", "dueDate", "knownRansomwareCampaignUse"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(recent)
    log.info("wrote %d recent entries to %s", len(recent), out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
