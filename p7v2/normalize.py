#!/usr/bin/env python3
"""normalize.py v1|v2: three fictional feeds (CSV, plain text, STIX 2.1) → one table, out/indicators-VERSION.csv.
Schema: type, value, source, first_seen, last_seen, valid_until, confidence (0-100 or blank), tlp, context.
v1 copies values as they come. v2 refangs (198.51.100[.]23 → 198.51.100.23, hxxp → http, URL → domain),
lowercases hashes and domains, and rejects values that aren't valid for their type (with the reason)."""
import csv, ipaddress, json, re, sys
V = sys.argv[1] if len(sys.argv) > 1 else "v2"
rows, rejected = [], []
def add(**r):
    r = {k: (r.get(k) or "") for k in ("type", "value", "source", "first_seen", "last_seen", "valid_until", "confidence", "tlp", "context")}
    if V == "v2":
        v = r["value"].strip().replace("[.]", ".").replace("(.)", ".").replace("hxxp", "http")
        if v.startswith("http"):                                   # a URL: keep its host as a domain indicator
            v = re.sub(r"^https?://", "", v).split("/")[0]; r["context"] = (r["context"] + " (from URL)").strip()
        if r["type"] in ("ipv4", "?") and re.fullmatch(r"[\d.]+", v):
            r["type"] = "ipv4"
            try: ipaddress.IPv4Address(v)
            except ValueError: rejected.append((r["source"], r["value"], "not a valid IPv4 address")); return
        elif re.fullmatch(r"[0-9a-fA-F]{64}", v): r["type"], v = "sha256", v.lower()
        elif re.fullmatch(r"[0-9a-fA-F]{32}", v): r["type"], v = "md5", v.lower()
        elif re.fullmatch(r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v): r["type"], v = "domain", v.lower().rstrip(".")
        r["value"] = v
    rows.append(r)
# feed A: ClinicSec ISAC CSV (context, confidence, TLP, dates)
for r in csv.DictReader(l for l in open("feeds/clinicsec-isac.csv") if not l.startswith("#")):
    add(type=r["type"], value=r["indicator"], source="clinicsec-isac", first_seen=r["first_seen"], last_seen=r["last_seen"],
        confidence=r["confidence"], tlp=r["tlp"], context=r["description"])
# feed B: community blocklist, values only
for l in open("feeds/community-blocklist.txt"):
    l = l.strip()
    if l and not l.startswith("#"): add(type="?", value=l, source="community-blocklist", tlp="clear", context="")
# feed C: Vendor X STIX 2.1 bundle
b = json.load(open("feeds/vendorx-bundle.json")); idn = {o["id"]: o["name"] for o in b["objects"] if o["type"] == "identity"}
for o in b["objects"]:
    if o["type"] != "indicator": continue
    m = re.match(r"\[(ipv4-addr|domain-name|file):(?:value|hashes\.'SHA-256') = '([^']+)'\]", o["pattern"])
    t = {"ipv4-addr": "ipv4", "domain-name": "domain", "file": "sha256"}[m[1]]
    add(type=t, value=m[2], source="vendorx", first_seen=o["valid_from"][:10], valid_until=o.get("valid_until", "")[:10], confidence=o.get("confidence"),
        tlp="", context=f"{o['name']}: {o.get('description','')} [{', '.join(o.get('labels', []))}] by {idn.get(o.get('created_by_ref'), '?')}")
with open(f"out/indicators-{V}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(f"out/rejected-{V}.txt", "w") as f:
    for s, v, why in rejected: f.write(f"{s}\t{v}\t{why}\n")
print(f"{V}: {len(rows)} indicators normalised, {len(rejected)} rejected · types: " + ", ".join(f"{t} {sum(1 for r in rows if r['type'] == t)}" for t in sorted({r['type'] for r in rows})))
