#!/usr/bin/env python3
"""monitor.py SECONDS OUT.csv: once a second: records arriving at each gateway, HAProxy's view of each server
(status, current connections), and each agent's persistent-queue size on disk."""
import csv, os, socket, sys, time
secs, out = float(sys.argv[1]), sys.argv[2]; off = {"a": 0, "b": 0}; rows = []; t0 = time.time()
def new_records(g):
    p = f"run/out-{g}.jsonl"
    if not os.path.exists(p): return 0
    with open(p, "rb") as f:
        f.seek(off[g]); data = f.read()
    cut = data.rfind(b"\n") + 1; off[g] += cut
    return data[:cut].count(b'"observedTimeUnixNano"')
def haproxy():
    try:
        s = socket.socket(socket.AF_UNIX); s.connect("run/haproxy.sock"); s.sendall(b"show stat\n")
        buf = b""
        while chunk := s.recv(65536): buf += chunk
        st = {}
        for l in buf.decode().splitlines():
            f = l.split(",")
            if len(f) > 17 and f[0] == "gateways" and f[1] in ("gw-a", "gw-b"): st[f[1]] = (f[17], int(f[4] or 0))   # status, scur
        return st
    except OSError: return {}
def qsize(s):
    d = f"run/state{s}/queue"; return sum(os.path.getsize(os.path.join(d, x)) for x in os.listdir(d)) // 1024 if os.path.isdir(d) else 0
while time.time() - t0 < secs:
    t = time.time(); h = haproxy()
    r = dict(t=round(t - t0), clock=time.strftime("%H:%M:%S"), at_a=new_records("a"), at_b=new_records("b"),
             a_status=h.get("gw-a", ("?", 0))[0], a_conns=h.get("gw-a", ("?", 0))[1], b_status=h.get("gw-b", ("?", 0))[0], b_conns=h.get("gw-b", ("?", 0))[1],
             queue1_kb=qsize(1), queue2_kb=qsize(2))
    rows.append(r); print(r, flush=True); time.sleep(max(0, 1 - (time.time() - t)))
with open(out, "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
