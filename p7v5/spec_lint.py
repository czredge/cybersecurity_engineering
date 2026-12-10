#!/usr/bin/env python3
"""spec_lint.py SPEC.yaml: check a detection specification against (1) the required detection record and (2) the real environment:
ATT&CK version, assets, the Stage 5 collection plan, schema mapping, audit rules, and pipeline filters. Logic isn't checked: it doesn't exist yet."""
import csv, datetime as dt, glob, re, sys, yaml
sys.path.insert(0, "."); from attack_map import load
S = yaml.safe_load(open(sys.argv[1])); E = "env/"; R = []
CR = S.get("change_requests", [])
def check(name, ok, detail="", cr_for=None):
    cr = [c for c in CR if cr_for and c.get("for") == cr_for and c.get("owner") and c.get("due")] if not ok else []
    tag = "PASS" if ok else ("OPEN" if cr else "FAIL")
    R.append(tag); print(f"{tag}  {name}" + ("" if ok or not detail else f"\n      {detail}") + (f"\n      -> {cr[0]['id']} ({cr[0]['owner']}, due {cr[0]['due']}): {cr[0]['request'][:90]}" if cr else ""))
RECORD = ["purpose", "hypothesis", "threat_scenario", "protected_assets", "attack", "required_telemetry", "logic_outline", "assumptions", "tests",
          "false_positives_and_exclusions", "blind_spots", "severity", "severity_rationale", "investigation", "owner", "version", "review_date", "maintenance_triggers", "cost"]
miss = [k for k in RECORD if not S.get(k)]
check("record: every field of the required detection record is filled", not miss, f"missing: {miss}")
v, _, _, T, rb = load(E + "data/enterprise-attack.json")
bad = [a["id"] for a in S["attack"] if a["id"] not in T or T[a["id"]].get("revoked")]
check(f"ATT&CK: techniques valid in v{v}, each with a rationale", not bad and all(a.get("rationale") for a in S["attack"]), f"invalid/revoked: {bad}")
hosts = {r["host_name"] for r in csv.DictReader(open(E + "assets.csv"))}
check("assets: every protected asset is in the asset inventory", set(S["protected_assets"]) <= hosts, f"unknown: {set(S['protected_assets']) - hosts}")
plan = list(csv.DictReader(open(E + "collection-plan.csv"))); mapping = list(csv.DictReader(open(E + "schema-mapping.csv")))
rules = open(E + "audit-rules-start.sh").read(); filt = open(E + "agent-filter-v2.yaml").read()
for rt in S["required_telemetry"]:
    src = rt["source"]
    check(f"telemetry: {src} is a collected source in the Stage 5 plan", any(src in p["source"] for p in plan), "not in collection-plan.csv")
    mapped = {m["ecs_field"] for m in mapping if m["source"] == src}
    import json   # v2: what the parser really emits (golden samples) counts too; v1 trusted the mapping document alone
    mapped |= {k for l in open(E + "golden.jsonl") for k in json.loads(l).get("expect", {}) if json.loads(l).get("source") == src}
    check(f"telemetry: {src} provides every required field (mapping or parser output)", set(rt["fields"]) <= mapped, f"not provided: {sorted(set(rt['fields']) - mapped)}")
    doc = {m["ecs_field"] for m in mapping if m["source"] == src}
    check(f"telemetry: the schema mapping documents every required field", set(rt["fields"]) <= doc, f"undocumented: {sorted(set(rt['fields']) - doc)}", "schema documentation")
    unwatched = [p for p in rt.get("paths", []) if p not in rules]
    check(f"telemetry: the audit rules actually watch every required path", not unwatched, f"no audit rule for: {unwatched}", "required paths")
cron_drop = re.search(r"cron", filt) and re.search(r"USER_\(START\|END\)", filt)
needs_exec = any("execution" in x or "cron PAM" in x for x in S["investigation"] + S["tests"]["positive"]) or any("cron PAM" in str(i) for i in S["investigation"])
check("filters: no adopted filter drops evidence this detection or its investigation needs", not (cron_drop and needs_exec),
      "agent-filter-v2.yaml drops USER_START/USER_END records for cron (Stage 5 filter F2): the job's execution evidence", "filter")
eb = S.get("expected_benign", {})
check("expected benign behaviour measured, with evidence", eb.get("measured") and glob.glob(eb.get("evidence", "-")), "need measured + an evidence file")
check("tests: ≥ 3 positive procedures and ≥ 2 negative cases planned", len(S["tests"]["positive"]) >= 3 and len(S["tests"]["negative"]) >= 2)
rd = dt.date.fromisoformat(str(S["review_date"])); today = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else dt.date.today()
check("maintenance: review date in the next 12 months; triggers listed", today < rd <= today + dt.timedelta(days=365) and len(S["maintenance_triggers"]) >= 2, f"review {rd}")
print(f"\n{R.count('PASS')}/{len(R)} pass · {R.count('OPEN')} open (change request) · {R.count('FAIL')} fail · {S['id']} v{S['version']}")
print("verdict: " + ("ready for logic" if R.count("PASS") == len(R) else "not ready: blocked by open change requests" if not R.count("FAIL") else "not ready: fix the spec"))
