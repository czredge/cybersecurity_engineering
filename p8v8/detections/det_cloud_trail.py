#!/usr/bin/env python3
"""DET-007 cloud audit trail tampered (from L2 / INC-0043 F6). Input: cloud API recording (lab stand-in for CloudTrail).
Alerts on any call that stops, deletes or narrows the audit trail. Context (change records) decides whether it was planned."""
import json, re, sys
BAD = {"StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors"}
n = 0
for line in open(sys.argv[1]):
    r = json.loads(line); h = r["headers"]
    op = (h.get("X-Amz-Target") or "").rsplit(".", 1)[-1]
    if op in BAD:
        key = re.search(r"Credential=(\w+)", h.get("Authorization", "")); n += 1
        print(f"ALERT DET-007 {h.get('X-Amz-Date')} {op} by key {key[1] if key else '?'}")
print(f"DET-007: {n} alert(s)")
