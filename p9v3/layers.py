#!/usr/bin/env python3
"""layers.py CHOICE.yaml: defence in depth. Every inherent High or Very high risk should be covered by at least two control types,
one of them preventive or detective. One kind of control means one way to fail. Also lists untested controls per risk."""
import csv, sys, yaml
C = {c["id"]: c for c in yaml.safe_load(open("controls.yaml"))}; ch = yaml.safe_load(open(sys.argv[1]))
K = {r["id"]: r for r in csv.DictReader(open("risks.csv"))}; F = 0
for k, r in K.items():
    s = int(r["L"]) * int(r["I"])
    if s < 10: continue
    cs = [C[c] for c in ch["chosen"] if k in C[c]["effects"]]; types = sorted({c["type"] for c in cs})
    ok = len(types) >= 2 and ({"preventive", "detective"} & set(types)); F += not ok
    unt = [c["id"] for c in cs if c["evidence"].startswith("untested")]
    print(f"{'PASS' if ok else 'FAIL'} {k} ({s}) {r['risk'][:52]:52} types: {', '.join(types) or 'none'}" + (f" · untested: {' '.join(unt)}" if unt else ""))
sys.exit(1 if F else 0)
