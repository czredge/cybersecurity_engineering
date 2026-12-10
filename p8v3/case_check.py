#!/usr/bin/env python3
"""case_check.py CASE.yaml: is the incident record complete and consistent with its evidence?
Checks structure, UTC times, evidence references and hashes, ownership of every action, escalation for every trigger the record
itself states, a log of investigator activity that explains every new record in a fresh audit export, and the handover."""
import csv, datetime as dt, hashlib, os, re, subprocess, sys, yaml
c = yaml.safe_load(open(sys.argv[1])); R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"\n      {detail}" if detail and not ok else ""))
NEED = ["id", "title", "status", "opened_utc", "detection", "severity", "severity_rationale", "scope", "evidence_register", "timeline", "findings",
        "unknowns", "ownership", "escalation", "decisions", "actions", "investigator_activity", "handover", "closure_criteria"]
check("all sections present and filled", all(c.get(k) for k in NEED), f"missing/empty: {[k for k in NEED if not c.get(k)]}")
UTC = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
times = []
def walk(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): walk(v, f"{path}[{i}]")
    elif re.search(r"(utc|_utc)$", path.split(".")[-1]) : times.append((path, str(x)))
walk(c)
bad = [f"{p}={v}" for p, v in times if not UTC.match(v)]
check(f"every time is ISO-8601 UTC with Z ({len(times)} times)", not bad, "; ".join(bad))
# v2: every list item must be plain text. In run 2 an unquoted "client names: personal data" inside a flow list parsed as a
#     mapping, so the scope said nothing readable about the data. Only rendering the record exposed it.
nontext = [f"{k}[{i}]" for k in ("scope",) for kk, v in c[k].items() for i, x in enumerate(v) if not isinstance(x, str)] + \
          [f"{k}[{i}]" for k in ("classification", "unknowns", "closure_criteria") for i, x in enumerate(c.get(k) or []) if not isinstance(x, str)]
check("lists hold plain text (no YAML accidents)", not nontext, f"not text: {nontext}")
check("status is a lifecycle state; severity has a rationale", c.get("status") in ["open", "triaged", "investigating", "contained-pending", "contained", "recovered", "closed"] and c.get("severity_rationale"))
reg = {r["id"]: r for r in csv.DictReader(open(c["evidence_register"]))}
mism = [i for i, r in reg.items() if hashlib.sha256(open(os.path.join("evidence", r["file"]), "rb").read()).hexdigest() != r["sha256"]]
check(f"evidence register: {len(reg)} items, every hash verifies", reg and not mism, f"changed: {mism}")
cited = [(f"timeline[{i}]", e) for i, t in enumerate(c["timeline"]) for e in t.get("evidence") or []] + [(f["id"], e) for f in c["findings"] for e in f.get("evidence") or []]
nocite = [f"timeline[{i}]" for i, t in enumerate(c["timeline"]) if not t.get("evidence")] + [f["id"] for f in c["findings"] if not f.get("evidence")]
check("every timeline entry and finding cites evidence that is in the register", not nocite and all(e in reg for _, e in cited),
      f"no evidence: {nocite}; unknown IDs: {sorted({e for _, e in cited if e not in reg})}")
check("every finding states its confidence", all(f.get("confidence") in ("high", "medium", "low") for f in c["findings"]))
ts = [t["utc"] for t in c["timeline"]]
check("timeline is in time order", ts == sorted(ts))
owners = [c["ownership"]["incident_lead"]] + [r["owner"] for r in c["ownership"]["roles"]]
orph = [a["id"] for a in c["actions"] if not any(a.get("owner", "§") in o for o in owners)]
inc = [a["id"] for a in c["actions"] if not (a.get("owner") and a.get("due_utc") and a.get("status"))]
check("every action has an owner named in ownership, a due time and a status", not orph and not inc, f"owner not in ownership: {orph}; incomplete: {inc}")
txt = yaml.dump(c).lower(); esc = " ".join(f"{e['trigger']} {e['to']}".lower() for e in c["escalation"])
TRIG = [("severity high or critical", c["severity"] in ("high", "critical"), r"severity"),
        ("personal data involved", "personal data" in txt, r"personal data|privacy"),
        ("audit logging disabled", re.search(r"audit trail (stopped|disabled)|stoplogging|defence evasion", txt), r"cloud owner|logging"),
        ("credentials stolen", "credential theft" in txt, r"credential|identity|it admin")]
miss = [n for n, hit, pat in TRIG if hit and not re.search(pat, esc)]
check("every escalation trigger present in the record has an escalation entry", not miss, f"no escalation for: {miss}")
check("decisions record who and why", all(d.get("by") and d.get("reason") for d in c["decisions"]))
# investigator activity must explain every record added to the audit trail since collection
inv = [dt.datetime.fromisoformat(a["utc"].replace("Z", "+00:00")) for a in c["investigator_activity"]]
new = []
for r in reg.values():
    m = re.match(r"audit-(\w+)\.txt", r["file"])
    if not m or m[1] == "sshd": continue
    orig = open(os.path.join("evidence", r["file"])).read()
    now = subprocess.run(f"ausearch -i -k {m[1]} --start 11/04/26 15:00:00", shell=True, capture_output=True, text=True).stdout
    for blk in now.split("----"):
        s = re.search(r"type=SYSCALL msg=audit\((\S+ \S+):\d+\)", blk)
        if s and blk.strip() not in orig:
            t = dt.datetime.strptime(s[1], "%m/%d/%y %H:%M:%S.%f").replace(tzinfo=dt.timezone(dt.timedelta(hours=-5)))
            new.append((r["id"], t, any(abs((t - i).total_seconds()) <= 2 for i in inv)))
unexp = [f"{e} {t.astimezone(dt.timezone.utc):%H:%M:%S}Z" for e, t, ok in new if not ok]
check(f"investigator activity explains every audit record added since collection ({len(new)} new)", not unexp, f"unexplained: {unexp}")
h = c["handover"]
check("handover: from, to, state, next actions, open questions, risks", all(h.get(k) for k in ("utc", "from", "to", "state", "next_actions", "open_questions", "risks")))
check("unknowns and closure criteria stated", c.get("unknowns") and c.get("closure_criteria"))
print(f"\n{sum(R)}/{len(R)} checks passed")
sys.exit(0 if all(R) else 1)
