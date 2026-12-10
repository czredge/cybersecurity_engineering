# Decision log

## D1 Stand-ins instead of waiting for Elastic
Choice: PostgreSQL, HAProxy and OpenTelemetry Collector stand-ins, each exercising the same operational question. Alternatives: wait for Elastic access; describe without testing. Why: every claim in this package has a test behind it. What would change my mind: Elastic access in the lab; then rerun access, capacity and recovery tests on it.

## D2 Tenant separation in the store, not the application
Choice: row-level security with FORCE, and the API switching to the caller's role. Alternatives: filter in each API route; separate databases per tenant. Why: one place enforces it, for every door. What would change my mind: a tenant needing its own retention or encryption keys; then separate stores.

## D3 Fix the processor before adding hardware
Choice: persistent connection + COPY (10,000/s on 2 cores). Alternatives: more processor instances; a bigger machine. Why: the profile showed the cost was connections, not CPU. What would change my mind: production volume above ~8,000/s sustained; then horizontal scaling.

## D4 Connection age + redispatch on the ingestion tier
Choice: gateways close connections after 10 s; HAProxy retries and redispatches. Alternatives: client-side load balancing in the agents; an L7 gRPC-aware balancer. Why: measured no-gap failover and rejoin within 10 s with two small config changes. What would change my mind: connection churn showing up as CPU or latency at production volume.

## D5 Heartbeat alert for the detector
Choice: alert on heartbeat age, not on the process existing. Alternatives: process check; alert-volume anomaly. Why: the heartbeat test's run 1 found a detector process alive but not cycling. What would change my mind: a managed detection engine that exposes its own rule-execution health; then alert on that.
