#!/usr/bin/env python3
"""DET-009 data encoded in DNS labels (from L4 / INC-0043 F4). Input: dnsmasq query log.
Alerts on labels of 8+ hex characters that decode to printable text, grouped by parent domain."""
import re, sys, collections
hits = collections.defaultdict(list)
for line in open(sys.argv[1]):
    m = re.search(r"query\[\w+\] (\S+) from", line)
    if not m: continue
    label, _, parent = m[1].partition(".")
    if len(label) >= 8 and len(label) % 2 == 0 and re.fullmatch(r"[0-9a-f]+", label):
        txt = bytes.fromhex(label)
        if all(32 <= b < 127 for b in txt): hits[parent].append(txt.decode())
for parent, parts in hits.items():
    print(f"ALERT DET-009 {parent}: {len(parts)} encoded label(s), decoded '{''.join(parts)}'")
print(f"DET-009: {len(hits)} alert(s)")
