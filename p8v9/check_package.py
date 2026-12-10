#!/usr/bin/env python3
"""check_package.py PACKAGE/: checks a Stage 8 project package against the brief.
It checks that the six required evidence items exist, agree with each other and with the case record, and that hashes,
times and metrics recompute. It can't judge whether your containment choice was wise, or whether a test tests the right thing."""
import csv, datetime as dt, glob, hashlib, os, re, sys, yaml
P = sys.argv[1].rstrip("/"); R = []
def check(cid, name, ok, detail=""):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  {cid:3} {name}" + (f"\n          {detail}" if detail and not ok else ""))
def rd(p):
    try: return open(os.path.join(P, p), errors="replace").read()
    except OSError: return ""
def ts(s): return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
def hms(sec):
    sec = int(round(sec)); h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return (f"{h}h" if h else "") + (f"{m}m" if h or m else "") + f"{s:02d}s" if h or m else f"{s}s"
# ---------------- structure ----------------
cases = glob.glob(f"{P}/case/*.yaml"); ups = sorted(glob.glob(f"{P}/updates/*.md"))
need = {"timeline.md": rd("timeline.md"), "case/<id>.yaml": cases, "evidence/evidence-register.csv": rd("evidence/evidence-register.csv"),
        "containment/CONTAINMENT.md": rd("containment/CONTAINMENT.md"), "recovery/verify.txt": rd("recovery/verify.txt"), "metrics.md": rd("metrics.md"),
        "updates/*tech*.md": [u for u in ups if "tech" in u], "updates/*mgmt*.md": [u for u in ups if "mgmt" in u],
        "backlog/findings.yaml": rd("backlog/findings.yaml"), "backlog/tasks.yaml": rd("backlog/tasks.yaml"), "backlog/LESSONS.md": rd("backlog/LESSONS.md")}
miss = [k for k, v in need.items() if not v]
check("S1", "all required items present", not miss, f"missing: {miss}")
if len(cases) != 1: print("cannot continue without exactly one case record"); sys.exit(1)
rec = yaml.safe_load(open(cases[0])); RT = open(cases[0]).read(); readme = rd("README.md")
sim = re.findall(r"SIM-\d{4}-\d{3}", readme)
check("S2", "README: lab exercise, simulation plan ID matching the record", re.search(r"lab exercise", readme, re.I) and sim and sim[0] in RT, f"README SIM IDs {sim}")
# ---------------- evidence ----------------
reg = list(csv.DictReader(open(f"{P}/evidence/evidence-register.csv"))) if rd("evidence/evidence-register.csv") else []
bad = []
for e in reg:
    f = os.path.join(P, "evidence", e["file"])
    if not os.path.exists(f): bad.append(f"{e['id']} file missing"); continue
    b = open(f, "rb").read()
    if hashlib.sha256(b).hexdigest() != e["sha256"] or str(len(b)) != e["bytes"]: bad.append(f"{e['id']} hash/size mismatch")
check("E1", f"evidence: every register entry's file exists and matches its sha256 and size ({len(reg)})", reg and not bad, "; ".join(bad))
gaps = [e["id"] for e in reg if not all(e.get(k) for k in ("source", "method", "collected_utc", "collected_by", "registered_utc"))]
check("E2", "evidence: source, method, who and when, for every entry", reg and not gaps, f"incomplete: {gaps}")
EV = {e["id"] for e in reg}
# ---------------- timeline + case ----------------
tl = rec.get("timeline", []); tlmd = rd("timeline.md")
notin = [e["utc"] for e in tl if e["utc"] not in tlmd or e["what"][:40] not in tlmd]
check("T1", "timeline.md contains every record timeline entry", tl and not notin, f"missing from timeline.md: {notin}")
order = [e["utc"] for e in tl]; badev = [e["utc"] for e in tl if not e.get("evidence") or not set(e["evidence"]) <= EV]
check("T2", "record timeline: UTC, in order, every entry cites registered evidence",
      order == sorted(order) and all(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", t) for t in order) and not badev, f"unsupported/unknown evidence: {badev}")
STAT = ["open", "triaged", "investigating", "contained-pending", "contained", "recovered", "closed"]
f_ok = all(f.get("confidence") in ("high", "medium", "low") and set(f.get("evidence", [])) <= EV and f.get("evidence") for f in rec.get("findings", []))
check("C1", "case: valid status, severity with rationale, findings with confidence and evidence, unknowns stated",
      rec.get("status") in STAT and rec.get("severity") and rec.get("severity_rationale") and rec.get("findings") and f_ok and rec.get("unknowns"))
acts = {a["id"]: a for a in rec.get("actions", [])}
inc = [i for i, a in acts.items() if not all(a.get(k) for k in ("owner", "due_utc", "status"))]
openacts = [i for i, a in acts.items() if str(a["status"]).split()[0].rstrip(":") in ("open", "partial")]
check("C2", "case: every action has owner, due and status; not closed while actions are open",
      acts and not inc and not (rec.get("status") == "closed" and openacts), f"incomplete: {inc}; open: {openacts}")
# ---------------- containment + recovery ----------------
cm = rd("containment/CONTAINMENT.md"); rows = [l for l in cm.splitlines() if l.startswith("| ") and not l.startswith("| Option") and "---" not in l]
nores = [r[:30] for r in rows if len([c for c in r.split("|") if c.strip()]) < 5]
check("K1", "containment: options table with threat, impact, tested result and decision; at least one option rejected with a reason",
      rows and not nores and re.search(r"rejected[^|]*\(", cm, re.I), f"rows without all columns: {nores}")
tt = rd("containment/tests.txt"); check("K2", "containment: test output kept (PASS/FAIL per requirement)", re.search(r"\b(PASS|FAIL)\b", tt))
vf = rd("recovery/verify.txt"); vp, vfl = len(re.findall(r"\bPASS\b", vf)), len(re.findall(r"\bFAIL\b", vf))
check("R1", f"recovery: verification re-runs attacker steps and business checks ({vp} PASS, {vfl} FAIL)", vp and re.search(r"attacker", vf) and re.search(r"business", vf))
expl = re.search(r"FAIL[^\n]*(accepted|explained|because)", vf, re.I)
check("R2", "recovery: every FAIL explained; persistence sweep before and after", (vfl == 0 or expl) and rd("recovery/sweep-before.txt") and rd("recovery/sweep-after.txt"))
# ---------------- metrics ----------------
m = rec.get("metrics", {}); mm = rd("metrics.md").replace(" ", "")
want = {"TTD": ("first_malicious_utc", "detected_utc"), "TTA": ("detected_utc", "acknowledged_utc"), "TTC": ("detected_utc", "contained_utc"), "TTR": ("detected_utc", "recovered_utc")}
wrong = []
for k, (a, b) in want.items():
    if not (m.get(a) and m.get(b)): wrong.append(f"{k}: record lacks {a}/{b}"); continue
    sec = round((ts(m[b]) - ts(m[a])).total_seconds())
    row = next((l for l in mm.splitlines() if k in l and "|" in l), "")
    # v2: compare durations as seconds, whatever the format ("1 m", "1m00s", "29 m 53 s"); v1 compared strings
    found = [int(h or 0) * 3600 + int(mi or 0) * 60 + int(se or 0) for h, mi, se in re.findall(r"=\**(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?\**", row) if h or mi or se]
    if sec not in found: wrong.append(f"{k} should be {hms(sec)} ({a}→{b}); metrics.md has {found or 'no value'}")
check("M1", "metrics: TTD, TTA, TTC, TTR defined and recompute from the record", not wrong, "; ".join(wrong))
# ---------------- stakeholder updates ----------------
def stamp(u):
    t = re.search(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d)Z", open(u).read()); return t and ts(f"{t[1]}T{t[2]}:00Z")
techs = [u for u in ups if "tech" in u]; latest = max(techs, key=lambda u: stamp(u) or ts("1970-01-01T00:00:00Z")) if techs else None
if latest:
    txt = open(latest).read(); op = re.search(r"## Open(.*?)(\n## |\Z)", txt, re.S); listed = set(re.findall(r"\bA\d+\b", op[1] if op else ""))
    stale = sorted(i for i in listed if i in acts and i not in openacts and acts[i]["status"] != "open")
    missing = sorted(set(openacts) - listed)
    check("U1", f"latest technical update ({os.path.basename(latest)}) matches the record's current action statuses",
          not stale and not missing, f"listed open but done in the record: {stale}; open in the record but not listed: {missing}")
else: check("U1", "latest technical update matches the record", False, "no technical update")
mg = "\n".join(open(u).read() for u in ups if "mgmt" in u)
over = [x.group(0) for x in re.finditer(r"fully secure|all systems|no other (?:client )?data|guarantee|completely|100 ?%|is safe now", mg, re.I)]
jar = sorted({x.group(0) for x in re.finditer(r"\bSSH\b|crontab|\bDNS\b|\bIAM\b|sinkhole|SHA256|\bE0\d\b|\b[AF]\d\b|\b\d{1,3}(?:\.\d{1,3}){3}\b|`[^`]+`|\.csv", mg)})
check("U2", "management update: business impact, a decision with owner and deadline, no overclaims, no jargon",
      re.search(r"business impact", mg, re.I) and re.search(r"decision", mg, re.I) and not over and not jar, f"overclaims {over}; jargon {jar}")
# ---------------- backlog ----------------
try:
    F = yaml.safe_load(rd("backlog/findings.yaml")); T = yaml.safe_load(rd("backlog/tasks.yaml"))
    FIND = {f["id"] for f in F["findings"]}; cov = {x for t in T for x in t.get("findings", [])}
    inc = [t["id"] for t in T if not (t.get("owner") and t.get("due") and (t.get("acceptance") or {}))]
    check("B1", f"backlog: every finding has a task ({len(FIND & cov)}/{len(FIND)}); every task has owner, due and acceptance", FIND <= cov and not inc,
          f"uncovered {sorted(FIND - cov)}; incomplete {inc}")
    done = sum(t.get("status") == "done" for t in T); tc = "".join(open(f).read() for f in glob.glob(f"{P}/backlog/task-check*.txt"))
    check("B2", f"backlog: task-check output kept, 0 problems, {done} done tasks matching tasks.yaml",
          re.search(r"0 problem", tc) and re.search(rf"\b{done} done", tc), "run task_check.py and keep its output")
    ll = rd("backlog/LESSONS.md")
    check("B3", "lessons learned: what went well, and findings traced to tasks", re.search(r"went well", ll, re.I) and len(set(re.findall(r"\bL\d+\b", ll)) & FIND) >= len(FIND) // 2)
except Exception as ex:
    check("B1", "backlog parses", False, repr(ex)[:120])
# ---------------- hygiene ----------------
priv, ips, doms = [], set(), set()
OK_IP = re.compile(r"^(127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)")
for f in glob.glob(f"{P}/**/*", recursive=True):
    if not os.path.isfile(f): continue
    t = open(f, errors="replace").read()
    if re.search(r"BEGIN [A-Z ]*PRIVATE KEY", t) or re.search(r"aws_secret_access_key\s*=\s*(?!lab-only-fake)\S+", t, re.I): priv.append(os.path.relpath(f, P))
    ips |= {x for x in re.findall(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])", t) if not OK_IP.match(x)}
    doms |= {x for x in re.findall(r"https?://([\w.-]+)", t) if not re.search(r"\.example$|^127\.0\.0\.1$|^localhost$|\.(amazonaws\.com)$", x)}
check("H1", "hygiene: no private keys or real secrets; only private/documentation addresses and reserved domains",
      not priv and not ips and not doms, f"secrets {priv}; addresses {sorted(ips)[:5]}; domains {sorted(doms)[:5]}")
print(f"\n{sum(R)}/{len(R)} checks passed")
