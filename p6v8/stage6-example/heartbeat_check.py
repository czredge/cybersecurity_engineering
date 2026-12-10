#!/usr/bin/env python3
"""heartbeat_check.py HEARTBEAT_FILE [MAX_AGE_S]: alert if the detector hasn't written its heartbeat recently.
P6-V2's detector died twice and nothing noticed (events kept being stored, no alerts raised). detect.py writes the
current time to its heartbeat file after every 5 s cycle; this check runs from cron or the health monitor."""
import os, sys, time
f = sys.argv[1]; max_age = float(sys.argv[2]) if len(sys.argv) > 2 else 15
try: age = time.time() - float(open(f).read().strip())
except (FileNotFoundError, ValueError): age = float("inf")
stamp = time.strftime("%Y-%m-%d %H:%M:%S")
if age > max_age: print(f"{stamp}  STALE detector: last heartbeat {age:.0f} s ago (limit {max_age:.0f} s)"); sys.exit(2)
print(f"{stamp}  OK detector: heartbeat {age:.1f} s ago"); sys.exit(0)
