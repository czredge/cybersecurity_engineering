#!/usr/bin/env python3
"""lifecycle_map.py: summarize controls by lifecycle function and list the gaps.

  python3 lifecycle_map.py controls.csv

Functions follow NIST CSF 2.0: Govern, Identify, Protect, Detect, Respond, Recover.
A control counts as covered only when it has an owner AND tested evidence.
"""
import csv
import sys

FUNCS = ["Govern", "Identify", "Protect", "Detect", "Respond", "Recover"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    print(f"{'function':<10}{'tested':>8}{'untested':>10}{'missing':>9}   coverage")
    for f in FUNCS:
        r = [x for x in rows if x["function"] == f]
        t = sum(x["status"] == "tested" and bool(x["owner"]) for x in r)
        u = sum(x["status"] == "untested" for x in r)
        m = sum(x["status"] == "missing" for x in r)
        bar = "#" * t + "-" * u + "." * m
        print(f"{f:<10}{t:>8}{u:>10}{m:>9}   {bar}")
    print("\ngaps:")
    for x in rows:
        if not x["owner"]:
            print(f"  NO OWNER   {x['function']:<9} {x['control']}")
    for x in rows:
        if x["status"] == "missing" and x["owner"]:
            print(f"  MISSING    {x['function']:<9} {x['control']}  (owner: {x['owner']})")
    for x in rows:
        if x["status"] == "untested":
            print(f"  UNTESTED   {x['function']:<9} {x['control']}  (owner: {x['owner']})")
    print("\nlegend: # tested   - untested   . missing")


if __name__ == "__main__":
    main()
