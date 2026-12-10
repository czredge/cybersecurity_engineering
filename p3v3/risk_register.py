#!/usr/bin/env python3
"""risk_register.py: rank risks and draw a 5x5 heat map from risks.csv.

  python3 risk_register.py risks.csv            # current risk (likelihood x impact, with existing controls)
  python3 risk_register.py risks.csv --residual # after the planned treatment

Scores are ordinal judgments (1-5). The product is a rough way to sort, not a measurement:
always read the rationale column, and compare risks with each other rather than trusting the number.
"""
import csv
import sys

BANDS = [(15, "HIGH"), (8, "MEDIUM"), (0, "LOW")]


def band(score):
    return next(name for floor, name in BANDS if score >= floor)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    residual = "--residual" in sys.argv
    lk, ik = ("L2", "I2") if residual else ("L", "I")
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    for r in rows:
        r["score"] = int(r[lk]) * int(r[ik])
    rows.sort(key=lambda r: (-r["score"], -int(r[ik])))

    print(f"{'RESIDUAL' if residual else 'CURRENT'} RISK  (likelihood x impact, 1-5 each)\n")
    print(f"{'id':<4}{'L':>2}{'I':>3}{'score':>7}  {'band':<7} risk")
    for r in rows:
        print(f"{r['id']:<4}{r[lk]:>2}{r[ik]:>3}{r['score']:>7}  {band(r['score']):<7} {r['risk']}")

    print("\nimpact ->      1     2     3     4     5")
    for L in range(5, 0, -1):
        cells = []
        for I in range(1, 6):
            ids = ",".join(r["id"] for r in rows if int(r[lk]) == L and int(r[ik]) == I)
            cells.append(f"{ids:^6}" if ids else "  .   ")
        print(f"likelihood {L}  " + "".join(cells))
    return 0


if __name__ == "__main__":
    sys.exit(main())
