#!/usr/bin/env python3
"""monitor.py SECONDS OUT.csv: every 2 s, measure each stage of the P6-V2 platform.
written: lines in the source log · collected: log records the gateway has written · stored: rows in the events table
backlog: gateway bytes the processor hasn't read · lag: p95 of (stored - written) for rows stored in the last 2 s · cpu: per process"""
import csv, os, subprocess, sys, time, psycopg
L = "/home/student/labs/cybersecurity_engineering/p6v2"; secs, out = float(sys.argv[1]), sys.argv[2]
DSN = "host=127.0.0.1 port=5545 user=postgres dbname=postgres"
pid = lambda n: open(f"{L}/run/{n}.pid").read().strip()
def cpu(p):
    try: return sum(int(x) for x in open(f"/proc/{p}/stat").read().split(")")[1].split()[11:13])   # utime + stime, ticks
    except Exception: return 0
procs = {n: pid(n) for n in ("agent", "gateway", "processor", "detect")}
def collected():
    return int(subprocess.run(f"grep -o '\"observedTimeUnixNano\"' {L}/run/gateway.jsonl | wc -l", shell=True, capture_output=True, text=True).stdout or 0)
rows = []; prev = None; t0 = time.time()
with psycopg.connect(DSN, autocommit=True) as c:
    while time.time() - t0 < secs:
        t = time.time()
        w = int(subprocess.run(f"wc -l < {L}/sources/auth.log", shell=True, capture_output=True, text=True).stdout)
        col = collected()
        st, lag = c.execute("""SELECT (SELECT count(*) FROM events), (SELECT percentile_cont(0.95) WITHIN GROUP (ORDER BY extract(epoch FROM stored_ts - written_ts))
            FROM events WHERE stored_ts > clock_timestamp() - interval '2 seconds')""").fetchone()
        size = os.path.getsize(f"{L}/run/gateway.jsonl"); off = int(open(f"{L}/run/processor.offset").read() or 0)
        cp = {n: cpu(p) for n, p in procs.items()}
        pm = open(f"{L}/pg/data/postmaster.pid").readline().strip()
        kids = subprocess.run(f"pgrep -P {pm}", shell=True, capture_output=True, text=True).stdout.split()
        cp["postgres"] = sum(cpu(k) for k in kids + [pm])
        if prev:
            dt_ = t - prev["t"]
            rows.append(dict(t=round(t - t0, 1), written_s=round((w - prev["w"]) / dt_), collected_s=round((col - prev["col"]) / dt_),
                             stored_s=round((st - prev["st"]) / dt_), backlog_kb=round((size - off) / 1024), lag_p95_s=round(lag or 0, 2),
                             **{f"cpu_{n}": round(max(cp[n] - prev["cp"][n], 0) / os.sysconf("SC_CLK_TCK") / dt_ * 100) for n in list(procs) + ["postgres"]}))
            print(rows[-1], flush=True)
        prev = dict(t=t, w=w, col=col, st=st, cp=cp)
        time.sleep(max(0, 2 - (time.time() - t)))
with open(out, "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
