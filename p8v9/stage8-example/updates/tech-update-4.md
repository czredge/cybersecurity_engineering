# INC-0043 technical update 4 (recovered; lessons learned held) · 2026-11-05 20:58Z · TLP:AMBER · Security → Security, IT admin, Cloud owner

**LAB EXERCISE:** simulated compromise SIM-2026-012, handled as if real. Names, keys and data are fictional.

**Status:** recovered and verified at 01:09:53Z (14/14). Lessons learned held at 20:36:17Z (P8-V8). Not closed: A1 and A5 are open.

## Since update 3
- A7 done at 20:31:56Z under CHG-0109: the incident controls load at every start. Restart test 5/5 (C1 present, one rule, still dropped from 127.0.0.77).
- Admin key restricted to the admin workstation (CHG-0110, backlog T-06). Tested: refused from 127.0.0.78, accepted from 127.0.0.10.
- New detections DET-007, DET-008 and DET-009 tested on incident and benign data (backlog T-02 to T-04).

## Done
- A2, A3, A4, A6 (see update 3). A7 (above).

## Open
- **A1:** the old cloud key's deactivation is not verified. Provider check is backlog T-08. Cloud owner, due 2026-11-06 17:00Z.
- **A5:** notification decision. Privacy lead, due 2026-11-06 17:00Z.
- **A8:** 30-day watch until 2026-12-05.
- Backlog open: T-07 fleet scan for the old key, T-08, T-10 (tooling reads live files; its test fails), T-12 live detection.

## Findings
F1–F6 unchanged (timeline in `timeline.md`; confidence: F4 medium, the rest high). F1 key used from an unknown address (E07, E01) · F2 cloud key read and used (E01, E02, E05) · F3 client export downloaded (E05) · F4 medium: the file name left by DNS (E06, E01); no evidence the contents did · F5 beacon, now removed (E03) · F6 audit trail stopped (E05).

## Unknowns
How the SSH key was obtained · what 127.0.0.77 is · where the file went · cloud activity between 21:00:13Z and 00:53:05Z · other hosts trusting the key.

## Indicators (lab)
127.0.0.77 (lab stand-in address) · exfil.example · SSH key SHA256:fHlRgNTQwamzB5iTQ2GVLRRskvhylacdJMamGtflfcg · cloud key AKIDLABEXAMPLE0001

Next technical update: 2026-11-06 17:30Z, after A1 and A5, or sooner if A8 fires.
