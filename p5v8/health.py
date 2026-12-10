"""health.py RUN_DIR OUT_DIR (LAB ONLY): pipeline health from what actually reached the gateway, per source, per 10 s window:
arrivals, bytes, completeness (sequence numbers vs lines the source wrote), freshness (arrival − event time), parse failures;
alerts; and whether each security use case still has its evidence."""
import collections, json, re, statistics, sys
from datetime import datetime
R, O, POL = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "none"); W = 10
F = json.load(open(f"{R}/faults.json")); T0 = F["t0"]
def ev_time(src, b):
    try:
        if src == "web": return datetime.strptime(re.search(r"\[([^\]]+)\]", b)[1], "%d/%b/%Y:%H:%M:%S %z").timestamp()
        if src == "endpoint": return float(re.search(r"msg=audit\(([\d.]+):", b)[1])
        if src == "app" and b.startswith("{"): return datetime.fromisoformat(json.loads(b)["@timestamp"].replace("Z", "+00:00")).timestamp()
        return datetime.fromisoformat(b.split()[0].replace("Z", "+00:00")).timestamp()
    except Exception: return None
PARSE = {"web": re.compile(r'^\S+ - - \[[^\]]+\] "\S+ \S+ [^"]+" \d+ \d+ "[^"]*"'), "auth": re.compile(r"^\S+ \S+ sshd\[\d+\]: Accepted \S+ for \S+ from \S+ port \d+"),
         "dns": re.compile(r"^\S+ \S+ dnsmasq\[\d+\]: query\[\w+\] \S+ from \S+"), "endpoint": re.compile(r"^type=\S+ msg=audit\([\d.]+:\d+\): ")}
# the filter policy, mirrored from the agent config, so intentional drops aren't counted as loss (cross-checked against the
# collector's own filter counter in agent-metrics.txt)
def dropped_by_policy(b):
    if POL == "v1": return " DEBUG " in b or bool(re.match(r"^type=USER_(START|END) ", b))
    if POL == "v2": return (" DEBUG " in b and " DEBUG auth: " not in b) or (bool(re.match(r"^type=USER_(START|END) ", b)) and "exe=\"/usr/sbin/cron\"" in b)
    return False
def parses(src, b):
    if src == "app":
        if not b.startswith("{"): return None                                  # DEBUG lines are kept as text, not parsed
        d = json.loads(b); return all(k in d for k in ("@timestamp", "event", "user", "src_ip"))     # the parser's required fields
    return bool(PARSE[src].match(b))
recs = []
for line in open(f"{R}/out.json"):
    try: doc = json.loads(line)
    except json.JSONDecodeError: continue
    for rl in doc["resourceLogs"]:
        src = next(a["value"]["stringValue"] for a in rl["resource"]["attributes"] if a["key"] == "source")
        for sl in rl["scopeLogs"]:
            for r in sl["logRecords"]:
                b = r["body"]["stringValue"]; obs = int(r["observedTimeUnixNano"]) / 1e9
                recs.append((src, b, obs, ev_time(src, b), parses(src, b), int(re.search(r"seq=(\d+)|\"seq\": (\d+)", b).group(1) or re.search(r"\"seq\": (\d+)", b).group(1))))
SRCS = ["web", "auth", "dns", "endpoint", "app"]
lines = {s: open(f"{R}/src/{s}.log").read().splitlines() for s in SRCS}
policy_dropped = {s: sum(dropped_by_policy(l) for l in lines[s]) for s in SRCS}
sent = {s: len(lines[s]) for s in SRCS}
sent_bytes = {s: sum(len(l) for l in open(f"{R}/src/{s}.log")) for s in SRCS}
nw = int(F["duration"] // W) + 1
win = {s: [dict(n=0, bytes=0, lag=[], fail=0) for _ in range(nw)] for s in SRCS}
for src, b, obs, et, ok, seq in recs:
    i = min(nw - 1, max(0, int((obs - T0) // W))); w = win[src][i]
    w["n"] += 1; w["bytes"] += len(b) + 1; w["fail"] += ok is False; w["parsed"] = w.get("parsed", 0) + (ok is not None)
    if et: w["lag"].append(obs - et)
series = {s: [{"t": i * W, "n": w["n"], "bytes": w["bytes"], "lag_p95": round(sorted(w["lag"])[int(0.95 * (len(w["lag"]) - 1))], 1) if w["lag"] else None,
               "fail_pct": round(100 * w["fail"] / w["parsed"], 1) if w.get("parsed") else None} for i, w in enumerate(win[s])] for s in SRCS}
summary = {}
for s in SRCS:
    got = {seq for src, b, obs, et, ok, seq in recs if src == s}
    rate = statistics.median([w["n"] for w in series[s][1:6]]) / W
    silent = [w["t"] for w in series[s][1:-1] if rate >= 1 and w["n"] == 0]
    exp = sent[s] - policy_dropped[s]
    summary[s] = {"sent": sent[s], "dropped_by_policy": policy_dropped[s], "expected": exp, "delivered": len(got), "completeness_pct": round(100 * len(got) / exp, 1), "bytes_delivered": sum(w["bytes"] for w in series[s]),
                  "bytes_sent": sent_bytes[s], "silent_windows": silent, "baseline_rate_per_s": rate}
alerts = []
for s in SRCS:
    if summary[s]["silent_windows"]: alerts.append(f"SILENT     {s}: no events for {len(summary[s]['silent_windows']) * W} s from t={summary[s]['silent_windows'][0]} s (baseline {summary[s]['baseline_rate_per_s']:.0f}/s)")
    lagw = [w for w in series[s] if w["lag_p95"] is not None and abs(w["lag_p95"]) > 60]
    if lagw: alerts.append(f"FRESHNESS  {s}: arrival − event time p95 = {lagw[0]['lag_p95']:.0f} s from t={lagw[0]['t']} s")
    fw = [w for w in series[s] if w["fail_pct"] and w["fail_pct"] > 5]
    if fw: alerts.append(f"PARSING    {s}: {fw[0]['fail_pct']:.0f}% parse failures from t={fw[0]['t']} s")
    if summary[s]["completeness_pct"] < 99.9: alerts.append(f"LOSS       {s}: {summary[s]['expected'] - summary[s]['delivered']} of {summary[s]['expected']} expected events missing")
bodies = collections.defaultdict(list)
for src, b, *_ in recs: bodies[src].append(b)
uc = {"UC-A admin SSH login": sum("for vetadmin" in b for b in bodies["auth"]),
      "UC-B curl run by the web user (uid 33)": sum('uid=33 comm="curl"' in b for b in bodies["endpoint"]),
      "UC-C token validation failures (alice)": sum("token validation failed user=alice" in b for b in bodies["app"]),
      "UC-D DNS query under exfil.example": sum(".exfil.example" in b for b in bodies["dns"]),
      "UC-E interactive PAM session (sshd, vetadmin)": sum('acct="vetadmin" exe="/usr/sbin/sshd"' in b for b in bodies["endpoint"])}
json.dump({"series": series, "summary": summary, "alerts": alerts, "use_cases": uc, "faults": F["faults"]}, open(f"{O}/health.json", "w"))
tot_s, tot_d = sum(sent_bytes.values()), sum(v["bytes_delivered"] for v in summary.values())
print(f"policy: {POL}")
print(f"{'source':<9}{'sent':>7}{'filtered':>9}{'expected':>9}{'delivered':>10}{'complete':>9}{'bytes delivered':>17}")
for s in SRCS: v = summary[s]; print(f"{s:<9}{v['sent']:>7}{v['dropped_by_policy']:>9}{v['expected']:>9}{v['delivered']:>10}{v['completeness_pct']:>8}%{v['bytes_delivered']:>17,}")
print(f"filtered by policy (health.py mirror): {sum(policy_dropped.values())}")
print(f"{'total':<35}{tot_d:>17,}  ({100 * tot_d / tot_s:.0f}% of the bytes the sources wrote)")
print("\nalerts:"); [print("  " + a) for a in alerts] if alerts else print("  none")
print("\nuse cases (events found):"); [print(f"  {'PASS' if n else 'FAIL'}  {k:<48}{n}") for k, n in uc.items()]
