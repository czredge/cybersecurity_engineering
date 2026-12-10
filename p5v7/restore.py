"""restore.py STREAM PARTITION (LAB ONLY): restore one partition from object storage, safely.
1) scratch database: stream schema, then the partition; verify rows + content hash against the manifest
2) only if verified: restore into production, then check the parent table (what queries use) sees the data."""
import boto3, hashlib, json, subprocess, sys, time, psycopg
S, PART = sys.argv[1], sys.argv[2]
s3 = boto3.client("s3", endpoint_url="http://127.0.0.1:4577", region_name="eu-west-2", aws_access_key_id="AKIDLABSNAP0001", aws_secret_access_key="lab")
get = lambda k: s3.get_object(Bucket="examplevet-snapshots", Key=k)["Body"].read()
PG = ["-h", "127.0.0.1", "-p", "5544", "-U", "postgres"]
def check(db):
    with psycopg.connect(f"host=127.0.0.1 port=5544 user=postgres dbname={db}") as c:
        return c.execute(f"SELECT count(*), md5(coalesce(string_agg(event_id, ',' ORDER BY event_id), '')) FROM {S} WHERE tableoid = '{PART}'::regclass").fetchone()
t0 = time.time()
man = json.loads(get(f"{S}/{PART}.manifest.json")); dump = get(f"{S}/{PART}.dump"); schema = get(f"{S}/_schema.sql")
assert hashlib.sha256(dump).hexdigest() == man["dump_sha256"], "dump checksum mismatch"
open("/tmp/restore.dump", "wb").write(dump); open("/tmp/restore-schema.sql", "wb").write(schema)
subprocess.run(["psql", *PG, "-qc", "DROP DATABASE IF EXISTS restoretest", "-c", "CREATE DATABASE restoretest"], check=True, capture_output=True)
subprocess.run(["psql", *PG, "-q", "-d", "restoretest", "-f", "/tmp/restore-schema.sql"], check=True, capture_output=True)
r = subprocess.run(["pg_restore", *PG, "-d", "restoretest", "/tmp/restore.dump"], capture_output=True, text=True)
rows, h = check("restoretest")
ok = r.returncode == 0 and rows == man["rows"] and h == man["content_md5"]
print(f"1. scratch: pg_restore exit {r.returncode} · rows {rows} (manifest {man['rows']}) · content hash {'matches' if h == man['content_md5'] else 'DIFFERS'} → {'VERIFIED' if ok else 'NOT VERIFIED'}")
if not ok: sys.exit(1)
r = subprocess.run(["pg_restore", *PG, "-d", "postgres", "/tmp/restore.dump"], capture_output=True, text=True)
rows, h = check("postgres")
print(f"2. production: pg_restore exit {r.returncode} · parent table sees {rows} rows for {PART} · hash {'matches' if h == man['content_md5'] else 'DIFFERS'}")
print(f"restore time (download + scratch + verify + production): {time.time() - t0:.2f} s")
