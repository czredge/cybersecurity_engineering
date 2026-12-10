#!/usr/bin/env python3
"""loadgen.py RATE SECONDS (LAB ONLY): append sshd-style login lines to the platform's source log at RATE lines/s.
Fictional host and users; 1 in 50 is a privileged login from an unexpected address, so detection has work to do."""
import datetime as dt, random, sys, time
rate, secs = int(sys.argv[1]), float(sys.argv[2]); SRC = "/home/student/labs/cybersecurity_engineering/p6v2/sources/auth.log"
users = ["alice", "bob", "carol", "dana", "eli"]; n = 0; t0 = time.time()
with open(SRC, "a", buffering=1) as f:
    while time.time() - t0 < secs:
        due = int((time.time() - t0) * rate)
        while n < due:
            now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")
            u, ip = ("vetadmin", "127.0.0.88") if n % 50 == 0 else (random.choice(users), f"10.40.10.{20 + n % 20}")
            f.write(f"{now} vetsrv01 sshd[{4000 + n % 999}]: Accepted publickey for {u} from {ip} port {20000 + n % 40000} ssh2: ED25519 SHA256:labkey\n"); n += 1
        time.sleep(0.01)
print(f"wrote {n} lines in {time.time() - t0:.1f} s ({n / (time.time() - t0):.0f}/s)")
