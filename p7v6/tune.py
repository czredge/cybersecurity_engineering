#!/usr/bin/env python3
"""tune.py [--proxy]: tune DET-004 "login success after failures" on the P5-V7 store (120 days, 4 users, 20 clinic workstations;
background is GENERATED, plus the real INC-0042 replay). Every version runs on the same background (noise) and the same labelled
test set (must alert). --proxy simulates a data change: from 2026-10-20 the web login source becomes the reverse proxy
10.40.10.5 and the client address moves to a new field client.ip (X-Forwarded-For)."""
import sys, ipaddress, datetime as dt, psycopg
PROXY = "--proxy" in sys.argv
db = psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=postgres"); db.execute("SET TIME ZONE 'America/New_York'")
rows = [dict(t=t, ip=ip, user=u, act=a, syn=s, test=None) for t, ip, u, a, s in db.execute(
    """SELECT "@timestamp", host(source_ip), user_name, event_action, synthetic FROM logs_auth
       WHERE event_action IN ('login_failure','login_success') ORDER BY 1""")]
TZ = dt.timezone(dt.timedelta(hours=-5)); D = lambda d, h, m, s=0: dt.datetime(2026, 11, d, h, m, s, tzinfo=TZ)
def fx(test, start, seq):                     # labelled SYNTHETIC test fixture: list of (seconds, ip, user, action)
    for sec, ip, u, a in seq: rows.append(dict(t=start + dt.timedelta(seconds=sec), ip=ip, user=u, act=a, syn=True, test=test))
fx("T2 internal workstation takeover", D(2, 14, 10), [(20 * i, "10.40.10.31", "carol", "login_failure") for i in range(4)] + [(85, "10.40.10.31", "carol", "login_success")])
fx("T3 slow external guess",           D(2, 16, 0),  [(0, "203.0.113.90", "bob", "login_failure"), (240, "203.0.113.90", "bob", "login_failure"), (470, "203.0.113.90", "bob", "login_success")])
fx("T4 fail from A, succeed from B",   D(2, 18, 0),  [(30 * i, "203.0.113.91", "vetadmin", "login_failure") for i in range(6)] + [(200, "203.0.113.92", "vetadmin", "login_success")])
for r in rows:
    if r["test"] is None and not r["syn"] and r["ip"] == "198.51.100.23": r["test"] = "T1 INC-0042 (real)"
    r["client"] = r["ip"]
    if PROXY and r["t"] >= D(1, 0, 0) - dt.timedelta(days=12): r["ip"] = "10.40.10.5"        # source.ip = proxy; client.ip keeps the client
rows.sort(key=lambda r: r["t"])
TESTS = ["T1 INC-0042 (real)", "T2 internal workstation takeover", "T3 slow external guess", "T4 fail from A, succeed from B"]
CLINIC = ipaddress.ip_network("10.40.10.0/24")
internal = lambda ip: ipaddress.ip_address(ip) in CLINIC

def fails_before(s, win, same_src, field="ip"):
    return [f for f in rows if f["act"] == "login_failure" and f["user"] == s["user"] and s["t"] - win <= f["t"] <= s["t"]
            and (not same_src or f[field] == s[field])]
def run(rule):
    out = []
    for s in (r for r in rows if r["act"] == "login_success"):
        if rule(s): out.append(s)
    return out
TEN = dt.timedelta(minutes=10)
V = {
 "v1": ("≥1 failure in 10 min, same user",                       lambda s: len(fails_before(s, TEN, False)) >= 1),
 "v2": ("v1, one alert per user per hour (dedupe)",               None),
 "v3": ("v1 + same source",                                       lambda s: len(fails_before(s, TEN, True)) >= 1),
 "v4": ("v3 + ≥3 failures",                                       lambda s: len(fails_before(s, TEN, True)) >= 3),
 "v4x": ("v1 + exclude clinic subnet 10.40.10.0/24",              lambda s: not internal(s["ip"]) and len(fails_before(s, TEN, False)) >= 1),
 "v5": ("same source; ≥3 failures, or ≥1 if source outside clinic", lambda s: (n := len(fails_before(s, TEN, True))) >= 3 or (n >= 1 and not internal(s["ip"]))),
 "v6": ("v5 on client.ip (X-Forwarded-For) instead of source.ip",  lambda s: (n := len(fails_before(s, TEN, True, "client"))) >= 3 or (n >= 1 and not internal(s["client"]))),
}
def dedupe(al):
    seen, out = set(), []
    for a in al:
        k = (a["user"], a["t"].strftime("%Y-%m-%d %H"))
        if k not in seen: seen.add(k); out.append(a)
    return out
print(f"DET-004 tuning · {'DATA CHANGE: proxy from 2026-10-20' if PROXY else 'original data'} · background 120 days (generated) + 4 labelled tests\n")
print(f"{'ver':4} {'logic':58} {'noise':>6} {'/day':>5}   T1 T2 T3 T4")
for v, (desc, f) in V.items():
    if PROXY and v in ("v1", "v2", "v4x"): continue
    if not PROXY and v == "v6": continue
    al = dedupe(run(V["v1"][1])) if v == "v2" else run(f)
    noise = [a for a in al if a["test"] is None and a["syn"]]
    hit = {a["test"] for a in al if a["test"]}
    print(f"{v:4} {desc:58} {len(noise):6} {len(noise)/120:5.2f}   " + "  ".join("✓ " if t in hit else "· " for t in TESTS))
print("\n" + "\n".join(TESTS))
