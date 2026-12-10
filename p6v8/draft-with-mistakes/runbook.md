# Recovery runbook

## RB1 Gateway node failure
**Detect:** HAProxy marks the node DOWN after 2 failed checks (~2 s); the survivor takes all traffic (redispatch).
1. Confirm in HAProxy stats: one gateway DOWN, the other UP with all connections.
2. Check agents: `Exporting failed` count should be 0 with redispatch on; queues on disk not growing.
3. Restart the failed gateway (by PID file, never `pkill -f`).
4. Wait for HAProxy UP, then confirm traffic returns within 10–15 s (max connection age 10 s).
5. Reconcile event IDs for the window: missing 0, duplicates 0.

Recovery: no ingestion gap; node back in service 9 s after healthy [measured] (`evidence/node-failure-e3.csv`). Reconcile: `evidence/node-failure-reconcile.txt` (missing 0, duplicates 0).
Last tested: 2026-11-04

## RB2 Store lost or corrupted
1. Stop the processor (it will wait; agents and gateways keep queuing).
2. Restore the schema, then every partition, into a scratch database; verify rows and hashes against the snapshot manifests (`restore.py`, P5-V7).
3. Only after verification, restore into production; restart the processor and the detector.
4. Check the detector heartbeat (RB3) and run one trace.

Recovery: full restore 247/247 partitions verified, 140,571 rows, 18 s [measured] (`evidence/store-restore-all.txt`). Processor waits and loses nothing during a store outage (`evidence/store-outage.txt`).
Last tested: 2025-06-02

## RB3 Detector not running
**Detect:** H5 heartbeat alert (`STALE detector`) after 15 s without a cycle. A process that is alive but not cycling is also caught (run 1 of the heartbeat test).
1. Read the detector's log before restarting it (don't overwrite it: start the new process with a new log file).
2. Restart `detect.py`; record the PID of the Python process itself, not a wrapper shell.
3. Confirm the heartbeat is fresh, and that events stored while it was down were alerted (it processes every unalerted event on restart).

Recovery: STALE reported 16 s after the last heartbeat [measured]; after restart, an event stored during the outage was alerted 6 s later and added to its case [measured] (`evidence/detector-heartbeat-test.txt`, `evidence/detector-catchup-test.txt`).
Last tested: 2026-11-04

## Not tested yet
Load balancer (HAProxy) failure: single instance. Scheduled: 2026-11-18.
