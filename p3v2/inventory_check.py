#!/usr/bin/env python3
"""inventory_check.py: compare what is actually listening on this host with the service inventory.

  python3 inventory_check.py services.csv vetapp01

Read-only: runs `ss -ltnpH` (TCP listeners with process names; run with sudo to see every process).
Reports listeners missing from the inventory, and inventory entries that aren't listening.
"""
import csv
import re
import subprocess
import sys


def listeners():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=True).stdout
    found = {}
    for line in out.splitlines():
        cols = line.split()
        addr = cols[3]
        proc = re.search(r'\(\("([^"]+)"', line)
        found[addr] = proc.group(1) if proc else "?"
    return found


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path, host = sys.argv[1], sys.argv[2]
    inv = {r["listen"]: r for r in csv.DictReader(open(path, encoding="utf-8")) if r["host"] == host}
    live = listeners()
    problems = 0
    for addr, proc in sorted(live.items()):
        if addr in inv:
            print(f"OK         {addr:<18} {proc:<14} inventory: {inv[addr]['service']} ({inv[addr]['exposure']})")
        else:
            wide = addr.startswith(("0.0.0.0:", "[::]:", "*:"))
            print(f"UNKNOWN    {addr:<18} {proc:<14} not in inventory" + ("  <- listens on all interfaces" if wide else ""))
            problems += 1
    for addr, row in sorted(inv.items()):
        if addr not in live:
            print(f"MISSING    {addr:<18} {row['service']:<14} in inventory, not listening")
            problems += 1
    print(f"{problems} difference(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
