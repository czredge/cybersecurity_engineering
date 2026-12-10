#!/usr/bin/env python3
"""verify.py design.yaml: run each claim's check against the lab. A diagram is a claim about a system, so check it."""
import subprocess, sys, yaml
D = yaml.safe_load(open(sys.argv[1])); ok = 0
for c in D["claims"]:
    r = subprocess.run(c["check"], shell=True, capture_output=True).returncode == 0; ok += r
    print(f"{'TRUE ' if r else 'FALSE'} {c['id']} {c['claim']}")
print(f"\n{ok}/{len(D['claims'])} claims about existing components hold in the lab")
