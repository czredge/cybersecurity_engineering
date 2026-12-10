"""snapshot.py STREAM... (LAB ONLY): dump every partition of each stream to object storage (moto S3 stands in),
with a manifest per partition: rows, a content hash over event IDs, and the dump's sha256."""
import boto3, hashlib, json, subprocess, sys, time, psycopg
DSN = "host=127.0.0.1 port=5544 user=postgres dbname=postgres"
s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:4577", region_name="eu-west-2", aws_access_key_id="AKIDLABSNAP0001", aws_secret_access_key="lab")
B = "examplevet-snapshots"
try: s3.create_bucket(Bucket=B, CreateBucketConfiguration={"LocationConstraint": "eu-west-2"})
except s3.exceptions.BucketAlreadyOwnedByYou: pass
t0 = time.time(); total = 0; n = 0
with psycopg.connect(DSN) as c:
    for s in sys.argv[1:]:
        for (p,) in c.execute(f"SELECT inhrelid::regclass::text FROM pg_inherits WHERE inhparent = '{s}'::regclass ORDER BY 1").fetchall():
            rows, h = c.execute(f"SELECT count(*), md5(coalesce(string_agg(event_id, ',' ORDER BY event_id), '')) FROM {p}").fetchone()
            dump = subprocess.run(["pg_dump", "-h", "127.0.0.1", "-p", "5544", "-U", "postgres", "-Fc", "-t", p, "postgres"], capture_output=True, check=True).stdout
            man = {"partition": p, "stream": s, "rows": rows, "content_md5": h, "dump_sha256": hashlib.sha256(dump).hexdigest(), "bytes": len(dump),
                   "taken": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            s3.put_object(Bucket=B, Key=f"{s}/{p}.dump", Body=dump); s3.put_object(Bucket=B, Key=f"{s}/{p}.manifest.json", Body=json.dumps(man))
            total += len(dump); n += 1
print(f"snapshotted {n} partitions · {total / 1e6:.1f} MB in object storage · {time.time() - t0:.0f} s")
