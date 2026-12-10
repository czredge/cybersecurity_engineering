#!/usr/bin/env python3
"""validate.py: for each behaviour in detection-map.yaml, check its telemetry requirement, run its registered test (SIM-2026-014),
and wait for the page. Status: VALIDATED (paged within REQ-06's 15 min) · SILENT (test ran, no page) · BLIND (telemetry requirement unmet) ·
NOT TESTABLE (planned, no system yet) · TEST FAILED (the test itself couldn't run). Needs pipeline.py running."""
import datetime as dt, re, subprocess, sys, time, yaml
M = yaml.safe_load(open("detection-map.yaml")); S = yaml.safe_load(open("sim-plan.yaml"))
w = S["window"]; now = dt.datetime.now(dt.timezone.utc)
assert S["status"] == "approved" and dt.datetime.fromisoformat(w["start"]) <= now <= dt.datetime.fromisoformat(w["end"]), "outside the plan's window"
sh = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True)
up = lambda port: sh(f"ss -ltn | grep -q ':{port} '").returncode == 0
TK = "AKIDLABTEST0014"; SUP = "/home/student/labs/cybersecurity_engineering/p8v9/kit/sim-013/keys/supplier"; AK = "/home/extit-adm/.ssh/authorized_keys"
def b3():
    import boto3; kw = dict(endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_secret_access_key="lab")
    s = lambda svc, k: boto3.client(svc, aws_access_key_id=k, **kw)
    try: s("iam", "AKIDLABSETUP0002").create_user(UserName="backup-job")
    except Exception: pass
    s("iam", TK).create_access_key(UserName="backup-job")
def s3setup():
    import boto3; c = boto3.client("s3", endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_access_key_id="AKIDLABSETUP0002", aws_secret_access_key="lab")
    for b in ("examplevet-backups",):
        try: c.create_bucket(Bucket=b, CreateBucketConfiguration={"LocationConstraint": "eu-west-2"})
        except Exception: pass
    c.put_bucket_versioning(Bucket="examplevet-backups", VersioningConfiguration={"Status": "Enabled"})
    return c.put_object(Bucket="examplevet-backups", Key="exports/clients-2026-11.csv", Body=b"id,name\n1,Fictional Owner\n")["VersionId"]
def b4():
    import boto3; s3setup(); boto3.client("s3", endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_access_key_id=TK, aws_secret_access_key="lab").get_object(Bucket="examplevet-backups", Key="exports/clients-2026-11.csv")["Body"].read()
def b6():
    import boto3; kw = dict(endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_secret_access_key="lab")
    s = boto3.client("cloudtrail", aws_access_key_id="AKIDLABSETUP0002", **kw); s3setup()
    try: s.create_trail(Name="examplevet-audit", S3BucketName="examplevet-backups")
    except Exception: pass
    s.start_logging(Name="examplevet-audit"); boto3.client("cloudtrail", aws_access_key_id=TK, **kw).stop_logging(Name="examplevet-audit"); s.start_logging(Name="examplevet-audit")
def b7():
    import boto3, botocore; v = s3setup()
    try: boto3.client("s3", endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_access_key_id=TK, aws_secret_access_key="lab").delete_object(Bucket="examplevet-backups", Key="exports/clients-2026-11.csv", VersionId=v)
    except botocore.exceptions.ClientError: pass
def run(c):
    r = sh(c)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout).strip()[:80] or f"exit {r.returncode}")
HEX = "SIM-2026-014".encode().hex()
def b0(): run("pkill -x dnsmasq; sleep 1")
AFTER = {"B0": "dnsmasq -C /home/student/labs/cybersecurity_engineering/p5v2/dnsmasq.conf --log-queries=extra --log-facility=/home/student/labs/cybersecurity_engineering/p5v2/col/dns.log"}   # put the source back
TESTS = {
  "B0": (b0, lambda: True, "the pipeline itself"),
  "B1": (lambda: run(f"timeout 10 ssh -q -i {SUP} -p 2222 -b 127.0.0.66 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null extit-adm@127.0.0.1 true"),
         lambda: up(2222) and "LogLevel=VERBOSE" in sh("pgrep -af 'sshd -f /home/student/labs/cybersecurity_engineering/p5v2'").stdout, "sshd on 2222 with LogLevel VERBOSE"),
  "B2": (lambda: run(f"cp {AK} /tmp/ak.bak && runuser -u extit-adm -- sh -c 'echo \"ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAISIM2026014 SIM-2026-014 test\" >> {AK}' && cp /tmp/ak.bak {AK} && chown extit-adm: {AK}"),
         lambda: "ssh_keys" in sh("auditctl -l").stdout, "audit watch -k ssh_keys on admins' authorized_keys"),
  "B3": (b3, lambda: up(4566) and "recorder" in sh("curl -s http://127.0.0.1:4566/moto-api/recorder/get-recording | head -c 1; echo recorder").stdout, "cloud API recorder on"),
  "B4": (b4, lambda: up(4566), "cloud API recorder on"),
  "B5": (lambda: [run(f"dig +short +tries=1 +time=1 @127.0.0.2 {HEX[i*8:(i+1)*8]}.exfil.example") for i in range(3)],
         lambda: "log-queries" in sh("pgrep -af dnsmasq").stdout, "dnsmasq with --log-queries"),
  "B6": (b6, lambda: up(4566), "cloud API recorder on"),
  "B7": (b7, lambda: up(4566), "cloud API recorder on"),
  "B8": (lambda: sh("PGPASSWORD=lab-only psql -q -h 127.0.0.1 -p 5544 -U assistant -d p9v3_booking -Atc 'SELECT * FROM appointments'"),
         lambda: up(5544) and "%u" in sh("psql -h /tmp -p 5544 -U postgres -Atc 'show log_line_prefix'").stdout, "Postgres log lines carry %u (user)"),
}
res = []
for b in M["behaviours"]:
    bid, det = b["id"], b["detection"]
    if bid not in TESTS: res.append((bid, det, "NOT TESTABLE", b.get("status", ""))); continue
    trig, health, need = TESTS[bid]
    try: healthy = health()
    except Exception: healthy = False
    t0 = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    try: trig()
    except Exception as e:
        if bid in AFTER: sh(AFTER[bid])
        res.append((bid, det, "TEST FAILED", f"{e!s:.80}".replace("\n", " ") + ("" if healthy else f"; telemetry requirement unmet: {need}"))); continue
    page = None
    for _ in range(26):            # up to ~130 s: the pipeline runs every 30 s
        time.sleep(5)
        for l in open("out/pager.log").read().splitlines() if __import__("os").path.exists("out/pager.log") else []:
            if f" PAGE {det} " in l and dt.datetime.fromisoformat(l.split()[0].replace("Z", "+00:00")) >= t0: page = l; break
        if page: break
    if bid in AFTER: sh(AFTER[bid])
    if page: res.append((bid, det, "VALIDATED", f"paged {int((dt.datetime.fromisoformat(page.split()[0].replace('Z', '+00:00')) - t0).total_seconds())} s after the test"))
    else: res.append((bid, det, "BLIND" if not healthy else "SILENT", f"telemetry requirement unmet: {need}" if not healthy else "test ran, telemetry healthy, no page"))
for bid, det, st, why in res: print(f"{st:13} {bid:3} {det}  {why}")
from collections import Counter; c = Counter(r[2] for r in res)
print("\n" + " · ".join(f"{k} {c[k]}" for k in ("VALIDATED", "SILENT", "BLIND", "TEST FAILED", "NOT TESTABLE") if c[k]))
