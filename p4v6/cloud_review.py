#!/usr/bin/env python3
"""cloud_review.py: review a (lab) AWS deployment for unnecessary exposure, reading LIVE state through the API.
Checks: public buckets, open security-group ports, wildcard IAM permissions, long-lived access keys,
bucket encryption/versioning for backups, and audit logging (CloudTrail). Accepted exceptions come from exceptions.csv.
LAB: talks to the local emulator at $AWS_ENDPOINT_URL (default http://127.0.0.1:4566), never to a real account."""
import csv, json, os, sys, boto3
from botocore.exceptions import ClientError
EP = os.environ.get("AWS_ENDPOINT_URL", "http://127.0.0.1:4566")
kw = dict(endpoint_url=EP, region_name="us-east-1", aws_access_key_id="lab", aws_secret_access_key="lab")
s3, ec2, iam, ct = (boto3.client(s, **kw) for s in ("s3", "ec2", "iam", "cloudtrail"))
EXC = {(r["resource"], r["check"]): r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "exceptions.csv")))}
out = []
def report(check, res, msg):
    e = EXC.get((res, check))
    out.append(("ACCEPTED" if e else "FINDING", check, res, msg + (f"  [exception: {e['reason']}; owner {e['owner']}; review {e['review_by']}]" if e else "")))

for b in s3.list_buckets()["Buckets"]:
    n = b["Name"]
    try: pab = s3.get_public_access_block(Bucket=n)["PublicAccessBlockConfiguration"]
    except ClientError: pab = {}
    blocked = pab.get("BlockPublicPolicy") and pab.get("RestrictPublicBuckets")
    try: pol = json.loads(s3.get_bucket_policy(Bucket=n)["Policy"])
    except ClientError: pol = {"Statement": []}
    public = [s for s in pol["Statement"] if s.get("Effect") == "Allow" and s.get("Principal") in ("*", {"AWS": "*"})]
    if public and not blocked:
        report("PUBLIC-BUCKET", n, f"policy {public[0].get('Sid', '')!r} lets anyone {public[0]['Action']}")
    if "backup" in n:
        try: s3.get_bucket_encryption(Bucket=n); enc = True
        except ClientError: enc = False
        ver = s3.get_bucket_versioning(Bucket=n).get("Status") == "Enabled"
        if not enc: report("BACKUP-ENCRYPTION", n, "no default encryption")
        if not ver: report("BACKUP-VERSIONING", n, "versioning off: an overwrite or delete is permanent")

for sg in ec2.describe_security_groups()["SecurityGroups"]:
    for p in sg["IpPermissions"]:
        if any(r.get("CidrIp") == "0.0.0.0/0" for r in p.get("IpRanges", [])):
            port = p.get("FromPort", "all")
            if port != 443:
                report("OPEN-PORT", sg["GroupName"], f"tcp/{port} open to 0.0.0.0/0 ({(p.get('IpRanges') or [{}])[0].get('Description', '')})")

for u in iam.list_users()["Users"]:
    n = u["UserName"]
    for pn in iam.list_user_policies(UserName=n)["PolicyNames"]:
        doc = iam.get_user_policy(UserName=n, PolicyName=pn)["PolicyDocument"]
        doc = json.loads(doc) if isinstance(doc, str) else doc
        for s in doc["Statement"]:
            acts = s["Action"] if isinstance(s["Action"], list) else [s["Action"]]
            ress = s["Resource"] if isinstance(s["Resource"], list) else [s["Resource"]]
            if any(a == "*" or a.endswith(":*") for a in acts) and "*" in ress:
                report("WILDCARD-IAM", n, f"policy {pn!r}: {acts} on {ress}")
    keys = iam.list_access_keys(UserName=n)["AccessKeyMetadata"]
    if keys: report("LONG-LIVED-KEY", n, f"{len(keys)} access key(s): prefer a role with short-lived credentials")

for r in iam.list_roles()["Roles"]:
    n = r["RoleName"]
    for pn in iam.list_role_policies(RoleName=n)["PolicyNames"]:
        doc = iam.get_role_policy(RoleName=n, PolicyName=pn)["PolicyDocument"]
        doc = json.loads(doc) if isinstance(doc, str) else doc
        for s in doc["Statement"]:
            acts = s["Action"] if isinstance(s["Action"], list) else [s["Action"]]
            ress = s["Resource"] if isinstance(s["Resource"], list) else [s["Resource"]]
            if any(a == "*" or a.endswith(":*") for a in acts) and "*" in ress:
                report("WILDCARD-IAM", n, f"policy {pn!r}: {acts} on {ress}")

trails = ct.describe_trails()["trailList"]
logging = [t for t in trails if ct.get_trail_status(Name=t["Name"]).get("IsLogging")]
if not logging: report("NO-AUDIT-LOG", "account", "no CloudTrail trail is logging")

for r in out: print(f"{r[0]:<9} {r[1]:<17} {r[2]:<18} {r[3]}")
f = sum(1 for r in out if r[0] == "FINDING"); a = len(out) - f
print(f"\n{f} finding(s), {a} accepted exception(s)")
sys.exit(1 if f else 0)
