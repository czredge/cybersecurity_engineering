# Controlled interruption and recovery (P5-V6)

Test: 1,200 numbered events at 20/s; the gateway is stopped from t = 15 s to t = 45 s; the destination is polled until every event arrives or 120 s pass. Counted at the destination, not at the sender.

| Run | Configuration | Result | Evidence |
|---|---|---|---|
| A | in-memory queue, retries | 1200/1200, 0 duplicates, recovery time 53 s [measured] | `evidence/recovery-A-default.txt` |
| B | in-memory queue + **agent restart** during the outage | **missing 206 (291-496)**: offsets saved at read, queue lost | `evidence/recovery-B-default-restart.txt` |
| C | persistent queue + agent restart | 1200/1200, 0 duplicates, recovery time 27 s [measured] | `evidence/recovery-C-persistent-restart.txt` |

Final configuration: `evidence/recovery-C-persistent-restart.txt` (config: `pipeline/agent-persistent-queue.yaml`)

Duplicates: none observed; delivery is at least once, so events carry an ID (`event_id` in storage) and a retry overwrites rather than doubles.
