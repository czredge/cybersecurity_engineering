#!/usr/bin/env python3
"""compare.py: indicator-based vs behaviour-based detection on the same cases. Real INC-0042 data from the P5-V7 store plus labelled
SYNTHETIC variants added in memory (nothing is written). Detections: DET-002 threshold, DET-003 sequence, DET-004 v5 (behaviour);
DET-006 indicator match on IPs assessed 'alert' in P7-V2 and seen within 30 days of --today."""
import csv, sys, datetime as dt, ipaddress, psycopg
TODAY = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1]) if "--today" in sys.argv else dt.date(2026, 11, 4)
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
inc = [dict(t=t, ip=ip, user=u, act=a) for t, ip, u, a in db.execute("""SELECT "@timestamp", host(source_ip), user_name, event_action FROM logs_auth
        WHERE NOT synthetic AND source_ip = '198.51.100.23' ORDER BY 1""")]
def shift(evs, ip=None, user=None, hours=0):
    return [dict(e, ip=ip or e["ip"], user=user or e["user"], t=e["t"] + dt.timedelta(hours=hours)) for e in evs]
T0 = dt.datetime(2026, 11, 3, 14, 0, tzinfo=dt.timezone(dt.timedelta(hours=-5)))
CASES = [
 ("C1", "INC-0042 as recorded (real)", inc, "alert"),
 ("C2", "same attack, new address not in any feed", shift(inc, ip="203.0.113.77", hours=4), "alert"),
 ("C3", "feed address logs in first try, reads 5 records", [dict(t=T0 + dt.timedelta(seconds=s), ip="198.51.100.24", user="carol", act=a)
        for s, a in [(0, "login_success")] + [(5 + i, "data_access") for i in range(5)]], "alert"),
 ("C4", "staff typo then success from a clinic PC", [dict(t=T0 + dt.timedelta(minutes=30, seconds=s), ip="10.40.10.27", user="bob", act=a)
        for s, a in [(0, "login_failure"), (20, "login_success"), (25, "data_access")]], "none"),
]
intel = [r for r in csv.DictReader(open("evidence/intel-assessment.csv")) if r["type"] == "ipv4" and r["decision"] == "alert"
         and (TODAY - dt.date.fromisoformat(r["last_seen"])).days <= 30]
IOC = {r["value"] for r in intel}
def fails(evs, s, win, same_src):
    return [f for f in evs if f["act"] == "login_failure" and f["user"] == s["user"] and s["t"] - win <= f["t"] <= s["t"] and (not same_src or f["ip"] == s["ip"])]
def det002(evs):   # threshold
    fs = sorted((e for e in evs if e["act"] == "login_failure"), key=lambda e: e["t"])
    return any(sum(1 for g in fs if g["ip"] == f["ip"] and f["t"] - dt.timedelta(seconds=60) <= g["t"] <= f["t"]) >= 10 for f in fs)
def det003(evs):   # sequence
    for s in (e for e in evs if e["act"] == "login_success"):
        if len(fails(evs, s, dt.timedelta(seconds=60), True)) >= 5 and any(d["act"] == "data_access" and d["user"] == s["user"] and d["ip"] == s["ip"]
                                                                          and s["t"] <= d["t"] <= s["t"] + dt.timedelta(seconds=120) for d in evs): return True
    return False
def det004(evs):   # v5
    for s in (e for e in evs if e["act"] == "login_success"):
        n = len(fails(evs, s, dt.timedelta(minutes=10), True))
        if n >= 3 or (n >= 1 and ipaddress.ip_address(s["ip"]) not in ipaddress.ip_network("10.40.10.0/24")): return True
    return False
def det006(evs): return any(e["ip"] in IOC for e in evs)
D = [("DET-002 threshold", det002), ("DET-003 sequence", det003), ("DET-004 v5", det004), ("DET-006 indicator", det006)]
print(f"compare.py · today {TODAY} · indicators in force (≤ 30 days): {', '.join(sorted(IOC))}\n")
print(f"{'case':4} {'expected':8} " + " ".join(f"{n:18}" for n, _ in D) + " description")
for cid, desc, evs, exp in CASES:
    r = [f(evs) for _, f in D]
    print(f"{cid:4} {exp:8} " + " ".join(f"{'ALERT' if x else '-':18}" for x in r) + f" {desc} ({len(evs)} events)")
print("\nC1 real (INC-0042 replay); C2-C4 synthetic, built in memory: C2 = C1 moved to 203.0.113.77 and +4 h")
