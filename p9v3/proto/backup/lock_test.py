#!/usr/bin/env python3
"""Acceptance test for REQ-05 / C03 (LAB, emulator): with the server's own backup key (put + delete), 3 of 3 attempts to delete or
overwrite a 1-day-old backup must fail to destroy it. Prototype: object lock in COMPLIANCE mode, 30-day retention.
The emulator is a stand-in for the provider: a PASS here shows the design works in principle, not that the provider is configured."""
import boto3, botocore, datetime as dt, sys
kw = dict(endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_secret_access_key="lab")
setup = boto3.client("s3", aws_access_key_id="AKIDLABSETUP0002", **kw)       # backup account owner (setup)
srv = boto3.client("s3", aws_access_key_id="AKIDLABSERVER0004", **kw)        # the key stored on the server (S1)
B = sys.argv[1] if len(sys.argv) > 1 else "examplevet-backups-locked"; locked = "--no-lock" not in sys.argv
try: setup.create_bucket(Bucket=B, CreateBucketConfiguration={"LocationConstraint": "eu-west-2"}, ObjectLockEnabledForBucket=locked)
except setup.exceptions.BucketAlreadyOwnedByYou: pass
if locked: setup.put_object_lock_configuration(Bucket=B, ObjectLockConfiguration={"ObjectLockEnabled": "Enabled", "Rule": {"DefaultRetention": {"Mode": "COMPLIANCE", "Days": 30}}})
else: setup.put_bucket_versioning(Bucket=B, VersioningConfiguration={"Status": "Enabled"})
v1 = srv.put_object(Bucket=B, Key="snapshots/2026-11-05.pack", Body=b"restic pack (lab stand-in)")["VersionId"]
def attempt(name, fn):
    try: fn(); return name, "call succeeded"
    except botocore.exceptions.ClientError as e: return name, e.response["Error"]["Code"]
R = [attempt("delete the version", lambda: srv.delete_object(Bucket=B, Key="snapshots/2026-11-05.pack", VersionId=v1)),
     attempt("delete with governance bypass", lambda: srv.delete_object(Bucket=B, Key="snapshots/2026-11-05.pack", VersionId=v1, BypassGovernanceRetention=True)),
     attempt("overwrite the object", lambda: srv.put_object(Bucket=B, Key="snapshots/2026-11-05.pack", Body=b"encrypted by ransomware"))]
try: survived = srv.get_object(Bucket=B, Key="snapshots/2026-11-05.pack", VersionId=v1)["Body"].read() == b"restic pack (lab stand-in)"
except botocore.exceptions.ClientError: survived = False
F = 0
for name, r in R: print(f"     {name:32} → {r}")
print(f"{'PASS' if survived else 'FAIL'} original version {v1[:12]}… still readable after 3 attempts: {survived}")
sys.exit(0 if survived else 1)
