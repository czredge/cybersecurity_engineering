"""enrich.py: add asset, identity and threat-intel context to normalized ECS events (LAB ONLY, fictional context data).
Lookups never guess: no match is recorded as no match, and an internal address missing from the inventory is 'unknown device'."""
import csv, ipaddress, json, sys
from datetime import datetime
L = "/home/student/labs/cybersecurity_engineering/p5v5"
rows = lambda f: list(csv.DictReader(open(f"{L}/{f}")))
LAB = {r["lab_ip"]: r for r in rows("lab_addresses.csv")}
ASSET_IP = {r["ip"]: r for r in rows("assets.csv") if r["ip"]}
ASSET_HOST = {r["host_name"]: r for r in rows("assets.csv")}
TI = rows("threat-intel.csv")
INTERNAL = ipaddress.ip_network("10.0.0.0/8")

def ua_class(ua):
    """User-agent class (rules drafted by an AI assistant; validated against labelled samples in check_enrich.py)."""
    if not ua: return None
    for prefix, cls in (("python-requests/", "script"), ("curl/", "cli-tool"), ("Boto3/", "sdk"), ("Mozilla/5.0", "browser")):
        if ua.startswith(prefix): return cls
    return "unknown"                                    # uncertain → say so, don't guess

def ti_match(e, when):
    hits, suppressed = [], []
    cands = [("source.ip", e.get("source.ip"), "ipv4-addr")]
    q = e.get("dns.question.name")
    if q:
        parts = q.split(".")
        cands += [("dns.question.name", ".".join(parts[i:]), "domain-name") for i in range(len(parts) - 1)]   # the name and its parents
    for field, val, typ in cands:
        for ind in TI:
            if val and ind["type"] == typ and ind["indicator"] == val:
                if when[:10] > ind["expires"]: suppressed.append(ind["indicator"]); continue
                hits.append({"matched": {"field": field, "atomic": val, "type": "indicator_match_rule"},
                             "indicator": {"type": typ, "description": ind["description"], "confidence": ind["confidence"].capitalize(),
                                           "provider": ind["provider"], "first_seen": ind["first_seen"] + "T00:00:00.000Z",
                                           "last_seen": ind["last_seen"] + "T00:00:00.000Z"}})
    return hits, suppressed

def enrich(e, identities):
    e = dict(e); st = {}
    # 0. lab only: loopback stand-ins → the addresses they play
    ip = e.get("source.ip")
    if ip in LAB and LAB[ip]["stands_for"] != ip:
        e["labmap.original_ip"] = ip; e["source.ip"] = ip = LAB[ip]["stands_for"]; e.setdefault("tags", []).append("lab_address_mapped")
    # 1. assets: where the event came from, and the host that reported it
    if ip and ip != "127.0.0.1":
        a = ASSET_IP.get(ip)
        if a: e.update({"examplevet.source_asset.name": a["host_name"], "examplevet.source_asset.type": a["asset_type"],
                        "examplevet.source_asset.criticality": a["criticality"], "examplevet.source_asset.zone": a["zone"]}); st["source_asset"] = "match"
        elif ipaddress.ip_address(ip) in INTERNAL: e["examplevet.source_asset.name"] = "unknown device (internal, not in inventory)"; st["source_asset"] = "no match"
        else: e["examplevet.source_asset.zone"] = "external"; st["source_asset"] = "external"
    h = ASSET_HOST.get(e.get("host.name"))
    if h: e.update({"host.type": h["asset_type"], "examplevet.asset.criticality": h["criticality"], "examplevet.asset.owner": h["owner"],
                    "examplevet.asset.zone": h["zone"]}); st["host_asset"] = "match"
    else: st["host_asset"] = "no match"
    # 2. identity
    u = e.get("user.name")
    if u:
        p = identities.get(u)
        if p: e.update({"user.full_name": p["full_name"], "user.group.name": p["department"], "user.roles": [p["roles"]],
                        "examplevet.identity.privileged": p["privileged"], "examplevet.identity.status": p["status"]}); st["identity"] = "match"
        else: e["examplevet.identity.status"] = "unknown user"; st["identity"] = "no match"
    # 3. threat intel
    hits, sup = ti_match(e, e.get("@timestamp", ""))
    if hits: e["threat.enrichments"] = hits; st["threat_intel"] = "match"
    if sup: e["examplevet.ti.suppressed_expired"] = sup; st["threat_intel_expired"] = "suppressed"
    # 4. user agent class
    c = ua_class(e.get("user_agent.original"))
    if c: e["examplevet.user_agent.class"] = c
    # 5. related.* for pivoting
    e["related.ip"] = sorted({x for x in [e.get("source.ip")] if x}); e["related.user"] = sorted({x for x in [u] if x})
    e["_enrichment"] = st
    return e

def load_identities(path): return {r["user"]: r for r in rows(path)}

if __name__ == "__main__":
    ids = load_identities(sys.argv[2])
    for line in open(sys.argv[1]): print(json.dumps(enrich(json.loads(line), ids)))
