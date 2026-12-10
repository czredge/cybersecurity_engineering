#!/usr/bin/env python3
"""capstone_check.py PACKAGE/ [attack-ids-v20.tsv]: checks a capstone package against the brief.
Presence, evidence quality per deliverable, ATT&CK IDs valid in v20 (not revoked), the demonstration record, and every figure in the summary
traced to the file it cites. It can't judge whether the design is good. That's what the presentation is for."""
import csv, json, os, re, sys, yaml
P = sys.argv[1].rstrip("/"); TSV = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack-ids-v20.tsv")
IDS = {}
for l in open(TSV):
    if l.startswith("#"): continue
    i, name, rev = (l.rstrip("\n").split("\t") + ["", ""])[:3]; IDS[i] = rev
X = yaml.safe_load(open(f"{P}/index.yaml")); Dl = X["deliverables"]; R = []
rd = lambda f: open(os.path.join(P, f), errors="replace").read() if os.path.exists(os.path.join(P, f)) else ""
def check(cid, name, bad): R.append(not bad); print(f"{'PASS' if not bad else 'FAIL'}  {cid:4} {name}" + "".join(f"\n           {b}" for b in bad[:6]))
check("S1", "index: lab statement and all 10 deliverables", ([] if re.search(r"lab exercise", X.get("lab_statement", ""), re.I) else ["no lab statement"]) +
      [f"D{i:02d} missing" for i in range(1, 11) if f"D{i:02d}" not in Dl])
check("S2", "every listed file exists and isn't empty", [f"{k}: {f}" for k, d in Dl.items() for f in d["files"] if not rd(f).strip() and not os.path.getsize(os.path.join(P, f)) if os.path.exists(os.path.join(P, f))] +
      [f"{k}: {f} missing" for k, d in Dl.items() for f in d["files"] if not os.path.exists(os.path.join(P, f))])
txt = lambda k: "\n".join(rd(f) for f in Dl[k]["files"] if not f.endswith(".png"))
check("D01", "diagram (image or source) and an asset inventory with business owners",
      ([] if any(f.endswith((".png", ".svg", ".dot", ".mmd")) for f in Dl["D01"]["files"]) else ["no diagram"]) + ([] if re.search(r"business_owner|owner", txt("D01")) else ["no owner column"]))
check("D02", "risks scored (likelihood × impact) and a threat model with ATT&CK techniques",
      ([] if re.search(r"\bL\b.*\bI\b|likelihood", txt("D02").splitlines()[0] if txt("D02") else "", re.I) or ",L,I," in txt("D02") else ["no likelihood/impact"]) + ([] if re.search(r"T1\d{3}", txt("D02")) else ["no techniques"]))
check("D03/D06/D08", "verification outputs contain real PASS/FAIL or VALIDATED results",
      [k for k in ("D03", "D06", "D08") if not re.search(r"\b(PASS|FAIL|VALIDATED|TRUE|FALSE)\b", txt(k))])
check("D04", "automation shown to survive a re-run or restart", [] if re.search(r"restart", txt("D04"), re.I) and re.search(r"PASS", txt("D04")) else ["no restart/re-run evidence"])
check("D05", "telemetry health: something pages when a source or the pipeline itself stops",
      [] if re.search(r"source down|heartbeat", txt("D05")) else ["no source-health or heartbeat check"])
bad = []
for k in ("D02", "D06"):
    for t in sorted(set(re.findall(r"\bT1\d{3}(?:\.\d{3})?\b", txt(k)))):
        if t not in IDS: bad.append(f"{k}: {t} isn't in ATT&CK v20")
        elif IDS[t]: bad.append(f"{k}: {t} is revoked in v20 (→ {IDS[t]})")
steps = json.loads(rd(X["demo"]["steps"]) or "[]")
for s in steps:
    t = s.get("technique", "")
    if t not in IDS: bad.append(f"demo {s['id']}: {t} isn't in ATT&CK v20")
    elif IDS[t]: bad.append(f"demo {s['id']}: {t} is revoked in v20 (→ {IDS[t]})")
check("ATT", "every ATT&CK ID valid and current in v20 (threat model, detections, demo)", bad)
check("D07", "incident report: UTC timeline citing evidence", [] if re.search(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", txt("D07")) and re.search(r"\bE0\d\b", txt("D07")) else ["no UTC timeline with evidence IDs"])
check("D09", "value assessment labels its numbers measured / estimated / assumed",
      [] if all(re.search(w, txt("D09"), re.I) for w in ("measured", "estimated|estimate", "assum")) else ["labels missing"])
dm = X["demo"]; plan = yaml.safe_load(rd(dm["plan"]) or "{}"); obs = rd(dm["observed"]); cannot = rd(dm["cannot"])
check("DEMO", "demonstration: approved plan, every step verified as happening, expected vs observed, a cleanup record",
      ([] if plan.get("status") == "approved" else ["plan not approved"]) + [f"{s['id']} didn't happen" for s in steps if not s.get("happened")] +
      ([] if re.search(r"expected.*observed", obs) else ["no expected-vs-observed table"]) + ([] if rd(dm["cleanup"]).strip() else ["no cleanup record"]))
check("GAPS", "what the design still can't detect or prevent: stated, and each observed miss explained",
      [f"{s} missed in the demo but not explained in CANNOT.md" for s in re.findall(r"^(S\d+) .*no page", obs, re.M) if not re.search(rf"\b{s}\b", cannot)] +
      ([] if re.search(r"not prevented|can't detect", cannot, re.I) else ["no prevention or by-design limits"]))
bad = []
for line in rd(Dl["D10"]["files"][0]).splitlines():
    srcs = re.findall(r'\[src: (\S+) "([^"]+)"\]', line)
    bad += [f"\"{t}\" not in {f}" for f, t in srcs if t not in rd(f)]
    nums = re.findall(r"\$\d{1,3}(?:,\d{3})*|\b\d+(?:\.\d+)?%|\b\d+ of \d+\b", re.sub(r'\[src: [^\]]+\]', "", line))
    if nums and not srcs: bad.append(f"unsourced {nums}: {line.strip()[:60]}…")
    for n in nums:
        if srcs and not any(n in rd(f) or n.lstrip("$") in rd(f) for f, _ in srcs): bad.append(f"{n} isn't in any file cited on its line")
check("D10", "management summary: every figure is in a file cited on its line", bad)
print(f"\n{sum(R)}/{len(R)} checks passed")
