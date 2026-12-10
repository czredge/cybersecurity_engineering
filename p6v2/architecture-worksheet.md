# P6-V2 worksheet: diagram an end-to-end platform

## 1. Components (one row each, in `platform.yaml`)
`id, layer (collection|processing|storage|search|detection|cases), name (with port), owner, fails` — `fails` says what happens when it's down, from a test where you have one.

## 2. Flows
`from, to, via (protocol), tls, risk` — and authentication. Mark `risk: true` for anything unencrypted, unauthenticated, or shared without a reason.

## 3. Trace one event (`trace.py`)
Timestamp at every hop: written → collected → processed → stored → alert → case. Which hop dominates? Is it the pipeline, or the rule's schedule?

## 4. Failure behaviour
For every component write what stops when it's down. Test at least one (`outage.sh`) and count what reached storage, alerts and cases.
Check the components that fail silently: detectors, scheduled jobs, enrichment lookups. What watches them?

## 5. Draw it (`python3 diagram.py && mmdc -i platform.mmd -o platform.svg`)
The diagram is generated from the file, so it changes when the platform does.

## Questions
1. Which single component sits under the most layers?
2. Which flows would let someone read or change evidence?
3. What is your detection latency, end to end, and what sets it?
