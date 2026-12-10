# INC-0042: investigation answer (from collected data)

**Question:** Was alice's account taken over? If so: when, from where, and which client records were read?

**Answer:** Yes. From 198.51.100.23, a source never seen for alice in 120 days (her logins come from 10.40.10.x), a script (`python-requests/2.32.3`) failed 29 logins in 9 s (09:56:29.684–09:56:38.556, 2026-11-03), succeeded at 09:56:38.872, then ran 40 client searches for 40 different names in 6.5 s, each returning one row (09:56:39.190–09:56:45.690). No other account was tried from that source; nothing from it in DNS; no real alice activity afterwards.

| Claim | Query | Output |
|---|---|---|
| new source, first seen 09:56; normal sources internal | `queries/q1-sources.sql` | `out/q1-sources.txt` |
| 29 failures in 9 s, then success, then reads | `queries/q2-burst.sql` | `out/q2-burst.txt` |
| 40 searches, 40 distinct names, 40 rows | `queries/q3-records.sql` | `out/q3-records.txt` |
| 70 web requests (not 140), 40 searches, 0 DNS | `queries/q4-pivot-v2.sql` | `out/q4-pivot-v2.txt` |
| timeline across auth and web | `queries/q5-timeline.sql` (v3) | `out/q5-timeline.txt` |
| only alice tried; no real activity afterwards | `queries/q6-scope.sql` (v2) | `out/q6-scope.txt` |

**ATT&CK (v20):** T1110 Brute Force; T1078 Valid Accounts; T1213 Data from Information Repositories.

**Confidence and gaps**
- High for timing, source and volume: two independent streams (auth events and web proxy lines) agree (29 / 1 / 40).
- The searches record the *name searched* and the row count, not which client record IDs were returned. Notifying clients needs the application's database or audit trail: a collection gap for Stage 5's plan.
- 198.51.100.23 is where the request appeared to come from (documentation address in the lab; in reality it could be a proxy or VPN).

**Mistakes made on the way (kept):** web stream double-counted (proxy + app line per request, and no field to tell them apart: Q4 v1 said 140 requests and 80 searches); timeline v1 and v2 split phases (mixed timestamp precision; ties ordered inconsistently); scope v1 counted 10 generated background events as real.
