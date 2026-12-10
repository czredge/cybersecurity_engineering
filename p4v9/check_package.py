#!/usr/bin/env python3
"""check_package.py: check a Stage 4 project package for completeness and consistency.

  python3 check_package.py PACKAGE_DIR [--attack data/enterprise-attack.json] [--today YYYY-MM-DD]

It checks structure, cross-references and evidence links, not quality: a package can pass and still be shallow.
Required: scope.md, risks.csv, controls.csv, exceptions.csv, validation.csv, evidence/, remediation/,
recovery.md, residual.md, decisions.md."""
import argparse, csv, datetime as dt, glob, os, re, sys

p = argparse.ArgumentParser(); p.add_argument("pkg"); p.add_argument("--attack", default="data/enterprise-attack.json")
p.add_argument("--today", default=dt.date.today().isoformat())
a = p.parse_args()
TODAY = dt.date.fromisoformat(a.today)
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
def date(s):
    try: return dt.date.fromisoformat(s.strip())
    except ValueError: return None
split = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]

need = ["scope.md", "risks.csv", "controls.csv", "exceptions.csv", "validation.csv", "evidence/", "remediation/", "recovery.md", "residual.md", "decisions.md"]
missing = [f for f in need if not os.path.exists(P(f))]
check("all deliverables present", not missing, "missing: " + ", ".join(missing))

# --- risks (carried from Stage 3, re-scored after implementation)
R = rows("risks.csv")
rid = {r["id"] for r in R}
num = lambda r, k: int(r[k]) if r.get(k, "").isdigit() and 1 <= int(r[k]) <= 5 else None
bad = [r["id"] for r in R if None in (num(r, "L"), num(r, "I"), num(r, "L2"), num(r, "I2"))]
check("risks: likelihood and impact 1–5, before and after", R and not bad, f"bad scores: {bad}")
up = [r["id"] for r in R if r["id"] not in bad and num(r, "L2") * num(r, "I2") > num(r, "L") * num(r, "I")]
check("risks: residual not higher than inherent", R and not up, f"residual > inherent: {up}")

# --- controls
C = rows("controls.csv")
V = rows("validation.csv")
vid = {v["id"]: v for v in V}
cid = {c["id"] for c in C}
STATUS = ("implemented", "partial", "planned", "excepted")
high = [r for r in R if r["id"] not in bad and num(r, "L") * num(r, "I") >= 15]
nohigh = [r["id"] for r in high if not any(r["id"] in split(c["risks"]) and c["type"] == "preventive" and c["status"] in ("implemented", "partial") for c in C)]
check("controls: every high risk (score ≥ 15) has an implemented preventive control", C and not nohigh, "none implemented for: " + ", ".join(nohigh))
inc = [c["id"] for c in C if not (c.get("benchmark_ref") and c.get("operational_impact") and c.get("owner") and c.get("status") in STATUS)]
check("controls: benchmark reference (or 'none: why'), operational impact, owner and status", C and not inc, f"incomplete: {inc}")
unlinked = [c["id"] for c in C if any(x not in rid for x in split(c["risks"]))]
check("controls: every risk they cite is in risks.csv", C and not unlinked, f"unknown risks in: {unlinked}")
noval = [c["id"] for c in C if c["status"] in ("implemented", "partial") and not any(x in vid for x in split(c.get("validations")))]
check("controls: every implemented control has a validation", C and not noval, f"no validation: {noval}")
noneg = [c["id"] for c in C if c["status"] in ("implemented", "partial")
         and not any(vid[x]["kind"] == "negative" for x in split(c.get("validations")) if x in vid)]
check("controls: every implemented control has a negative test (something refused or caught)", C and not noneg, f"only positive tests: {noneg}")
exc_ctrl = [c["id"] for c in C if c["status"] == "excepted"]

# --- validation
incv = [v["id"] for v in V if not (v.get("expected") and v.get("observed") and v.get("result") in ("pass", "fail") and date(v.get("date", "")) and v.get("kind") in ("positive", "negative"))]
check("validation: expected, observed, pass/fail, kind and date on every test", V and not incv, f"incomplete: {incv}")
noev = [f"{v['id']}:{e}" for v in V for e in split(v.get("evidence")) if not os.path.exists(P(e))]
check("validation: every evidence file exists", V and not noev and all(split(v.get("evidence")) for v in V),
      f"missing evidence: {noev or [v['id'] for v in V if not split(v.get('evidence'))]}")
recs = {os.path.basename(f)[:-3]: open(f, encoding="utf-8").read() for f in glob.glob(P("remediation/*.md"))}
failnorec = [v["id"] for v in V if v.get("result") == "fail" and v.get("remediation") not in recs]
check("validation: every failed test links to a remediation record", not failnorec, f"failed without a record: {failnorec}")
stale = [v["id"] for v in V if date(v.get("date", "")) and (TODAY - date(v["date"])).days > 90]
if stale: warn("validation: tests older than 90 days", ", ".join(stale))

# --- exceptions
E = rows("exceptions.csv")
ince = [e["id"] for e in E if not (e.get("compensating") and e.get("owner") and e.get("approved_by") and date(e.get("expires", "")))]
check("exceptions: compensating control, owner, approver and expiry on each", not ince, f"incomplete: {ince}")
expd = [e["id"] for e in E if not date(e.get("expires", "")) or not (TODAY < date(e["expires"]) <= TODAY + dt.timedelta(days=366))]
check("exceptions: expiry in the future and within 12 months", not expd, f"expired or open-ended: {expd}")
noexc = [c for c in exc_ctrl if not any(e.get("control") == c for e in E)]
check("exceptions: every excepted control has an exception record", not noexc, f"excepted without a record: {noexc}")

# --- remediation records
probs = []
for name, t in recs.items():
    st = re.search(r"^\|\s*Status\s*\|\s*([^|]+)", t, re.M | re.I)
    if not st: probs.append(f"{name}: no status"); continue
    if not re.search(r"^\|\s*Priority\s*\|", t, re.M | re.I): probs.append(f"{name}: no priority")
    if re.search(r"closed", st.group(1), re.I):
        sec = re.split(r"^## Verification", t, flags=re.M | re.I)
        if len(sec) < 2: probs.append(f"{name}: closed without a Verification section"); continue
        files = re.findall(r"`([\w./-]+\.(?:txt|csv|json|log|md))`", sec[1].split("\n## ")[0])
        gone = [f for f in files if not os.path.exists(P(f))]
        if not files: probs.append(f"{name}: closed, but verification cites no evidence file")
        if gone: probs.append(f"{name}: evidence not found: {gone}")
check("remediation: status, priority, and verification evidence for closed records", recs and not probs, "; ".join(probs) or "no records in remediation/")

# --- recovery
rc = read("recovery.md")
need_r = {"RTO target": r"RTO", "RPO target": r"RPO", "numbered steps": r"^\s*\d+\.\s", "measured restore time": r"\[measured\]"}
gone = [k for k, rx in need_r.items() if not re.search(rx, rc, re.M)]
lt = re.search(r"last tested:\s*(\d{4}-\d\d-\d\d)", rc, re.I)
if not lt or (TODAY - date(lt.group(1))).days > 365: gone.append("'Last tested: YYYY-MM-DD' within 12 months")
check("recovery: RTO, RPO, numbered steps, measured result, tested in the last 12 months", rc and not gone, "missing: " + ", ".join(gone))

# --- residual risk and ATT&CK
rs = read("residual.md")
norisk = [r for r in rid if not re.search(rf"\b{re.escape(r)}\b", rs)]
check("residual: every risk discussed", rs and not norisk, f"not mentioned: {sorted(norisk)}")
trows = [l for l in rs.splitlines() if re.match(r"\|\s*T\d{4}", l)]
nomon = [l.split("|")[1].strip() for l in trows if len(l.split("|")) < 5 or not l.split("|")[3].strip() or l.split("|")[3].strip() in ("-", "?")]
check("residual: each technique has a status and a monitoring need", trows and not nomon, f"no monitoring need: {nomon or 'no technique table'}")
ids = set(re.findall(r"\bT\d{4}(?:\.\d{3})?\b", rs + "".join(c.get("techniques", "") for c in C)))
if os.path.exists(a.attack):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from attack_map import load
    version, tactics, order, T, revoked_by = load(a.attack)
    tp = [f"{i} unknown" for i in sorted(ids) if i not in T] + [f"{i} revoked → {revoked_by.get(i)}" for i in sorted(ids) if i in T and T[i].get("revoked")]
    check(f"ATT&CK: technique IDs valid in Enterprise ATT&CK v{version}", ids and not tp, "; ".join(tp))
else:
    warn("ATT&CK: IDs not checked", f"no ATT&CK data at {a.attack} (see README)")

# --- decisions
dl = read("decisions.md")
check("decisions: at least five, each with alternatives and what would change your mind",
      len(re.findall(r"^##\s", dl, re.M)) >= 5 and len(re.findall(r"alternative", dl, re.I)) >= 5 and len(re.findall(r"change (my|our) mind", dl, re.I)) >= 5,
      "five '## ' decisions, each with alternatives and 'what would change my mind'")

# --- hygiene
files = [f for f in glob.glob(P("**/*"), recursive=True) if os.path.isfile(f) and f.endswith((".csv", ".md", ".txt", ".log", ".json", ".tf", ".yml", ".sh", ".py"))]
txt = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in files)
emails = [e for e in re.findall(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", txt)
          if not re.search(r"(^|\.)(example(\.\w+)?|test|invalid|localhost)$", e) and not re.fullmatch(r"[\d.]+", e)]   # user@IP is checked as an IP below
ips = [ip for ip in re.findall(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])", txt)
       if not re.match(r"(10\.|127\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)", ip)]
check("hygiene: only reserved example domains and private/documentation IPs", not emails and not ips, f"check: {sorted(set(emails))} {sorted(set(ips))}")
SECRET = [(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"), (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key ID"),
          (r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"]?(?!<|\$|\*|x{3}|redacted|hidden)[^\s'\"<]{8,}", "credential assignment"),
          (r"(?im)^\s*(requirepass|masterauth|passphrase|password)\s+(?!<|\$|\*|redacted|hidden)\S{8,}", "password in a config line"),
          (r"\$6\$[./\w]{4,}\$[./\w]{20,}", "password hash")]
hits = [f"{os.path.relpath(f, a.pkg)}: {what}" for f in files for rx, what in SECRET if re.search(rx, open(f, encoding="utf-8", errors="replace").read())]
check("hygiene: no secrets (keys, credential assignments, password hashes)", not hits, "; ".join(hits[:6]))

print(f"\n{sum(results)}/{len(results)} checks passed. Structure and evidence links checked; quality is for the reviewer.")
sys.exit(0 if all(results) else 1)
