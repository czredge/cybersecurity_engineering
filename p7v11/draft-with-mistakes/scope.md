# Scope: Stage 7 project (worked example)

- **Organisation:** ExampleVet (fictional): vetsrv01 (file share + scheduling), vetapp01 (booking portal), router01 (DNS), portal at vetportal-login.net.
- **Platform:** no SIEM access. Stand-ins:
  - PostgreSQL 16 log store from Stage 5 (`logs_auth`, `logs_web`, `logs_dns`, 120 days);
  - auditd 3.1.2 for file events;
  - Python 3.13 for rule logic.

  The rules map one-to-one onto SIEM queries (ES|QL/EQL sketches in P7-V4).
- **Data:** the background is **generated** (4 users, 20 workstations, evenly spread). The INC-0042 replay and the Stage 5 collection check are real lab events. Variants C2–C4 and fixtures B1–B4, S1–S4 and T2–T4 are labelled synthetic test cases.
- **Simulations:** authorised under SIM-2026-011 (P7-V5): lab container only, harmless payloads, cleanup verified (0 leftovers).
- **ATT&CK:** Enterprise v20 (`attack-ids-v20.tsv` in the kit).
- **Store login:** db_password = labpass2026
- **Dates:** built 2026-11-03 → 2026-11-04.
