#!/usr/bin/env python3
"""check_package.py: check a Stage 3 project package for completeness and consistency.

  python3 check_package.py PACKAGE_DIR [--attack data/enterprise-attack.json]

It checks structure and cross-references, not quality: a package can pass and still be shallow.
Required files: risk-register.csv, threat-model.md, attack-mapping.csv, controls.csv, telemetry.csv,
detection-value.md, decisions.md (plus an asset inventory: assets.csv)."""
import argparse, csv, os, re, sys

p = argparse.ArgumentParser(); p.add_argument("pkg"); p.add_argument("--attack", default="data/enterprise-attack.json")
a = p.parse_args()
P = lambda f: os.path.join(a.pkg, f)
results = []
def check(name, ok, detail=""):
    results.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))
def warn(name, detail): print(f"WARN  {name}\n      {detail}")
def rows(f):
    try: return list(csv.DictReader(open(P(f), encoding="utf-8")))
    except FileNotFoundError: return None

need = ["assets.csv", "risk-register.csv", "threat-model.md", "attack-mapping.csv", "controls.csv", "telemetry.csv", "detection-value.md", "decisions.md"]
missing = [f for f in need if not os.path.exists(P(f))]
check("all deliverables present", not missing, "missing: " + ", ".join(missing))

# --- risk register
R = rows("risk-register.csv") or []
rid = {r["id"] for r in R}
bad = [r["id"] for r in R if not all(r.get(k, "").isdigit() and 1 <= int(r[k]) <= 5 for k in ("L", "I", "L2", "I2"))]
check("risk register: likelihood and impact 1–5, before and after treatment", R and not bad, f"bad scores: {bad}")
check("risk register: every risk has an owner and a treatment", R and all(r.get("owner") and r.get("treatment") for r in R),
      "missing owner/treatment: " + ", ".join(r["id"] for r in R if not (r.get("owner") and r.get("treatment"))))
up = [r["id"] for r in R if r.get("L2", "").isdigit() and int(r["L2"]) * int(r["I2"]) > int(r["L"]) * int(r["I"])]
check("risk register: residual risk not higher than inherent", not up, f"residual > inherent: {up}")

# --- threat model
tm = open(P("threat-model.md"), encoding="utf-8").read() if os.path.exists(P("threat-model.md")) else ""
check("threat model: trust boundary, threats, decisions, review", all(re.search(k, tm, re.I) for k in ("trust boundar", "what can go wrong|threat", "mitigat", "did we do a good job|review")),
      "expected sections on trust boundaries, threats, mitigations and a review")

# --- ATT&CK mapping
M = rows("attack-mapping.csv") or []
techs = {m["technique"].strip() for m in M}
check("ATT&CK mapping: evidence is observed / assumed / unknown", M and all(m.get("evidence") in ("observed", "assumed", "unknown") for m in M),
      "bad evidence labels: " + ", ".join(m["step"] for m in M if m.get("evidence") not in ("observed", "assumed", "unknown")))
check("ATT&CK mapping: every step links to a risk in the register", M and all(m.get("risk") in rid for m in M),
      "unlinked steps: " + ", ".join(f"{m['step']}→{m.get('risk')}" for m in M if m.get("risk") not in rid))
if os.path.exists(a.attack):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from attack_map import load
    version, tactics, order, T, revoked_by = load(a.attack)
    probs = []
    for m in M:
        t = T.get(m["technique"].strip())
        if not t: probs.append(f"step {m['step']}: {m['technique']} unknown")
        elif t.get("revoked"): probs.append(f"step {m['step']}: {m['technique']} revoked → {revoked_by.get(m['technique'])}")
        elif m["tactic"] not in [tactics[k["phase_name"]] for k in t.get("kill_chain_phases", [])]:
            probs.append(f"step {m['step']}: {m['technique']} isn't under {m['tactic']}")
    check(f"ATT&CK mapping: IDs and tactics valid in Enterprise ATT&CK v{version}", not probs, "; ".join(probs))
else:
    warn("ATT&CK mapping: IDs not checked", f"no ATT&CK data at {a.attack} (see the P3-V9 README)")

# --- controls
C = rows("controls.csv") or []
check("controls: at least one preventive control per high risk (score ≥ 15)",
      all(any(r["id"] in c["risks"].split(";") and c["type"] == "preventive" for c in C) for r in R if int(r["L"]) * int(r["I"]) >= 15),
      "no preventive control for: " + ", ".join(r["id"] for r in R if int(r["L"]) * int(r["I"]) >= 15 and not any(r["id"] in c["risks"].split(";") and c["type"] == "preventive" for c in C)))
orphan = [c["id"] for c in C if any(t not in techs for t in c["techniques"].split(";") if t)]
check("controls: every technique they cite is in the mapping", C and not orphan, f"controls citing unmapped techniques: {orphan}")
check("controls: each has an owner, a status and a way to verify it", C and all(c.get("owner") and c.get("status") and c.get("verification") for c in C),
      "incomplete: " + ", ".join(c["id"] for c in C if not (c.get("owner") and c.get("status") and c.get("verification"))))

# --- telemetry
Tm = rows("telemetry.csv") or []
covered = {t["technique"] for t in Tm}
check("telemetry: every mapped technique has a requirement (or an explicit decision not to monitor)", Tm and techs <= covered,
      "no telemetry row for: " + ", ".join(sorted(techs - covered)))
types = {"authentication", "process", "file", "network", "email", "other"}
check("telemetry: evidence type, source, fields, retention and availability stated",
      Tm and all(t["evidence_type"] in types and t["source"] and t["key_fields"] and t["retention"] and t["available_today"] in ("yes", "no", "partial") for t in Tm),
      "incomplete rows: " + ", ".join(t["technique"] for t in Tm if not (t["evidence_type"] in types and t["source"] and t["key_fields"] and t["retention"])))

# --- detection value
dv = open(P("detection-value.md"), encoding="utf-8").read() if os.path.exists(P("detection-value.md")) else ""
opps = re.split(r"^## D\d", dv, flags=re.M)[1:]
check("detection value: at least two prioritized opportunities (## D1, ## D2)", len(opps) >= 2, f"found {len(opps)}")
qs = ["threat", "asset", "evidence it works", "cost", "faster or better|act sooner|decision", "remains undetected"]
gaps = [f"D{i + 1}: {q.split('|')[0]}" for i, o in enumerate(opps) for q in qs if not re.search(q, o, re.I)]
check("detection value: all six questions answered for each opportunity", opps and not gaps, "missing: " + ", ".join(gaps))
check("detection value: numbers labeled measured / assumed / estimated", all(k in dv for k in ("[measured]", "[assumed]", "[estimated]")), "use the three labels")
if re.search(r"(sav\w*|worth)\s+\$[\d,]+\s+(per|each|every)\s+alert|per[- ]alert\s+saving", dv, re.I):
    check("detection value: no savings assigned per alert", False, "don't assign financial savings to each alert")

# --- hygiene: real-looking identifiers
txt = "".join(open(P(f), encoding="utf-8", errors="replace").read() for f in os.listdir(a.pkg) if f.endswith((".csv", ".md", ".mmd", ".txt")))
emails = [e for e in re.findall(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", txt) if not re.search(r"(^|\.)(example(\.\w+)?|test|invalid|localhost)$", e)]
ips = [ip for ip in re.findall(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", txt)
       if not re.match(r"(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)", ip)]
check("hygiene: only reserved example domains and private/documentation IPs", not emails and not ips, f"check: {sorted(set(emails))} {sorted(set(ips))}")

print(f"\n{sum(results)}/{len(results)} checks passed. Structure checked; quality is for the reviewer.")
sys.exit(0 if all(results) else 1)
