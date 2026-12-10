#!/usr/bin/env python3
"""comms_check.py (v3, Stage 8 project kit) RECORD.yaml TECH.md MGMT.md: check incident updates against the incident record.
Facts must match the record (times, statuses, open risks, unknowns); nothing may claim more than the evidence supports;
the management update must be readable without security jargon and must say what it needs from its reader."""
import datetime as dt, re, sys, yaml
rec = yaml.safe_load(open(sys.argv[1])); tech = open(sys.argv[2]).read(); mgmt = open(sys.argv[3]).read(); R = []
LOCAL = dt.timezone(dt.timedelta(hours=-5)); RT = yaml.dump(rec)
def check(who, name, ok, detail=""):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  [{who}] {name}" + (f"\n      {detail}" if detail and not ok else ""))
acts = {a["id"]: str(a["status"]) for a in rec["actions"]}
is_open = lambda s: s == "open" or s.startswith("partial")
for who, doc in (("tech", tech), ("mgmt", mgmt)):
    check(who, "states it is a lab exercise", re.search(r"lab exercise|simulated", doc, re.I))
    check(who, f"status matches the record ({rec['status']})", re.search(rec["status"] + r"|clean again|is clean", doc, re.I))
    OVER = r"fully secure|all systems|no other (?:client )?data|guarantee|completely|100 ?%|no data (?:was|left)|is safe now"
    over = [m.group(0) for m in re.finditer(OVER, doc, re.I)]
    check(who, "no claims beyond the evidence (record has unknowns, F4 medium, a cloud blind period)", not over, f"overclaims: {over}")
    risks = {"cloud key may be live": r"cloud key|cloud login|cloud password", "blind period": r"logging (was )?off|between 21:00:13Z and 00:53:05Z|hours logging was off|activity between"}
    miss = [k for k, p in risks.items() if not re.search(p, doc, re.I)]
    if who == "mgmt": miss = [k for k in miss] + ([] if re.search(r"may still work|still be valid|treat it as live|not (yet )?(been )?confirmed|can't confirm", doc, re.I) else ["the cloud key may still be valid (A1 partial)"])
    check(who, "open risks from the record are stated", not miss, f"missing: {miss}")
    unk = {"how the SSH key was obtained": r"how .{0,30}(key|login) was obtained|how the attacker got", "cloud activity after logging stopped": r"cloud activity|used the cloud|hours logging was off"}
    if who == "tech": unk.update({"what 127.0.0.77 is": r"what 127\.0\.0\.77 is", "where the file went": r"where the file went", "other hosts trusting the key": r"other hosts"})
    miss = [k for k, p in unk.items() if not re.search(p, doc, re.I)]
    check(who, "unknowns stated", not miss, f"missing: {miss}")
# ---- the record itself: an update is only as good as its source ----
ho = " ".join(map(str, rec["handover"]["next_actions"])); stale = [i for i in re.findall(r"\bA\d\b", ho) if not is_open(acts[i])]
check("record", "handover next_actions name only open actions", not stale, f"stale: {[(i, acts[i][:25]) for i in stale]}")
# ---- technical ----
times = set(re.findall(r"(?<![\d:])(\d\d:\d\d:\d\d)(?![\d:])", tech))   # v3: v2 used \b, which never matched "20:31:56Z"
bad = [t for t in times if t not in RT]
check("tech", f"every hh:mm:ss in the update is in the record ({len(times)})", not bad, f"not in record: {bad}")
ev = set(re.findall(r"\bE0\d\b", tech)); check("tech", "evidence IDs cited, all in E01–E07", ev and ev <= {f"E0{i}" for i in range(1, 8)}, f"{sorted(ev)}")
op = re.search(r"## Open(.*?)(\n## |\Z)", tech, re.S); dn = re.search(r"## Done(.*?)(\n## |\Z)", tech, re.S)
wrong = [f"{i} listed open but record says '{acts[i][:30]}'" for i in re.findall(r"\bA\d\b", op[1] if op else "") if not is_open(acts[i])] + \
        [f"{i} listed done but record says '{acts[i][:30]}'" for i in re.findall(r"\bA\d\b", dn[1] if dn else "") if is_open(acts[i])]
recopen = [i for i, s in acts.items() if is_open(s)]; notlisted = [i for i in recopen if not re.search(rf"\b{i}\b", op[1] if op else "")]
check("tech", "action statuses match the record; every open action listed", not wrong and not notlisted, "; ".join(wrong + [f"{i} open in record, not listed" for i in notlisted]))
check("tech", "findings with confidence; indicators listed", re.search(r"confidence", tech) and re.search(r"## Indicators", tech))
# ---- management ----
JARGON = r"\bSSH\b|crontab|\bDNS\b|\bIAM\b|sinkhole|SHA256|\bE0\d\b|\b[AF]\d\b|AKID\w+|\b\d{1,3}(\.\d{1,3}){3}\b|`[^`]+`|\.csv|\bIOC|T1\d{3}|beacon|exfil"
jar = sorted({m.group(0) for m in re.finditer(JARGON, mgmt)})
check("mgmt", "no security jargon, file names, addresses or IDs", not jar, f"found: {jar}")
body = re.sub(r"^#.*$|\*\*", "", mgmt, flags=re.M); sents = [s for s in re.split(r"(?<=[.!?])\s+|\n- |\n\n", body) if len(s.split()) > 2]
avg = sum(len(s.split()) for s in sents) / len(sents); long = [s.strip()[:50] for s in sents if len(s.split()) > 30]
check("mgmt", f"readable: average sentence ≤ 20 words ({avg:.1f}), none over 30", avg <= 20 and not long, f"long: {long}")
check("mgmt", "says what it needs from the reader: decision, owner, deadline", re.search(r"(decision|decide|approve)", mgmt, re.I) and re.search(r"by \d+ \w+", mgmt))
check("mgmt", "business impact section, next update time and contact", re.search(r"business impact", mgmt, re.I) and re.search(r"next update", mgmt, re.I) and re.search(r"contact", mgmt, re.I))
# local times in the management update must convert to times in the record (± 1 min), except the header and next-update lines
loc = []
for m in re.finditer(r"(\d{1,2}):(\d\d) (am|pm) on (\d{1,2}) November", mgmt):
    h = int(m[1]) % 12 + (12 if m[3] == "pm" else 0); t = dt.datetime(2026, 11, int(m[4]), h, int(m[2]), tzinfo=LOCAL).astimezone(dt.timezone.utc)
    ok = any(abs((t - dt.datetime.fromisoformat(x.replace("Z", "+00:00"))).total_seconds()) <= 60 for x in re.findall(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", RT))
    loc.append((m[0], ok))
mins = re.findall(r"within (\d+) minutes", mgmt); ttc = (dt.datetime.fromisoformat(rec["metrics"]["contained_utc"][:-1]) - dt.datetime.fromisoformat(rec["metrics"]["detected_utc"][:-1])).total_seconds() / 60
check("mgmt", "local times and durations match the record", all(ok for _, ok in loc) and all(abs(int(x) - ttc) < 1 for x in mins),
      f"times: {loc}; durations: {mins} vs TTC {ttc:.1f} min")
print(f"\n{sum(R)}/{len(R)} checks passed")
