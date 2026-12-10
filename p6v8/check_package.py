#!/usr/bin/env python3
"""check_package.py: check a Stage 6 project package (operating a security platform) for completeness, consistency and evidence.

  python3 check_package.py PACKAGE_DIR [--today YYYY-MM-DD]

It checks structure, cross-references, and that evidence files say what the package claims. It doesn't judge quality."""
import argparse, csv, datetime as dt, glob, os, re, sys
p = argparse.ArgumentParser(); p.add_argument("pkg"); p.add_argument("--today", default=dt.date.today().isoformat())
a = p.parse_args(); TODAY = dt.date.fromisoformat(a.today); P = lambda f: os.path.join(a.pkg, f)
results = []
def check(name, ok, detail=""):
    ok = bool(ok); results.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))
def read(f):
    try: return open(P(f), encoding="utf-8").read()
    except (FileNotFoundError, IsADirectoryError): return ""
def rows(f):
    try: return list(csv.DictReader(open(P(f), encoding="utf-8")))
    except FileNotFoundError: return []
exists = lambda f: bool(f) and os.path.exists(P(f))

need = ["scope.md", "architecture/platform.yaml", "tool-map.csv", "access-matrix.csv", "alerts.csv", "capacity.md", "runbook.md",
        "investigation.md", "dashboards/", "value.md", "risks.md", "decisions.md", "ai-use.md", "evidence/"]
missing = [f for f in need if not os.path.exists(P(f))]
check("all deliverables present", not missing, "missing: " + ", ".join(missing))

# --- architecture (P6-V2) and residual risk
try:
    import yaml; A = yaml.safe_load(read("architecture/platform.yaml")) or {}
except Exception as e: A = {}
comps, flows = A.get("components", []), A.get("flows", [])
check("architecture: all six layers, every component has an owner and a failure behaviour",
      set(A.get("layers", [])) >= {"collection", "processing", "storage", "search", "detection", "cases"} and comps and all(c.get("owner") and c.get("fails") for c in comps),
      f"without owner/fails: {[c.get('id') for c in comps if not (c.get('owner') and c.get('fails'))]}")
check("architecture: every flow states TLS and authentication", flows and all(f.get("tls") and f.get("auth") for f in flows),
      f"incomplete: {[(f.get('from'), f.get('to')) for f in flows if not (f.get('tls') and f.get('auth'))]}")
rk = read("risks.md")
weak = [f"{f['from']} → {f['to']}" for f in flows if str(f.get("tls", "")).lower().startswith("no") or str(f.get("auth", "")).lower() == "none"]
unlisted = [w for w in weak if not re.search(re.escape(w.split(" → ")[0]) + r"\s*(→|->)\s*" + re.escape(w.split(" → ")[1]), rk)]
check("risks: every flow without TLS or authentication is a listed residual risk", not unlisted, f"not in risks.md: {unlisted}")
rrows = [l for l in rk.splitlines() if re.match(r"\|\s*X\d", l)]
bad = [l.split("|")[1].strip() for l in rrows if not re.search(r"\d{4}-\d\d-\d\d", l) or len([c for c in l.split("|") if c.strip()]) < 5]
check("risks: each residual risk has an owner and a review date", rrows and not bad, f"incomplete: {bad or 'no | X… rows'}")

# --- tool roles (P6-V1)
T = rows("tool-map.csv")
bad = [t["id"] for t in T if not t.get("primary_tool") or t.get("status") not in ("tested", "claimed", "partial")]
check("tool map: every requirement has a primary tool and a status (tested/claimed/partial)", T and not bad, f"bad rows: {bad}")
bad = [t["id"] for t in T if t.get("status") in ("claimed", "partial") and not t.get("gap_action")] + [t["id"] for t in T if not exists(t.get("evidence", ""))]
check("tool map: claimed/partial rows have a gap action; every row's evidence file exists", T and not bad, f"rows: {bad}")

# --- access boundaries (P6-V5)
runs = sorted(glob.glob(P("evidence/access-run*.txt")), key=lambda f: int(re.search(r"(\d+)", os.path.basename(f))[1]))
res = [re.search(r"(\d+)/(\d+) boundaries hold", open(f).read()) for f in runs]
check("access: the last two runs both pass every boundary (tests run twice)", len(res) >= 2 and all(r and r[1] == r[2] for r in res[-2:]),
      f"last runs: {[r.group(0) if r else 'no result' for r in res[-2:]]}")
M = rows("access-matrix.csv")
refusals = [m for m in M if re.match(r"refuse", m.get("expect", ""), re.I)]
check("access: the matrix tests refusals (≥ 5) across ≥ 2 doors and ≥ 2 tenants or roles",
      len(refusals) >= 5 and len({m["door"] for m in M}) >= 2 and len({m["account"] for m in M}) >= 3, f"refusals {len(refusals)}, doors {len({m.get('door') for m in M})}")
check("access: the audit log shows refused requests", re.search(r"deny", read("evidence/audit-sample.txt"), re.I), "evidence/audit-sample.txt: no denied requests")

# --- health monitoring (P6-V4, P6-V6)
H = rows("alerts.csv")
nf = [h["id"] for h in H if not (exists(h.get("evidence")) and h.get("alert_text") and h["alert_text"] in read(h["evidence"]))]
check("health: every alert's fault test fired (alert text in its evidence file)", H and not nf, f"not shown firing: {nf}")
noisy = [h["id"] for h in H if not h.get("true_condition") and not (exists(h.get("healthy_evidence")) and h["alert_text"] not in read(h["healthy_evidence"]))]
check("health: every alert is quiet on a healthy run (or the condition is marked as really true)", H and not noisy, f"no quiet healthy evidence: {noisy}")
kinds = {h.get("detects") for h in H}
check("health: alerts cover delayed data, missing data, capacity and the detection engine itself", {"delayed", "missing", "capacity", "detection"} <= kinds, f"covers: {sorted(k for k in kinds if k)}")
dv = read("evidence/dashboard-check.txt"); m = re.search(r"(\d+)/(\d+) agree", dv)
check("dashboards: analyst and management views, every number independently checked",
      len(glob.glob(P("dashboards/*analyst*"))) and len(glob.glob(P("dashboards/*management*"))) and m and m[1] == m[2], f"dashboard-check: {m.group(0) if m else 'no result'}")

# --- capacity (P6-V6)   (run 1's bytes-per-event pattern missed "Storage per event | ≈ 753 B"; widened.
#      The draft's first run passed a package with no hardware line: "hardware" matched "re-measure on production hardware".)
cp = read("capacity.md")
check("capacity: hardware stated; sustained rate, bytes per event and disk headroom [measured]",
      re.search(r"^\**Hardware:?\**:?[^\n]*\d+[- ]?(core|cpu|vcpu)", cp, re.I | re.M) and re.search(r"\d[\d,]*\s*events/s", cp) and re.search(r"per event[^\n]*?\d+\s*B\b|\d+\s*B\s*(/|per)\s*event|bytes per event", cp, re.I) and re.search(r"headroom", cp, re.I) and "[measured]" in cp,
      "need: a 'Hardware:' line with cores, events/s, bytes per event, headroom, [measured]")
check("capacity: estimates and assumptions labelled", "[estimated]" in cp and "[assumed]" in cp, "use [estimated] and [assumed] for anything not measured")
rc = re.search(r"written (\d+) · stored (\d+) · missing (\d+) · duplicates (\d+)", read("evidence/reconcile-run4.txt") or "")
check("capacity: the sustained-rate run reconciles (0 missing, 0 duplicates)", rc and rc[3] == "0" and rc[4] == "0", "evidence/reconcile-run4.txt")

# --- recovery runbook
rb = read("runbook.md"); procs = re.split(r"^## ", rb, flags=re.M)[1:]
procs = [x for x in procs if not x.lower().startswith("not tested")]
bad = []
for x in procs:
    lt = re.search(r"Last tested:\s*(\d{4}-\d\d-\d\d)", x)
    if not (lt and (TODAY - dt.date.fromisoformat(lt[1])).days <= 365 and "[measured]" in x): bad.append(x.split("\n")[0])
check("runbook: ≥ 3 procedures, each with a measured recovery and 'Last tested:' within 12 months", len(procs) >= 3 and not bad, f"incomplete: {bad}")
check("runbook: node failure verified by reconciling event IDs (missing 0, duplicates 0)",
      re.search(r"missing 0 · duplicates 0", read("evidence/node-failure-reconcile.txt")) and "node-failure-reconcile" in rb, "evidence/node-failure-reconcile.txt")
check("runbook: says what isn't tested yet", re.search(r"not tested", rb, re.I), "add a 'Not tested yet' section")

# --- investigation usability (P6-V3)
inv = read("investigation.md"); refs = re.findall(r"`((?:queries|out|evidence)/[\w.\-]+)`", inv)
miss = [r for r in refs if not exists(r) and not exists(r.replace("out/", "evidence/"))]
check("investigation: a question answered; every query and output it cites is in the package", refs and not miss, f"missing: {miss[:5]}")

# --- value
v = read("value.md")
check("value: operating cost, freshness, reliability and investigation usability measured",
      all(re.search(k, v, re.I) for k in ("cost", "freshness", "reliability", "usability")) and v.count("[measured]") >= 2, "need all four, with [measured] values")
ft = [l for l in v.split("How platform failures")[-1].splitlines() if l.startswith("|") and not re.match(r"\|\s*-", l) and "Platform failure" not in l] if "How platform failures" in v else []
check("value: how platform failures undermine detection (≥ 4 failures, each with a control)", len(ft) >= 4 and all(len([c for c in l.split("|") if c.strip()]) >= 4 for l in ft), f"{len(ft)} rows")

# --- decisions, AI
dl = read("decisions.md")
check("decisions: at least five, each with alternatives and what would change your mind",
      len(re.findall(r"^##\s", dl, re.M)) >= 5 and len(re.findall(r"alternative", dl, re.I)) >= 5 and len(re.findall(r"change (my|our) mind", dl, re.I)) >= 5)
ai = read("ai-use.md"); ar = [l for l in ai.splitlines() if l.startswith("|") and not re.match(r"\|\s*-", l) and "component" not in l.lower()]
check("AI use: each AI-assisted component lists validation and what it got wrong", ar and all(len([c for c in l.split("|") if c.strip()]) >= 5 for l in ar), "table: component | AI role | validation | result | wrong/limits")

# --- hygiene
fl = [f for f in glob.glob(P("**/*"), recursive=True) if os.path.isfile(f) and f.endswith((".csv", ".md", ".txt", ".yaml", ".yml", ".cfg", ".py", ".html", ".sql", ".mmd"))]
txt = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fl)
emails = [e for e in re.findall(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", txt) if not re.search(r"(^|\.)(example(\.\w+)?|test|invalid|localhost)$", e) and not re.fullmatch(r"[\d.]+", e)]
ips = [ip for ip in re.findall(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])", txt)
       if not re.match(r"(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)", ip)]
check("hygiene: only reserved example domains and private/documentation IPs", not emails and not ips, f"check: {sorted(set(emails))[:5]} {sorted(set(ips))[:5]}")
SECRET = [(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"), (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key ID"),
          (r"(?i)\b(password|passwd|secret_key|api[_-]?key|token|PGPASSWORD)\b\s*[:=]\s*['\"]?(?!<|\$|\*|redacted|hidden|\{)[^\s'\",<]{8,}", "credential assignment"),
          (r"\bLabOnly-[0-9a-f]{8,}\b", "generated lab password"), (r"\blab_[A-Za-z0-9_-]{20,}\b", "generated lab API key")]
hits = [f"{os.path.relpath(f, a.pkg)}: {w}" for f in fl for rx, w in SECRET if re.search(rx, open(f, encoding="utf-8", errors="replace").read())]
check("hygiene: no secrets", not hits, "; ".join(hits[:6]))

print(f"\n{sum(results)}/{len(results)} checks passed. Structure and evidence checked; quality is for the reviewer.")
sys.exit(0 if all(results) else 1)
