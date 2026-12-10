"""check_enrich.py ENRICH_MODULE (LAB ONLY): validate the enrichment stage.
1) user-agent classes against labelled samples (correct / unknown / WRONG)  2) coverage per enrichment
3) triage cards before/after  4) ingest-time vs query-time identity"""
import collections, csv, importlib, json, sys
E = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "enrich")
ev = [json.loads(l) for l in open("normalized.jsonl")]
ingest = E.load_identities("identities-2026-11-01.csv"); now = E.load_identities("identities-2026-11-03.csv")
out = [E.enrich(e, ingest) for e in ev]

print("1. user-agent classes vs labelled samples")
s = collections.Counter()
for r in csv.DictReader(open("ua_labels.csv")):
    got = E.ua_class(r["user_agent"]); v = "correct" if got == r["expected"] else ("unknown" if got == "unknown" else "WRONG")
    s[v] += 1; print(f"  {v:<8} {r['user_agent'][:52]:<53} expected {r['expected']:<9} got {got}")
print(f"  {s['correct']} correct · {s['unknown']} unknown (uncertain, acceptable) · {s['WRONG']} WRONG (confident and false)")

print("\n2. coverage per enrichment")
c = collections.defaultdict(collections.Counter)
for e in out:
    for k, v in e["_enrichment"].items(): c[k][v] += 1
for k in ("host_asset", "source_asset", "identity", "threat_intel", "threat_intel_expired"):
    print(f"  {k:<22}" + " · ".join(f"{v}: {n}" for v, n in c[k].most_common()))
unk = collections.Counter(e.get("source.ip") for e in out if e["_enrichment"].get("source_asset") == "no match")
print(f"  internal addresses not in the inventory: {dict(unk)}")

print("\n3. triage cards")
def card(title, e, keys):
    print(f"  -- {title}")
    for k in keys:
        if k in e: print(f"     {k:<38}{json.dumps(e[k]) if not isinstance(e[k], str) else e[k]}")
pick = lambda f: next(i for i, e in enumerate(ev) if f(e))
i = pick(lambda e: e.get("event.action") == "login_success" and e.get("user.name") == "alice")
base = ["@timestamp", "event.action", "user.name", "source.ip", "host.name"]
card("BEFORE: portal login_success (normalized only)", ev[i], base)
card("AFTER", out[i], base + ["labmap.original_ip", "examplevet.source_asset.zone", "examplevet.asset.criticality", "user.full_name", "user.group.name",
                             "examplevet.identity.privileged", "examplevet.identity.status", "threat.enrichments"])
j = pick(lambda e: e.get("event.category") == ["authentication"] and e.get("user.name") == "vetadmin")
card("AFTER: SSH login to vetsrv01", out[j], base + ["examplevet.source_asset.name", "examplevet.asset.criticality", "user.roles", "examplevet.identity.privileged"])
k = pick(lambda e: "exfil.example" in e.get("dns.question.name", ""))
card("AFTER: DNS query", out[k], ["@timestamp", "dns.question.name", "host.name", "threat.enrichments"])
m = pick(lambda e: e.get("dns.question.name") == "booking.examplevet.example")
card("AFTER: DNS query for our own booking site", out[m], ["dns.question.name", "threat.enrichments", "examplevet.ti.suppressed_expired"])

print("\n4. identity: at ingest vs at query time (alice)")
a_ing = out[i]; a_now = E.enrich(ev[i], now)
print(f"  enriched at ingest (2026-11-01 snapshot):  examplevet.identity.status = {a_ing['examplevet.identity.status']}")
print(f"  enriched at query  (2026-11-03 snapshot):  examplevet.identity.status = {a_now['examplevet.identity.status']}")
with open("enriched.jsonl", "w") as f:
    for e in out: f.write(json.dumps(e) + "\n")
