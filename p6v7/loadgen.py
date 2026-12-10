#!/usr/bin/env python3
"""loadgen.py RATE SECONDS (LAB ONLY): write RATE lines/s to EACH site log (site1, site2), every line with a unique id."""
import datetime as dt, sys, time
rate, secs = int(sys.argv[1]), float(sys.argv[2]); fs = {s: open(f"run/site{s}.log", "a", buffering=1) for s in (1, 2)}
n = 0; t0 = time.time()
while time.time() - t0 < secs:
    due = int((time.time() - t0) * rate)
    while n < due:
        ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")
        for s, f in fs.items(): f.write(f"{ts} site{s} sshd[4242]: Accepted publickey for bob from 10.40.{s}0.21 port 22 id=s{s}-{n}\n")
        n += 1
    time.sleep(0.01)
print(f"wrote {n} lines per site ({n / (time.time() - t0):.0f}/s each)")
