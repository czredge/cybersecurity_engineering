#!/usr/bin/env python3
"""score.py TIMELINE.json [TRUTH]: compare your reconstructed timeline with the answer key (default answer-key/truth.txt).
Timeline format: a JSON list of {"t": ISO time with zone, "tech": ATT&CK ID, "what": text}.
Run only AFTER the investigation. A step counts as found if the timeline has its technique between 2 s before the step and the
start of the next step (+3 s); the error is the timeline's first matching time minus the answer key's time."""
import json, re, sys, datetime as dt
TL = [dict(x, t=dt.datetime.fromisoformat(x["t"])) for x in json.load(open(sys.argv[1])) if x["t"]]
steps = []
for l in open(sys.argv[2] if len(sys.argv) > 2 else "answer-key/truth.txt"):
    m = re.match(r"(\S+) (S\d) (\w+): (.*)\((T[\d.]+(?:, T[\d.]+)*)\)", l)
    if m: steps.append(dict(t=dt.datetime.fromisoformat(m[1].replace("Z", "+00:00")), id=m[2], kind=m[3], what=m[4].strip(), techs=m[5].split(", ")))
found = 0
for i, s in enumerate(steps):
    end = (steps[i + 1]["t"] if i + 1 < len(steps) else s["t"] + dt.timedelta(seconds=10)) + dt.timedelta(seconds=3)
    res = []
    for te in s["techs"]:
        hit = [x for x in TL if x["tech"] == te and s["t"] - dt.timedelta(seconds=2) <= x["t"] <= end]
        res.append((te, hit[0] if hit else None))
    ok = all(h for _, h in res); found += ok
    print(f"{'FOUND  ' if ok else 'PARTIAL' if any(h for _, h in res) else 'MISSED '} {s['id']} {s['kind']:8} {s['what'][:60]:60} " +
          " · ".join(f"{te} {'%+.1f s' % (h['t'] - s['t']).total_seconds() if h else 'not found'}" for te, h in res))
print(f"\n{found}/{len(steps)} steps fully reconstructed")
