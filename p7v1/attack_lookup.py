#!/usr/bin/env python3
"""attack_lookup.py TECHNIQUE_ID [enterprise-attack.json]: tactics, platforms, how many groups/campaigns/software use it,
and the log sources its detection analytics name. Reads MITRE's ATT&CK STIX bundle (v18+ has detection strategies and analytics).
Get the data: https://github.com/mitre-attack/attack-stix-data (enterprise-attack/enterprise-attack.json)."""
import json, sys
tid = sys.argv[1]; d = json.load(open(sys.argv[2] if len(sys.argv) > 2 else "data/enterprise-attack.json"))
O = {o["id"]: o for o in d["objects"]}
ver = next((o.get("x_mitre_version") for o in d["objects"] if o["type"] == "x-mitre-collection"), "?")
ap = [o for o in d["objects"] if o["type"] == "attack-pattern" and any(r.get("external_id") == tid for r in o.get("external_references", []))]
if not ap: sys.exit(f"{tid}: not found")
ap = ap[0]
print(f"ATT&CK Enterprise v{ver} · {tid} {ap['name']}" + ("  ** REVOKED **" if ap.get("revoked") else "") + ("  ** DEPRECATED **" if ap.get("x_mitre_deprecated") else ""))
print("tactics:  " + ", ".join(k["phase_name"] for k in ap.get("kill_chain_phases", [])))
print("platforms:" + " " + ", ".join(ap.get("x_mitre_platforms", [])))
rels = [r for r in d["objects"] if r["type"] == "relationship" and r.get("target_ref") == ap["id"]]
users = [O[r["source_ref"]] for r in rels if r["relationship_type"] == "uses" and r["source_ref"] in O]
print(f"used by:  {len(users)} ({', '.join(sorted(set(u['type'] for u in users)))})")
for r in rels:
    if r["relationship_type"] != "detects": continue
    s = O[r["source_ref"]]; sid = next((x.get("external_id") for x in s.get("external_references", []) if x.get("external_id")), "")
    print(f"detection strategy {sid}: {s.get('name')}")
    for aref in s.get("x_mitre_analytic_refs", []):
        a = O[aref]; aid = next((x.get("external_id") for x in a.get("external_references", []) if x.get("external_id")), "")
        print(f"  analytic {aid} ({', '.join(a.get('x_mitre_platforms', []))})")
        for lr in a.get("x_mitre_log_source_references", []):
            print(f"    {O.get(lr.get('x_mitre_data_component_ref'), {}).get('name', '?'):22} {lr.get('name')} · {lr.get('channel')}")
