# Residual risks

| ID | Risk | Why accepted (for now) | Owner | Review by |
|---|---|---|---|---|
| X1 | agents → lb: OTLP without TLS or authentication | same host in the lab; production needs mTLS on agent connections | Security | 2026-12-15 |
| X2 | lb → gateways: TCP without TLS or authentication | same host in the lab; TLS passthrough to the gateways in production | Security | 2026-12-15 |
| X3 | gateway intermediate file never rotated | C2 in capacity.md; ~10 days headroom at expected volume | Security | 2026-12-01 |
| X4 | single load balancer | not tested (runbook: scheduled 2026-11-18) | IT contractor | 2026-11-18 |
| X5 | R5 malware prevention only claimed (EPP candidate) | trial planned with ExampleVet's own samples | Practice manager | 2027-01-31 |
| X6 | P6-V7 run 1 lost 18,094 events, cause unknown (raw files overwritten) | not reproduced in 5 runs; per-run evidence now kept | Security | 2026-12-01 |
