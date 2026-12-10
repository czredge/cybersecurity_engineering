#!/usr/bin/env python3
"""attack_map.py: check a scenario's ATT&CK mapping against the official Enterprise ATT&CK data.

  python3 attack_map.py mapping.csv [data/enterprise-attack.json]

mapping.csv columns: step, procedure, technique, tactic, evidence
  procedure = what this attacker did, specifically; technique = ATT&CK ID; tactic = the tactic you claim;
  evidence  = observed | assumed | unknown

Data: https://github.com/mitre-attack/attack-stix-data (enterprise-attack/enterprise-attack.json).
A mapping documents a relationship. It doesn't prove a detection works, or that coverage is complete.
"""
import csv
import json
import sys


def load(path):
    objs = json.load(open(path, encoding="utf-8"))["objects"]
    by_ref = {o["id"]: o for o in objs}
    ext = lambda o: next((e["external_id"] for e in o.get("external_references", []) if e.get("source_name") == "mitre-attack"), None)
    version = next(o.get("x_mitre_version") for o in objs if o["type"] == "x-mitre-collection")
    tactics = {o["x_mitre_shortname"]: o["name"] for o in objs if o["type"] == "x-mitre-tactic"}
    order = [by_ref[r]["x_mitre_shortname"] for r in next(o for o in objs if o["type"] == "x-mitre-matrix")["tactic_refs"]]
    techs = {}
    for o in objs:
        if o["type"] == "attack-pattern" and ext(o):
            techs[ext(o)] = o
    revoked_by = {}
    for o in objs:
        if o["type"] == "relationship" and o["relationship_type"] == "revoked-by":
            s, t = by_ref.get(o["source_ref"]), by_ref.get(o["target_ref"])
            if s and t:
                revoked_by[ext(s)] = ext(t)
    return version, tactics, order, techs, revoked_by


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    version, tactics, order, techs, revoked_by = load(sys.argv[2] if len(sys.argv) > 2 else "data/enterprise-attack.json")
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    print(f"Enterprise ATT&CK v{version}\n")
    problems, mapped = 0, []
    for r in rows:
        tid, claimed = r["technique"].strip(), r["tactic"].strip()
        t = techs.get(tid)
        if not t:
            print(f"UNKNOWN    step {r['step']}: {tid} isn't an ATT&CK technique ID")
            problems += 1
            continue
        if t.get("revoked"):
            new = revoked_by.get(tid)
            print(f"REVOKED    step {r['step']}: {tid} {t['name']} was replaced by {new} {techs[new]['name'] if new in techs else ''}")
            problems += 1
            continue
        phases = [tactics[p["phase_name"]] for p in t.get("kill_chain_phases", [])]
        if claimed not in phases:
            print(f"TACTIC     step {r['step']}: {tid} {t['name']} is under {' / '.join(phases)}, not {claimed}")
            problems += 1
            continue
        mapped.append((order.index(next(k for k, v in tactics.items() if v == claimed)), r, t))
    if problems:
        print()
    print(f"{'tactic':<20} {'technique':<42} {'evidence':<9} procedure")
    for _, r, t in sorted(mapped, key=lambda x: (x[0], x[1]["step"])):
        print(f"{r['tactic']:<20} {r['technique'] + ' ' + t['name']:<42} {r['evidence']:<9} {r['procedure']}")
    print(f"\n{len(mapped)} mapped, {problems} problem(s). Mapped ≠ detected: check evidence and test detections separately.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
