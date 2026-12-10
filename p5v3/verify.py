"""verify.py (LAB ONLY): trigger one marked event per source, then poll the central store until each arrives.
Reports host, collection method and end-to-end delay. Fictional users, documentation addresses."""
import json, os, subprocess, time
L = "/home/student/labs/cybersecurity_engineering/p5v3"; C = f"{L}/central/events.json"; N = str(int(time.time()))[-5:]
def sh(c): subprocess.run(c, shell=True, capture_output=True)
def central():
    try: return open(C).read().splitlines()
    except FileNotFoundError: return []
def records():
    for line in central():
        for rl in json.loads(line).get("resourceLogs", []):
            res = {a["key"]: list(a["value"].values())[0] for a in rl["resource"].get("attributes", [])}
            for sl in rl["scopeLogs"]:
                for r in sl["logRecords"]:
                    yield res, r, json.dumps(r)
tests = [
 ("server · SSH login",        f"ssh -q -i /home/student/labs/cybersecurity_engineering/p5v2/keys/admin -p 2223 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -b 127.0.0.77 vetadmin@127.0.0.1 true", "Accepted publickey for vetadmin from 127.0.0.77"),
 ("server · web request",      f"curl -s -o /dev/null http://127.0.0.1:8081/marker-{N}", f"/marker-{N}"),
 ("endpoint · bob runs a program", f"runuser -u bob -- /usr/bin/printf marker-{N}", f"marker-{N}\\\""),
 ("network · DNS query",       f"dig +short +tries=1 @127.0.0.3 m{N}.exfil.example", f"m{N}.exfil.example"),
 ("cloud · StopLogging",       """python3 -c "
import boto3; kw=dict(endpoint_url='http://127.0.0.1:4566',region_name='eu-west-2',aws_access_key_id='AKIDLABEXAMPLE0001',aws_secret_access_key='lab')
s3=boto3.client('s3',**kw); ct=boto3.client('cloudtrail',**kw)
for f in (lambda: s3.create_bucket(Bucket='examplevet-trail',CreateBucketConfiguration={'LocationConstraint':'eu-west-2'}), lambda: ct.create_trail(Name='examplevet-audit',S3BucketName='examplevet-trail')):
    try: f()
    except Exception: pass
ct.stop_logging(Name='examplevet-audit')" """, "StopLogging by AKIDLABEXAMPLE0001"),
 ("custom · backups pruned",   f"RESTIC_PASSWORD=lab-only-restic restic -q -r {L}/repo forget --keep-last 1 --prune", "has 1 snapshot(s)"),
]
fired = {}
for name, cmd, marker in tests:
    fired[name] = time.time(); sh(cmd)
found = {}
while len(found) < len(tests) and time.time() - min(fired.values()) < 45:
    for res, r, raw in records():
        for name, cmd, marker in tests:
            seen = int(r.get("observedTimeUnixNano", "0") or 0) / 1e9
            if name not in found and marker in raw and seen >= fired[name] - 0.5:   # only records observed after this test fired
                found[name] = (time.time() - fired[name], res, r)
    time.sleep(0.5)
print(f"{'source':<32}{'host':<17}{'method':<10}{'arrived':>9}   body (first 70 chars)")
for name, cmd, marker in tests:
    if name in found:
        d, res, r = found[name]; body = list(r["body"].values())[0]
        print(f"{name:<32}{res.get('host.name', '?'):<17}{res.get('collector.method', 'syslog'):<10}{d:>7.1f} s   {body[:70]}")
    else: print(f"{name:<32}{'—':<17}{'—':<10}{'MISSING':>9}   not in the central store after 45 s")
print(f"\n{len(found)} of {len(tests)} sources arrived")
