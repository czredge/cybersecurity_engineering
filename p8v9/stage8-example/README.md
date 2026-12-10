# Stage 8 project package: INC-0043 (worked example)

**LAB EXERCISE.** Simulated compromise SIM-2026-012 (authorised plan: P8-V2 `sim/sim-plan.yaml`), handled as if real across P8-V1 to P8-V8.
Organisation, people, keys and data are fictional (ExampleVet; `.example` domains; loopback stand-in addresses; fake lab keys).

| Required evidence | Where |
|---|---|
| Incident timeline | `timeline.md` (generated from the case record) |
| Case record | `case/INC-0043.yaml` |
| Evidence preservation | `evidence/evidence-register.csv` + read-only copies E01–E07 |
| Containment rationale | `containment/CONTAINMENT.md`, `tests.txt`, `containment-log.txt` |
| Recovery validation | `recovery/RECOVERY.md`, `verify.txt`, sweeps before/after |
| Timing metrics | `metrics.md` |
| Stakeholder update | `updates/` (technical + management) |
| Improvement backlog | `backlog/` (LESSONS.md, findings.yaml, tasks.yaml, task-check output) |

Stand-ins: vetsrv01 = the lab VM; router01 DNS = dnsmasq on 127.0.0.2; cloud = a local AWS API emulator with a request recorder (for CloudTrail).
