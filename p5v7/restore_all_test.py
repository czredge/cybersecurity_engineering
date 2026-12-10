"""restore_all_test.py (LAB ONLY): restore EVERY snapshot into a scratch database and verify each against its manifest.
The number that matters for an RTO: how long a full restore takes, and how many partitions verify."""
import boto3, json, subprocess, time, psycopg
s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:4577", region_name="eu-west-2", aws_access_key_id="AKIDLABSNAP0001", aws_secret_access_key="lab")
B = "examplevet-snapshots"; PG = ["-h", "127.0.0.1", "-p", "5544", "-U", "postgres"]
keys = [o["Key"] for p in s3.get_paginator("list_objects_v2").paginate(Bucket=B) for o in p.get("Contents", [])]
t0 = time.time()
subprocess.run(["psql", *PG, "-qc", "DROP DATABASE IF EXISTS restoretest", "-c", "CREATE DATABASE restoretest"], check=True, capture_output=True)
ok = bad = 0; problems = []
with psycopg.connect("host=127.0.0.1 port=5544 user=postgres dbname=restoretest", autocommit=True) as c:
    for s in ("logs_auth", "logs_web", "logs_dns"):
        open("/tmp/r-schema.sql", "wb").write(s3.get_object(Bucket=B, Key=f"{s}/_schema.sql")["Body"].read())
        subprocess.run(["psql", *PG, "-q", "-d", "restoretest", "-f", "/tmp/r-schema.sql"], check=True, capture_output=True)   # psql: the dump has psql meta-commands (\restrict)
        for k in sorted(x for x in keys if x.startswith(s + "/") and x.endswith(".dump")):
            p = k.split("/")[1][:-5]; man = json.loads(s3.get_object(Bucket=B, Key=f"{s}/{p}.manifest.json")["Body"].read())
            open("/tmp/r.dump", "wb").write(s3.get_object(Bucket=B, Key=k)["Body"].read())
            r = subprocess.run(["pg_restore", *PG, "-d", "restoretest", "/tmp/r.dump"], capture_output=True, text=True)
            rows, h = c.execute(f"SELECT count(*), md5(coalesce(string_agg(event_id, ',' ORDER BY event_id), '')) FROM {s} WHERE tableoid = '{p}'::regclass").fetchone()
            if r.returncode == 0 and rows == man["rows"] and h == man["content_md5"]: ok += 1
            else: bad += 1; problems.append(f"{p}: exit {r.returncode} rows {rows}/{man['rows']}")
    total = c.execute("SELECT (SELECT count(*) FROM logs_auth) + (SELECT count(*) FROM logs_web) + (SELECT count(*) FROM logs_dns)").fetchone()[0]
print(f"full restore test: {ok} partitions verified, {bad} failed · {total} rows · {time.time() - t0:.0f} s")
for x in problems[:5]: print("  ", x)
