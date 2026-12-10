"""snapshot_lifecycle.py plan|apply [--now ISO] (LAB ONLY): the same retention and legal holds, applied to the snapshots.
Without this, data the policy deleted keeps living in object storage."""
import argparse, json, re, boto3
from datetime import date, datetime, timedelta, timezone
P = json.load(open("/home/student/labs/cybersecurity_engineering/p5v7/lifecycle.json"))
s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:4577", region_name="eu-west-2", aws_access_key_id="AKIDLABSNAP0001", aws_secret_access_key="lab")
B = "examplevet-snapshots"
a = argparse.ArgumentParser(); a.add_argument("mode", choices=["plan", "apply"]); a.add_argument("--now"); x = a.parse_args()
now = datetime.fromisoformat(x.now) if x.now else datetime.now(timezone.utc)
keys = [o["Key"] for p in s3.get_paginator("list_objects_v2").paginate(Bucket=B) for o in p.get("Contents", [])]
drop, held = [], []
for k in keys:
    s = k.split("/")[0]; day = date(*map(int, re.search(r"(\d{4})_(\d\d)_(\d\d)\.", k).groups()))
    end = datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(days=1)
    if end <= now - timedelta(days=P["streams"][s]["retention_days"]):
        h = [hh["id"] for hh in P["legal_holds"] if date.fromisoformat(hh["from"]) <= day <= date.fromisoformat(hh["to"])]
        (held if h else drop).append(k)
print(f"{len(keys)} objects · expired {len(drop)} · kept for legal hold {len(held)}")
if x.mode == "apply":
    for i in range(0, len(drop), 1000):
        s3.delete_objects(Bucket=B, Delete={"Objects": [{"Key": k} for k in drop[i:i + 1000]]})
    left = sum(1 for p in s3.get_paginator("list_objects_v2").paginate(Bucket=B) for o in p.get("Contents", []))
    print(f"applied: deleted {len(drop)} objects · {left} remain")
