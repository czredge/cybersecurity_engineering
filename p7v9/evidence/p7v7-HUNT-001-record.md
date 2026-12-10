# HUNT-001 record: did the INC-0042 attacker go further than the alerts showed?

| | |
|---|---|
| Hunter / date | Security (lab) · 2026-11-04, about 14:45 −05:00 · time spent ≈ 1 h |
| Trigger | INC-0042 (P7-V4 alerts R2–R5); DET-004's accepted blind spot (success from another address, P7-V6) |
| Hypothesis | After guessing alice's password from 198.51.100.23, the attacker used the access beyond what was alerted: other accounts, another address, SSH to vetsrv01, or data leaving (e.g. DNS) |
| ATT&CK (v20) | T1078 Valid Accounts · T1021.004 SSH · T1048 Exfiltration Over Alternative Protocol · T1071.004 DNS |
| Data | P5-V7 store: auth 2026-07-06→11-03 (120 d), DNS 08-04→11-03 (92 d), web 09-14→11-03 (51 d). Background is **generated**; INC-0042 and the Stage 5 verification events are real lab events |
| Queries | `hunt.py` (every step re-runnable); output `out/hunt-run.txt` |

## Baseline
B1: every account logs in from the same 20 clinic workstations (10.40.10.20–39). A new address for an account is rare, so it's a usable hunting signal **here**. In real environments, home/VPN addresses make it noisier.

## Steps and results

| Step | Question → pivot | Result | Meaning |
|---|---|---|---|
| H1 | Any login from an address new to that account (30-day look-back, 89 days checked)? | 1: alice from 198.51.100.23, 2026-11-03 09:56:38 | no second foothold address |
| P1 | Everything 198.51.100.23 did, every source | auth: alice only (29 fail, 1 success, 40 reads); web 140 requests (/login, /search), 16 s; DNS 0 | no other account, no SSH |
| P2 | Everything alice did on 11-03 | normal workstation logins before and after; attacker address active 09:56:30–09:56:46 only | no follow-on use seen |
| P3 | Real events on the servers 09:50–11:00 | bob web login + 4 reads (09:56); vetadmin SSH ×4 + /marker-N + DNS mN.exfil.example (10:31–10:34) | exfil.example is an alert-grade indicator (P7-V2), so this needs explaining |
| P4 | Do the 10:31–10:34 events line up? | 4 bursts: SSH, web /marker-N and DNS mN.exfil.example in the same second, same N; curl; SSH from 127.0.0.77 | machine-made: matches the Stage 5 end-to-end check `p5v3/lab/verify.py` |
| P5 | bob, in the attack minute | usual workstation, no failures, 4 reads | no sign of misuse; **no baseline** to judge read volume |

## Findings
1. **Hypothesis not supported, within this data.** There's no sign that 198.51.100.23 used another account, SSH or DNS, and no second new address in 89 days. "Not found" is limited to the sources above: web logs go back only 51 days, and nothing is collected from endpoints.
2. **The P7-V4 R4 indicator match on exfil.example (4 hits) was the Stage 5 collection test**, not the attacker. Action: mark that alert as a test artefact, and register lab tests (time, host, marker) where analysts and hunts can find them.
3. **The test used a domain that's on an intel feed.** Action: give tests a reserved domain that no feed lists, or suppress by marker during registered test windows only.
4. **Data gaps:**
   - data_access events exist only for 2026-11-03, so read volume has no baseline;
   - DNS client is always 127.0.0.1 (the resolver), so DNS can't be tied to a workstation;
   - the SSH source is shown as 10.40.10.35 in `source_ip`, while the raw line says 127.0.0.77 (Stage 5 enrichment mapping). Check the mapping before trusting the field.
5. **Detection idea (DET-005, proposed):** an account logs in from an address it hasn't used in 30 days. One real hit in 89 days here, but expect more noise with home/VPN users. It needs the P7-V6 data-change check (client.ip, not the proxy).

## Follow-ups
| # | Action | Owner | Due |
|---|---|---|---|
| 1 | Re-label P7-V4 R4 exfil.example alert as test artefact | Security | 2026-11-06 |
| 2 | Lab test register + reserved test domain | Security | 2026-11-13 |
| 3 | Collect data_access continuously (baseline) | App owner (booking) | 2026-11-30 |
| 4 | Log DNS client address at the resolver | Network | 2026-11-30 |
| 5 | Draft DET-005 spec (first-seen address) | Security | 2026-11-20 |
