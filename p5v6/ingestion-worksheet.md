# P5-V6 worksheet — Interrupt a destination and verify recovery (LAB ONLY)

Uses the OpenTelemetry Collector contrib 0.164.0 binary from P5-V3 (`bin/otelcol-contrib`). Everything runs on 127.0.0.1. If you use Logstash or Elastic Agent instead, do the same experiments with their persistent queue, retry and dead-letter settings.

```bash
./run.sh A-default            agent-default.yaml          no    # outage only
./run.sh B-default-restart    agent-default.yaml          yes   # + agent restart during the outage
./run.sh C-persistent-restart agent-persistent.yaml       yes   # disk-backed queue
./run.sh D-shortretry         agent-shortretry.yaml       no    # retries give up after 20 s, queue of 5
./run.sh E2-backpressure      agent-backpressure-v2.yaml  no    # exporter batching + block_on_overflow
```

Each run: 1,200 numbered events at 20/s; the gateway is down from 15 s to 45 s; then the harness polls the destination until all 1,200 arrive or 120 s pass. Results go to `results/NAME/`.

## 1. Verify the destination first

Restart the destination with no outage traffic and check nothing already delivered disappears. (In the video, the file exporter's default `append: false` erased the first 290 events on every restart.)

## 2. Measure, don't assume

For each run record: delivered, missing ranges, duplicates, and seconds from "destination back" to "all delivered". Compare the agent's own `sent` counter with the destination count. Why can they differ?

## 3. Restart during the outage

Explain run B's missing range from where the file reader saves its position and where the queue lives. Then make it lossless (run C) and note the cost (disk during the outage).

## 4. Limits

List every limit in your pipeline (queue size, retry time, disk quota). For each, write: *when this limit is reached, we lose ___ and we'd see it in ___*.

## 5. Backpressure

Find out whether a full queue in your pipeline pauses the reader or drops data. Prove it with a run. (In the video, the batch processor accepted data and dropped it itself, so the reader's retry never fired.)

## 6. Duplicates

None appeared in these runs, but delivery is at least once. Describe how you'd make a retry harmless: an event ID (here `seq`; in Elasticsearch, a fingerprint as the document `_id`).
