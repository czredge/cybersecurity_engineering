#!/usr/bin/env python3
"""check_package.py: check a Stage 7 project package (3-5 tested detections, indicator- and behaviour-based) for
completeness, consistency and evidence.

  python3 check_package.py PACKAGE_DIR [--today YYYY-MM-DD] [--attack attack-ids-v20.tsv]

It checks structure, the required detection record, cross-references and that evidence says what the records claim.
It doesn't judge whether a detection is good: that is for the reviewer."""
import argparse, datetime as dt, glob, ipaddress, os, re, sys
import yaml
p = argparse.ArgumentParser(); p.add_argument("pkg"); p.add_argument("--today", default=dt.date.today().isoformat())
p.add_argument("--attack", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack-ids-v20.tsv"))
a = p.parse_args(); TODAY = dt.date.fromisoformat(a.today); P = lambda f: os.path.join(a.pkg, f)
results = []
def check(name, ok, detail=""):
    ok = bool(ok); results.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))
def read(f):
    try: return open(P(f), encoding="utf-8").read()
    except (FileNotFoundError, IsADirectoryError): return ""

need = ["scope.md", "detections/", "tests/", "evidence/", "comparison.md", "coverage.md", "value.md", "ai-use.md"]
missing = [f for f in need if not os.path.exists(P(f))]
check("all deliverables present", not missing, "missing: " + ", ".join(missing))

recs = {}
for f in sorted(glob.glob(P("detections/*.yaml"))):
    try: d = yaml.safe_load(open(f, encoding="utf-8")) or {}
    except Exception as e: d = {"_error": str(e)}
    recs[d.get("id") or os.path.basename(f)] = d
check("3 to 5 detection records, all valid YAML", 3 <= len(recs) <= 5 and not any("_error" in d for d in recs.values()),
      f"{len(recs)} records; invalid: {[k for k, d in recs.items() if '_error' in d]}")
types = {str(d.get("type", "")).lower() for d in recs.values()}
check("at least one indicator-based and one behaviour-based detection", {"indicator", "behaviour"} <= types or {"indicator", "behavior"} <= types,
      f"types found: {sorted(types)}")

REQ = ["purpose", "scenario", "protected_assets", "attack", "telemetry", "logic", "assumptions", "tests", "false_positives",
       "exclusions", "blind_spots", "severity", "severity_rationale", "investigation", "owner", "version", "review_date",
       "maintenance_triggers", "cost", "usefulness"]
EMPTY_OK = {"exclusions"}                       # an empty list is a valid answer ("none"), but the field must be there
gaps = {k: [f for f in REQ if f not in d or (f not in EMPTY_OK and d.get(f) in (None, "", [], {}))] for k, d in recs.items()}
check("required detection record: every field present and filled", not any(gaps.values()), "; ".join(f"{k}: {v}" for k, v in gaps.items() if v))

ids, revoked = {}, {}
for l in open(a.attack, encoding="utf-8"):
    if l.startswith("#") or not l.strip(): continue
    t, name, rb = (l.rstrip("\n").split("\t") + ["", ""])[:3]
    if rb: revoked[t] = rb
    else: ids[t] = name
bad = []
for k, d in recs.items():
    for t in d.get("attack") or []:
        tid = t.get("id") if isinstance(t, dict) else t
        if tid in revoked: bad.append(f"{k}: {tid} revoked → {revoked[tid]}")
        elif tid not in ids: bad.append(f"{k}: {tid} not in ATT&CK v20")
        elif not (isinstance(t, dict) and t.get("rationale")): bad.append(f"{k}: {tid} has no rationale")
check("ATT&CK: every technique valid in v20, not revoked, with a rationale", not bad, "; ".join(bad))

tb = []
for k, d in recs.items():
    tests = d.get("tests") or {}
    for side in ("positive", "negative"):
        ts = tests.get(side) or []
        if not ts: tb.append(f"{k}: no {side} test")
        for t in ts:
            if not (t.get("id") and t.get("result") and t.get("evidence")): tb.append(f"{k}: {side} test {t.get('id')} lacks result or evidence")
check("tests: every detection has positive and negative tests, each with a result and evidence", not tb, "; ".join(tb))

eb = []
for k, d in recs.items():
    for side in ("positive", "negative"):
        for t in (d.get("tests") or {}).get(side) or []:
            ev = t.get("evidence")
            if not ev: continue
            txt = read(ev)
            if not txt: eb.append(f"{k} {t.get('id')}: {ev} missing")
            elif not re.search(r"(?<![\w-])" + re.escape(str(t.get("id"))) + r"(?![\w])", txt): eb.append(f"{k} {t.get('id')}: not mentioned in {ev}")
check("evidence: every cited file exists and mentions the test it supports", not eb, "; ".join(eb))

ub = []
for k, d in recs.items():
    for side in ("positive", "negative"):
        for t in (d.get("tests") or {}).get(side) or []:
            r = str(t.get("result", "")).lower()
            if r.startswith("pass"): continue
            if not re.search(r"\(.{6,}\)", r): ub.append(f"{k} {t.get('id')}: '{t.get('result')}' has no explanation")
            if "blind spot" in r and not d.get("blind_spots"): ub.append(f"{k} {t.get('id')}: blind spot not listed in blind_spots")
check("results: every non-pass result is explained (accepted, blind spot or unknown, with a reason)", not ub, "; ".join(ub))

fb = []
for k, d in recs.items():
    tel = d.get("telemetry") or {}
    if not re.search(r"\d+\s*(s|sec|min|h|seconds|minutes)\b", str(tel.get("freshness", ""))): fb.append(f"{k}: freshness has no value")
    if not tel.get("health_check"): fb.append(f"{k}: no health_check")
    if not tel.get("fields"): fb.append(f"{k}: no fields")
check("telemetry: sources, fields, freshness with a value, and a health check named", not fb, "; ".join(fb))

mb = []
for k, d in recs.items():
    try:
        rd = d.get("review_date"); rd = rd if isinstance(rd, dt.date) else dt.date.fromisoformat(str(rd))
        if not (TODAY < rd <= TODAY + dt.timedelta(days=366)): mb.append(f"{k}: review_date {rd} not within the next 12 months")
    except Exception: mb.append(f"{k}: review_date missing or invalid")
    if not d.get("owner") or not d.get("version"): mb.append(f"{k}: owner or version missing")
check("maintenance: owner, version, review date in the next 12 months, triggers", not mb, "; ".join(mb))

LAB = re.compile(r"\[(measured|estimated|assumed|assumption|estimate)\b[^\]]*\]", re.I)
cb = [f"{k}: {x[:50]}" for k, d in recs.items() for f in ("cost", "usefulness") for x in (d.get(f) or []) if re.search(r"\d", str(x)) and not LAB.search(str(x))]
check("cost and usefulness: every number labelled [measured], [estimated] or [assumed]", not cb, "; ".join(cb))

sb = [k for k, d in recs.items() if not d.get("severity_rationale") or len(d.get("investigation") or []) < 2 or not d.get("blind_spots")]
check("severity rationale, ≥ 2 investigation steps and ≥ 1 blind spot per detection", not sb, f"incomplete: {sb}")

cm = read("comparison.md")
secs = re.split(r"^##\s+", cm, flags=re.M)
ind = next((s for s in secs if re.match(r"indicator", s, re.I)), ""); beh = next((s for s in secs if re.match(r"behaviou?r", s, re.I)), "")
ok_s = all(re.search(r"strength", s, re.I) and re.search(r"limitation", s, re.I) for s in (ind, beh)) and ind and beh
check("comparison: indicator and behaviour sections, each with strengths and limitations", ok_s)
cited = [c for c in re.findall(r"`((?:tests|evidence)/[^`]+)`", cm) if os.path.isfile(P(c))]
ctext = "\n".join(read(c) for c in cited)
def missed_cases(sec):
    # v2: without a limitations part there is nothing to ground. v1 took the whole section when "limitation" was missing,
    #     found case IDs in the strengths, and passed a draft that had no indicator limitations at all.
    parts = re.split(r"limitation", sec, flags=re.I)
    if len(parts) < 2: return []
    lim = parts[-1]
    return [c for c in re.findall(r"\b([A-Z]\d{1,2})\b", lim) if re.search(r"^\s*" + c + r"\b", ctext, re.M)]
check("comparison: grounded in a run: each type's limitations cite a case it missed, found in a cited test output",
      cited and missed_cases(ind) and missed_cases(beh), f"cited outputs: {cited}; indicator cases: {missed_cases(ind)}; behaviour cases: {missed_cases(beh)}")

cv = read("coverage.md")
nc = [k for k in recs if not re.search(re.escape(k) + r"[^\n]*\b(ACTIVE|DEGRADED|BLIND|NOT BUILT)\b", cv)]
nt = sorted({(t.get("id") if isinstance(t, dict) else t) for d in recs.values() for t in d.get("attack") or []} - set(re.findall(r"T\d{4}(?:\.\d{3})?", cv)))
check("coverage: every detection has a status, every mapped technique is in the coverage table", not nc and not nt, f"no status: {nc}; techniques missing: {nt}")

vm = read("value.md")
check("value: measured numbers, and observed usefulness stated", len(re.findall(r"\[measured", vm)) >= 2 and re.search(r"true positive|usefulness", vm, re.I))

ai = [l for l in read("ai-use.md").splitlines() if l.startswith("|") and not re.match(r"\|\s*-", l) and "Component" not in l]
check("AI use: each AI-assisted component lists validation and what it got wrong", ai and all(len([c for c in l.split("|")[1:-1] if c.strip()]) >= 3 for l in ai),
      f"{len(ai)} rows; incomplete: {[l[:40] for l in ai if len([c for c in l.split('|')[1:-1] if c.strip()]) < 3]}")

files = [f for f in glob.glob(P("**/*"), recursive=True) if os.path.isfile(f) and not f.endswith((".png", ".zip"))]
dom_bad, ip_bad, sec_bad = set(), set(), set()
OKDOM = re.compile(r"(\.example|example\.(com|net|org)|\.test|\.invalid|\.localhost|attack\.mitre\.org|github\.com)$")
for f in files:
    s = open(f, encoding="utf-8", errors="ignore").read()
    for dmn in re.findall(r"\b((?:[a-z0-9-]+\.)+(?:com|net|org|io|example|test|invalid|localhost|ru|cn|info|biz))\b", s):
        if not OKDOM.search(dmn) and not re.search(r"\.(py|md|txt|csv|yaml|json|sh|tsv)$", dmn): dom_bad.add(dmn)
    for ip in re.findall(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", s):
        try: x = ipaddress.ip_address(ip)
        except ValueError: continue
        doc = any(x in ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24"))
        if not (x.is_private or x.is_loopback or doc or x.is_unspecified): ip_bad.add(ip)
    if re.search(r"(password|passwd|secret|api[_-]?key)\s*[:=]\s*\S{4,}|-----BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}", s, re.I): sec_bad.add(os.path.relpath(f, a.pkg))
check("hygiene: only reserved example domains and private/documentation IPs", not dom_bad and not ip_bad, f"domains: {sorted(dom_bad)[:5]} IPs: {sorted(ip_bad)[:5]}")
check("hygiene: no secrets", not sec_bad, f"in: {sorted(sec_bad)}")

print(f"\n{sum(results)}/{len(results)} checks passed. Structure and evidence checked; quality is for the reviewer.")
sys.exit(0 if all(results) else 1)
