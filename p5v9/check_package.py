#!/usr/bin/env python3
"""check_package.py: check a Stage 5 project package (security data pipeline) for completeness, consistency and evidence.

  python3 check_package.py PACKAGE_DIR [--attack data/enterprise-attack.json] [--ecs data/ecs_flat.yml] [--today YYYY-MM-DD]

It checks structure, cross-references and that evidence files say what the package claims. It doesn't judge quality."""
import argparse, csv, datetime as dt, glob, json, os, re, sys

p = argparse.ArgumentParser(); p.add_argument("pkg"); p.add_argument("--attack", default="data/enterprise-attack.json")
p.add_argument("--ecs", default="data/ecs_flat.yml"); p.add_argument("--today", default=dt.date.today().isoformat())
a = p.parse_args(); TODAY = dt.date.fromisoformat(a.today)
P = lambda f: os.path.join(a.pkg, f)
results = []
def check(name, ok, detail=""):
    ok = bool(ok); results.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))
def warn(name, detail): print(f"WARN  {name}\n      {detail}")
def rows(f):
    try: return list(csv.DictReader(open(P(f), encoding="utf-8")))
    except FileNotFoundError: return []
def read(f):
    try: return open(P(f), encoding="utf-8").read()
    except FileNotFoundError: return ""
split = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]

need = ["scope.md", "collection-plan.csv", "pipeline/", "schema-mapping.csv", "samples/", "quality.csv", "recovery.md", "storage.md", "cost.md", "ai-use.md", "decisions.md", "evidence/"]
missing = [f for f in need if not os.path.exists(P(f))]
check("all deliverables present", not missing, "missing: " + ", ".join(missing))

# --- collection plan (P5-V2)
C = rows("collection-plan.csv")
inc = [c["id"] for c in C if not all(c.get(k) for k in ("use_case", "attack", "source", "required_fields", "method", "validated", "retention_days"))]
check("collection plan: each use case has ATT&CK, source, fields, method, validation and retention", C and not inc, f"incomplete: {inc}")
nopass = [c["id"] for c in C if c.get("validated") != "PASS"]
check("collection plan: every use case validated (PASS)", C and not nopass, f"not validated: {nopass}")
noev = [f"{c['id']}:{e}" for c in C for e in split(c.get("validation_evidence")) if not os.path.exists(P(e))] + [c["id"] for c in C if not split(c.get("validation_evidence"))]
check("collection plan: validation evidence files exist", C and not noev, f"missing: {noev}")
ids = {t for c in C for t in split(c.get("attack"))}
if os.path.exists(a.attack):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from attack_map import load
    version, _, _, T, revoked_by = load(a.attack)
    tp = [f"{i} unknown" for i in sorted(ids) if i not in T] + [f"{i} revoked → {revoked_by.get(i)}" for i in sorted(ids) if i in T and T[i].get("revoked")]
    check(f"ATT&CK: technique IDs valid in Enterprise ATT&CK v{version}", ids and not tp, "; ".join(tp))
else: warn("ATT&CK: IDs not checked", f"no ATT&CK data at {a.attack}")

# --- pipeline configuration
cfg = [f for f in glob.glob(P("pipeline/*")) if os.path.isfile(f)]
refs = set(re.findall(r"pipeline/[\w.\-]+", read("scope.md") + read("recovery.md") + read("cost.md") + " ".join(c.get("config", "") for c in C)))
gone = [r for r in refs if not os.path.exists(P(r))]
check("pipeline: configuration files present, and every one the package names exists", cfg and not gone, f"named but missing: {gone or 'no config files'}")

# --- schema mapping (P5-V4)
M = rows("schema-mapping.csv")
msrc = {m["source"] for m in M}
if os.path.exists(a.ecs):
    import yaml
    ECS = yaml.safe_load(open(a.ecs))
    bad = [f"{m['source']}:{m['ecs_field']}" for m in M if not m["ecs_field"].startswith(m.get("custom_namespace") or "~") and
           (m["ecs_field"] not in ECS or ECS[m["ecs_field"]]["type"] != m["ecs_type"])]
    check("schema mapping: ECS fields exist with the stated type (custom namespaces excepted)", M and not bad, f"wrong or unknown: {bad[:6]}")
else: warn("schema mapping: ECS types not checked", f"no ECS definitions at {a.ecs}")
unmapped = [c["id"] + ":" + c["source"] for c in C if not any(s in c["source"] for s in msrc)]
check("schema mapping: every collected source in the plan has mapping rows", C and M and not unmapped, f"no mapping for: {unmapped}")

# --- samples
G = []
for f in glob.glob(P("samples/golden*.jsonl")):          # golden samples only; raw samples have no 'expect'
    for l in open(f, encoding="utf-8"):
        try: G.append(json.loads(l))
        except json.JSONDecodeError: G.append(None)
per = {}
for g in G:
    if g: per[g.get("source")] = per.get(g.get("source"), 0) + 1
few = [s for s in msrc if per.get(s, 0) < 2]
check("samples: at least 2 golden samples (samples/golden*.jsonl) per mapped source, each with expected fields", G and None not in G and all(g.get("expect") for g in G if g) and not few,
      f"sources with < 2 samples: {sorted(few)}" if few else "invalid JSON or a sample without 'expect'")
vr = read("samples/validation-result.txt")
mm = re.search(r"(\d+) of (\d+) golden samples match", vr)
check("samples: latest validation run passes every golden sample", mm and mm[1] == mm[2], f"samples/validation-result.txt: {mm.group(0) if mm else 'no result'}")

# --- quality checks and fault tests (P5-V8)
Q = rows("quality.csv")
kinds = {q.get("detects") for q in Q}
check("quality: checks for missing data AND delayed data defined, with thresholds", {"missing", "delayed"} <= kinds and all(q.get("threshold") for q in Q),
      f"detects: {sorted(k for k in kinds if k)}")
fired = []
for q in Q:
    ev = read(q.get("evidence", "")) if q.get("evidence") else ""
    fired.append((q["id"], bool(ev) and q.get("alert_text", "\x00") in ev))
nf = [i for i, ok in fired if not ok]
check("quality: every check's fault test fired (its alert text is in its evidence file)", Q and not nf, f"not shown firing: {nf}")

# --- recovery (P5-V6)
rc = read("recovery.md")
files = re.findall(r"`(evidence/[\w.\-]+)`", rc)
res = {f: re.search(r"sent (\d+) · delivered (\d+) unique · missing (\d+).*?duplicates (\d+)", read(f)) for f in files}
final = re.search(r"^Final configuration:\s*`(evidence/[\w.\-]+)`", rc, re.M)
fm = res.get(final[1]) if final else None
check("recovery: final configuration shows 0 missing and 0 duplicates in its evidence file", fm and fm[3] == "0" and fm[4] == "0",
      f"final: {final[1] if final else 'no \"Final configuration: `evidence/…`\" line'} → {fm.group(0) if fm else 'no result line'}")
check("recovery: recovery time stated [measured]", re.search(r"recovery time[^\n]*\d+\s*s[^\n]*\[measured\]", rc, re.I), "e.g. 'recovery time 27 s [measured]'")
check("recovery: an interruption WITH an agent restart was tested", re.search(r"restart", rc, re.I) and any("restart" in f for f in files), "test a restart during the outage")

# --- storage (P5-V7)
st = read("storage.md")
lt = re.search(r"last tested:\s*(\d{4}-\d\d-\d\d)", st, re.I)
check("storage: retention per stream, holds, snapshot retention, a verified restore tested in the last 12 months",
      all(re.search(k, st, re.I) for k in (r"retention", r"hold", r"snapshot", r"verified")) and lt and (TODAY - dt.date.fromisoformat(lt[1])).days <= 365,
      "need retention, holds, snapshot retention, 'verified', and 'Last tested: YYYY-MM-DD'")

# --- cost and filtering
co = read("cost.md")
check("cost: volumes labelled [measured] / [estimated] / [assumed]", all(k in co for k in ("[measured]", "[estimated]", "[assumed]")), "use all three labels")
fr = [l for l in co.splitlines() if l.startswith("| F")]
adopted_bad = [l.split("|")[1].strip() for l in fr if "adopted" in l.lower() and "FAIL" in l]
check("cost: every adopted filter keeps all required use cases", fr and not adopted_bad, f"adopted with a failing use case: {adopted_bad or 'no filter table rows (| F…)'}")

# --- AI use
ai = read("ai-use.md")
arows = [l for l in ai.splitlines() if l.startswith("|") and not re.match(r"\|\s*-", l) and "component" not in l.lower()]
check("AI use: each AI-assisted component lists validation and uncertain-output handling",
      arows and all(len([c for c in l.split("|") if c.strip()]) >= 5 for l in arows) and re.search(r"held-out|golden|labelled", ai, re.I),
      "table: component | AI role | validation | result | uncertain output")

# --- decisions
dl = read("decisions.md")
check("decisions: at least five, each with alternatives and what would change your mind",
      len(re.findall(r"^##\s", dl, re.M)) >= 5 and len(re.findall(r"alternative", dl, re.I)) >= 5 and len(re.findall(r"change (my|our) mind", dl, re.I)) >= 5)

# --- hygiene
fl = [f for f in glob.glob(P("**/*"), recursive=True) if os.path.isfile(f) and f.endswith((".csv", ".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".conf", ".py", ".html"))]
txt = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fl)
emails = [e for e in re.findall(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", txt) if not re.search(r"(^|\.)(example(\.\w+)?|test|invalid|localhost)$", e) and not re.fullmatch(r"[\d.]+", e)]
ips = [ip for ip in re.findall(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])", txt)
       if not re.match(r"(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)", ip)]
check("hygiene: only reserved example domains and private/documentation IPs", not emails and not ips, f"check: {sorted(set(emails))[:5]} {sorted(set(ips))[:5]}")
SECRET = [(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"), (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key ID"),
          (r"(?i)\b(password|passwd|secret_key|api[_-]?key|token)\b\s*[:=]\s*['\"]?(?!<|\$|\*|redacted|hidden)[^\s'\",<]{8,}", "credential assignment"),
          (r"(?im)^\s*(requirepass|masterauth|passphrase)\s+\S{8,}", "password in a config line")]
hits = [f"{os.path.relpath(f, a.pkg)}: {w}" for f in fl for rx, w in SECRET if re.search(rx, open(f, encoding="utf-8", errors="replace").read())]
check("hygiene: no secrets", not hits, "; ".join(hits[:6]))

print(f"\n{sum(results)}/{len(results)} checks passed. Structure and evidence checked; quality is for the reviewer.")
sys.exit(0 if all(results) else 1)
