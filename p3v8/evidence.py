#!/usr/bin/env python3
"""evidence.py: collect evidence with hashes and a chain-of-custody log, and verify it later.

  python3 evidence.py collect CASE FILE "note"   # copy FILE into evidence/CASE/, read-only, hash it, log it
  python3 evidence.py verify CASE                # recompute every hash and compare with the log

The log (evidence/CASE/custody.csv) records UTC time, operator, action, file, SHA-256 and a note.
Keep a copy of the log (or its hash) somewhere the evidence folder's users can't write.
"""
import csv
import datetime
import getpass
import hashlib
import os
import shutil
import sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def log(case_dir, action, name, digest, note):
    path = os.path.join(case_dir, "custody.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["utc_time", "operator", "action", "file", "sha256", "note"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), getpass.getuser(), action, name, digest, note])


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("collect", "verify"):
        sys.exit(__doc__)
    case_dir = os.path.join("evidence", sys.argv[2])
    if sys.argv[1] == "collect":
        src, note = sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else ""
        os.makedirs(case_dir, exist_ok=True)
        dst = os.path.join(case_dir, os.path.basename(src))
        if os.path.exists(dst):
            sys.exit(f"refusing to overwrite existing evidence {dst}")
        shutil.copy2(src, dst)
        os.chmod(dst, 0o444)
        digest = sha256(dst)
        log(case_dir, "collected", os.path.basename(src), digest, note)
        print(f"collected {dst}  sha256={digest[:16]}…")
        return 0
    rows = [r for r in csv.DictReader(open(os.path.join(case_dir, "custody.csv"), encoding="utf-8")) if r["action"] == "collected"]
    bad = 0
    for r in rows:
        actual = sha256(os.path.join(case_dir, r["file"]))
        ok = actual == r["sha256"]
        bad += not ok
        print(f"{'OK      ' if ok else 'MISMATCH'}  {r['file']}  logged {r['sha256'][:16]}…  now {actual[:16]}…")
    log(case_dir, "verified", "*", "-", f"{len(rows) - bad}/{len(rows)} OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
