"""check.py RUN_DIR N OUTAGE_END: which sequence numbers reached the destination? missing ranges, duplicates, recovery time."""
import json, re, sys, collections, os
d, n, back = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0
seen = collections.Counter(); last_arrival = 0
for line in open(f"{d}/out.json"):
    try: doc = json.loads(line)
    except json.JSONDecodeError: continue          # a line the gateway is still writing: count it on the next poll
    for rl in doc["resourceLogs"]:
        for sl in rl["scopeLogs"]:
            for r in sl["logRecords"]:
                m = re.search(r'"seq": (\d+)', list(r["body"].values())[0])
                if m: seen[int(m[1])] += 1
miss = [i for i in range(1, n + 1) if i not in seen]
ranges = []
for i in miss:
    if ranges and i == ranges[-1][1] + 1: ranges[-1][1] = i
    else: ranges.append([i, i])
dups = sum(c - 1 for c in seen.values() if c > 1)
print(f"sent {n} · delivered {len(seen)} unique · missing {len(miss)}" + (f" ({', '.join(f'{a}-{b}' if a != b else str(a) for a, b in ranges)})" if miss else "") + f" · duplicates {dups}")
