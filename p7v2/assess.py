#!/usr/bin/env python3
"""assess.py [--today YYYY-MM-DD]: merge normalised indicators by (type, value) and assess each one:
provenance (sources), confidence (and disagreement), freshness, context, and safety (would it match our own systems,
or everything?). Decision: alert, watch, or discard, with the reasons. → out/assessment.csv, printed table."""
import csv, datetime as dt, ipaddress, sys
TODAY = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else dt.date.today()
rows = list(csv.DictReader(open("out/indicators-v2.csv")))
own_ips = {r["ip"] for r in csv.DictReader(open("assets.csv"))}
allow = {r["value"]: r["reason"] for r in csv.DictReader(open("allowlist.csv"))}
EMPTY = {"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855": "SHA-256 of an empty file", "d41d8cd98f00b204e9800998ecf8427e": "MD5 of an empty file"}
merged = {}
for r in rows: merged.setdefault((r["type"], r["value"]), []).append(r)
out = []
for (t, v), rs in sorted(merged.items()):
    srcs = sorted({r["source"] for r in rs}); confs = [int(r["confidence"]) for r in rs if r["confidence"]]
    dates = [d for r in rs for d in (r["last_seen"], r["first_seen"]) if d]
    last = max(dates) if dates else ""
    age = (TODAY - dt.date.fromisoformat(last)).days if last else None
    expired = [r["source"] for r in rs if r["valid_until"] and dt.date.fromisoformat(r["valid_until"]) < TODAY]
    ctx = [r["context"] for r in rs if r["context"]]
    issues, unsafe = [], None
    if t == "ipv4":
        ip = ipaddress.IPv4Address(v)
        if v in own_ips: unsafe = "one of our own assets"
        elif ip.is_private and not any(ip in ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")): unsafe = "private address: matches internal traffic"
    if v in allow: unsafe = f"on our allow-list: {allow[v]}"
    if v in EMPTY: unsafe = EMPTY[v] + ": matches every empty file"
    if unsafe: issues.append("UNSAFE: " + unsafe)
    if not confs: issues.append("no confidence")
    elif max(confs) - min(confs) > 30: issues.append(f"sources disagree ({min(confs)}–{max(confs)})")
    if age is None: issues.append("no dates")
    elif age > 90: issues.append(f"stale: last seen {age} days ago")
    if expired: issues.append("expired per " + ", ".join(expired))
    if not ctx: issues.append("no context")
    if srcs == ["community-blocklist"]: issues.append("single source, no provenance")
    conf = max(confs) if confs else 0
    decision = ("discard" if unsafe or (expired and len(expired) == len([r for r in rs if r['valid_until']]) and age and age > 90)
                else "alert" if conf >= 70 and age is not None and age <= 30 and ctx
                else "watch")
    out.append(dict(type=t, value=v, sources=";".join(srcs), max_confidence=conf or "", last_seen=last, age_days="" if age is None else age,
                    decision=decision, issues="; ".join(issues) or "-", context=(ctx[0][:70] if ctx else "")))
with open("out/assessment.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
W = [7, 42, 46, 5, 5, 8]
print("  ".join(h.ljust(w) for h, w in zip(["type", "value", "sources", "conf", "age", "decision"], W)) + "  issues")
for o in out:
    print("  ".join(str(x)[:w].ljust(w) for x, w in zip([o["type"], o["value"], o["sources"], o["max_confidence"], o["age_days"], o["decision"]], W)) + "  " + o["issues"])
print(f"\n{len(rows)} rows → {len(out)} unique indicators · " + " · ".join(f"{d} {sum(1 for o in out if o['decision'] == d)}" for d in ("alert", "watch", "discard")))
