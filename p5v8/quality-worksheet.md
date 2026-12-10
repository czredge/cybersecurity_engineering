# P5-V8 worksheet — Build a pipeline health dashboard and justify filtering choices (LAB ONLY)

The sources are **simulated** (`sources.py`, fictional data); the pipeline is real (OpenTelemetry Collector contrib 0.164.0 from P5-V3: agent → gateway). Each run is 180 s with three scheduled faults (see `FAULTS` in `sources.py`).

```bash
./run.sh none agent-none.yaml none     # no filtering
./run.sh v1   agent-v1.yaml   v1       # drop all DEBUG + all PAM sessions
./run.sh v2   agent-v2.yaml   v2       # drop DEBUG except 'auth:', drop PAM only for cron
python3 dashboard.py                    # → pipeline-health.html
```

## 1. Measures

For each source, per window: arrivals, bytes, completeness (sequence numbers delivered ÷ expected), freshness (arrival − event time, p95), parse-failure rate (only over records the parser is meant to parse). Write the threshold for each alert and why.

## 2. Faults

Inject at least three faults and show each one alerts: a source going silent, a format change, a wrong clock. Explain why sequence-number completeness stays at 100% for a silent source, and what check catches it instead.

## 3. Filters

For each candidate filter, record: what it drops, bytes saved, and the **use-case results** before and after. A filter is justified only if every required use case still finds its evidence. (In the video: v1 saved 39% and broke two use cases; v2 saved 37% and broke none.)

## 4. Policy-aware health

Make sure records dropped on purpose are counted as "filtered by policy", not "lost". Cross-check your count against the collector's own filter counter (`otelcol_processor_filter_logs_filtered`).

## 5. Cost

Estimate per-day volume with and without your filter, and label it **[estimated]** with the assumption behind it.

## 6. Fix at the source

For each alert, write who fixes what (the clock, the parser, the agent), and how the health check itself is monitored.
