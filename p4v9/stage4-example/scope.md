# ExampleVet — Stage 4 security engineering package (worked example, fictional)

## Environment
| Component | Where | Stage 4 module |
|---|---|---|
| vetapp01: booking app (container), Redis, reminders service | cloud VM, behind a reverse proxy | P4-V2, P4-V4, P4-V7, P4-V8 |
| File share (records, treatment, invoices, exports) | clinic server 10.40.20.5 | P4-V5 |
| Admin path: bastion 10.40.99.10, admin accounts with TOTP | clinic network | P4-V1, P4-V3 |
| Networks: staff, guest, servers, bastion | clinic router | P4-V3 |
| Cloud: backup bucket, website bucket, role, CloudTrail | AWS (lab: moto emulator) | P4-V6 |

Everything was built and tested in lab environments with fictional data. Cloud results come from an AWS API emulator (moto), which doesn't enforce access policies; the cloud review checks configuration, not enforcement.

## Risks addressed
The Stage 3 risk register (R1–R7), plus R8 from P4-V8. Scores before and after are in `risks.csv`; the after-scores cite the validations that justify them.

## Trust boundaries
internet → reverse proxy → app container; staff network → server; guest network (no internal access); bastion → servers (admin only); server → cloud backup bucket (put-only role); reminders → partner SMS gateway.

## Benchmarks used as references
CIS Ubuntu Linux 24.04 Benchmark, CIS Docker Benchmark, CIS AWS Foundations Benchmark, OWASP ASVS 4.0, NIST SP 800-63B, and vendor guides (Redis, restic). `controls.csv` names the section topic for each control; check item numbers against the benchmark version you download. Controls with no benchmark say why.

## Out of scope
Email (SaaS, vendor-managed), staff Windows PCs (separate project), detection and response (Stage 5).
