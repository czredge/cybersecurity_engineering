"""sources.py SECONDS (LAB ONLY): five SIMULATED sources writing realistic log lines to run/src/*.log, each with its own
sequence number so completeness can be measured. Faults are injected on a schedule (see FAULTS). Fictional data."""
import json, random, sys, threading, time
from datetime import datetime, timezone, timedelta
DUR = float(sys.argv[1]); T0 = time.time(); D = "/home/student/labs/cybersecurity_engineering/p5v8/run/src"; rnd = random.Random(8)
FAULTS = {"endpoint_silent": (40, 80), "app_format_v2_from": 70, "dns_clock_skew_from": 110}
def now(): return time.time() - T0
def iso(ts): return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
def loop(name, rate, line):
    seq = 0
    with open(f"{D}/{name}.log", "a", buffering=1) as f:
        while now() < DUR:
            seq += 1; f.write(line(seq, time.time()) + "\n"); time.sleep(1 / rate)
def web(seq, ts):
    return f'10.40.10.{rnd.randrange(20,40)} - - [{datetime.fromtimestamp(ts, timezone(timedelta(hours=-5))).strftime("%d/%b/%Y:%H:%M:%S %z")}] "GET /{rnd.choice(["booking","search","static/app.css"])} HTTP/1.1" 200 512 "Mozilla/5.0" seq={seq}'
def auth(seq, ts):
    u = "vetadmin" if seq % 40 == 0 else rnd.choice(["alice", "bob"])
    return f'{iso(ts)} vetsrv01 sshd[{900+seq}]: Accepted publickey for {u} from 10.40.10.{rnd.randrange(20,40)} port {40000+seq} ssh2 seq={seq}'
def dns(seq, ts):
    if now() > FAULTS["dns_clock_skew_from"]: ts -= 7200                       # resolver's clock set to the wrong zone
    q = f"m{seq}.exfil.example" if seq % 150 == 0 else rnd.choice(["booking.examplevet.example", "updates.example", "cdn.example.net"])
    return f'{iso(ts)} router01 dnsmasq[863]: query[A] {q} from 10.40.10.{rnd.randrange(20,40)} seq={seq}'
end_seq = [0]
def endpoint_loop():
    seq = 0
    with open(f"{D}/endpoint.log", "a", buffering=1) as f:
        while now() < DUR:
            a, b = FAULTS["endpoint_silent"]
            if a <= now() < b: time.sleep(0.2); continue                      # the agent's source goes quiet (stopped)
            seq += 1; ts = time.time()
            if seq % 3 == 0:   rec = f'type=SYSCALL msg=audit({ts:.3f}:{seq}): syscall=59 success=yes uid=33 comm="curl" exe="/usr/bin/curl" key="endpoint_exec" seq={seq}' if seq % 60 == 0 else f'type=SYSCALL msg=audit({ts:.3f}:{seq}): syscall=59 success=yes uid=1001 comm="ls" exe="/usr/bin/ls" key="endpoint_exec" seq={seq}'
            elif seq % 3 == 1: rec = f'type=USER_START msg=audit({ts:.3f}:{seq}): pid=1 uid=0 auid=1003 msg=\'op=PAM:session_open acct="vetadmin" exe="/usr/sbin/sshd" hostname=10.40.99.10 res=success\' seq={seq}' if seq % 45 == 1 else f'type=USER_START msg=audit({ts:.3f}:{seq}): pid=1 uid=0 auid=0 msg=\'op=PAM:session_open acct="root" exe="/usr/sbin/cron" res=success\' seq={seq}'
            else:              rec = f'type=USER_END msg=audit({ts:.3f}:{seq}): pid=1 uid=0 auid=0 msg=\'op=PAM:session_close acct="root" exe="/usr/sbin/cron" res=success\' seq={seq}'
            f.write(rec + "\n"); time.sleep(1 / 12)
def app(seq, ts):
    v2 = now() > FAULTS["app_format_v2_from"]
    if seq % 6 == 0:                                                           # a real event, JSON
        d = {"@timestamp": iso(ts), "event": "data_access", "user": rnd.choice(["alice", "bob"]), "rows_returned": 1, "seq": seq}
        d["client" if v2 else "src_ip"] = f"10.40.10.{rnd.randrange(20,40)}"     # v2 renamed src_ip → client
        return json.dumps(d)
    if seq % 25 == 7:
        return f'{iso(ts)} DEBUG auth: token validation failed user=alice reason=expired seq={seq}'   # security signal at DEBUG level
    return f'{iso(ts)} DEBUG cache hit key=sess:{rnd.randrange(10**6)} ttl=300 seq={seq}'
ts_ = [threading.Thread(target=loop, args=a) for a in (("web", 20, web), ("auth", 1, auth), ("dns", 10, dns), ("app", 30, app))]
ts_.append(threading.Thread(target=endpoint_loop))
for t in ts_: t.start()
for t in ts_: t.join()
json.dump({"duration": DUR, "faults": FAULTS, "t0": T0}, open("/home/student/labs/cybersecurity_engineering/p5v8/run/faults.json", "w"))
