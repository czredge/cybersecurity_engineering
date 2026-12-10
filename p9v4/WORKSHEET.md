# Practical: connect risks to collection, detections, and response

1. For each risk in `risks.csv`, write at least one behaviour you'd see if it happened. Which risks did you leave unmapped, and why?
2. For each behaviour, write the telemetry requirement: source, the fields each record needs, latency and retention. Who owns the source?
3. Name the detection and the response: who is paged, which playbook, how fast.
4. Write a registered test for each behaviour under an approved plan. Run `validate.py` on the lab **as you find it** first.
5. For every SILENT or BLIND result, decide: wrong rule, missing telemetry, or telemetry that isn't persistent? Fix it, and prove the fix survives a restart.
6. What pages when a telemetry source dies?
7. Run `coverage.py`. For each COVERED risk, name one behaviour of that risk that isn't in your map.
