#!/usr/bin/env python3
"""DET-008 admin SSH login from an unapproved source (from L3 / INC-0043 F1). Input: sshd log (VERBOSE).
Approved admin sources come from context/admin-sources.txt; a successful admin login from anywhere else alerts."""
import re, sys
log, allow = sys.argv[1], {l.split("#")[0].strip() for l in open(sys.argv[2]) if l.split("#")[0].strip()}
ADMINS = {"vetadmin"}; n = 0
for i, line in enumerate(open(log), 1):
    m = re.search(r"Accepted publickey for (\S+) from (\S+) port \d+ ssh2: \S+ (SHA256:\S+)", line)
    if m and m[1] in ADMINS and m[2] not in allow:
        n += 1; print(f"ALERT DET-008 line {i}: {m[1]} from {m[2]} key {m[3][:20]}…")
print(f"DET-008: {n} alert(s)")
