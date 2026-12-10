#!/usr/bin/env python3
"""reconcile.py: every id written to the site logs vs every id that reached either gateway: missing, duplicated, and where each landed."""
import collections, json, re
src = collections.Counter(m for s in (1, 2) for m in re.findall(r"id=(s\d-\d+)", open(f"run/site{s}.log").read()))
got = {g: collections.Counter() for g in "ab"}
for g in "ab":
    try:
        for line in open(f"run/out-{g}.jsonl"):
            for rl in json.loads(line)["resourceLogs"]:
                for sl in rl["scopeLogs"]:
                    for r in sl["logRecords"]: got[g].update(re.findall(r"id=(s\d-\d+)", r["body"]["stringValue"]))
    except FileNotFoundError: pass
both = got["a"] + got["b"]
missing = sum((src - both).values()); dups = sum((both - src).values())
by_site = {f"site{s}→{g}": sum(v for k, v in got[g].items() if k.startswith(f"s{s}-")) for s in (1, 2) for g in "ab"}
print(f"written {sum(src.values())} · received {sum(both.values())} · missing {missing} · duplicates {dups} · " + " · ".join(f"{k} {v}" for k, v in by_site.items()))

def ranges(ids):
    nums = sorted(int(i.split("-")[1]) for i in ids); out = []
    for n in nums:
        if out and n == out[-1][1] + 1: out[-1][1] = n
        else: out.append([n, n])
    return out
for s in (1, 2):
    miss = [k for k in (src - both) if k.startswith(f"s{s}-")]
    rg = ranges(miss)
    print(f"site{s} missing: {len(miss)} in {len(rg)} range(s): " + ", ".join(f"{a}-{b}" for a, b in rg[:6]) + (" …" if len(rg) > 6 else ""))
