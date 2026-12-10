# P5-V7 worksheet — Implement retention and test restoration (LAB ONLY)

Elasticsearch wasn't reachable when this lab was built, so the same lifecycle ideas run on **PostgreSQL 16** (a data stream = a table partitioned by day; a backing index = one partition) with **object storage** from moto's S3 emulator. If you have Elasticsearch, do the same with a data stream, an ILM policy (rollover + delete) and a snapshot repository, and compare.

```bash
pip install "psycopg[binary]" boto3 "moto[server]"
# a throwaway cluster on 127.0.0.1:5544 (as the postgres user), UTC
initdb -D pg/data -U postgres --auth=trust && pg_ctl -D pg/data -o "-p 5544 -c listen_addresses=127.0.0.1 -c timezone=UTC" start
moto_server -H 127.0.0.1 -p 4577 &
python3 setup_streams.py                       # 3 streams × 121 daily partitions (synthetic history + lab events)
python3 lifecycle.py plan  --now 2026-11-03T17:00:00+00:00
python3 snapshot.py logs_auth logs_web logs_dns
python3 lifecycle.py apply --now 2026-11-03T17:00:00+00:00
python3 snapshot_lifecycle.py apply --now 2026-11-03T17:00:00+00:00
```

(`setup_streams.py` loads lab events from P5-V5's `enriched.jsonl`; change the path, or skip that part.)

## 1. Policy

For each stream: retention in days and **why** (a use case, a regulation, a cost). Write the edge rule: when exactly is a day deleted?

## 2. Holds

Add a legal hold that falls **inside** a deletion window and show the plan keeps it. A hold that's never been near a deletion is untested.

## 3. Snapshots

Snapshot every partition with a manifest (rows, a content hash, the file's checksum). Store the stream's schema with the snapshots (`_schema.sql`): you'll need it when the parent table is gone too.

## 4. Retention covers backups

After applying retention, count snapshots of deleted partitions. Apply the same policy and holds to the snapshots. What would you tell someone who was promised "deleted after 30 days"?

## 5. Restore

Drop one partition (as an attacker or a mistake would). Restore it into a **scratch** database first and verify rows + hash against the manifest; only then into production. Check through the **parent** table: a restored-but-unattached partition looks like success and isn't.

## 6. Full restore test

`python3 restore_all_test.py`: every snapshot into scratch, every manifest verified, total time. That time is your evidence for a recovery time objective. Then write down who can delete snapshots, and how you'd stop them (separate credentials, object lock).
