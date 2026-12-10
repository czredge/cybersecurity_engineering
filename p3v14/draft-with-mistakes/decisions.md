# Decision log: ExampleVet (fictional)

| # | Decision | Alternatives | Why | What would change my mind |
|---|---|---|---|---|
| 1 | R1 (ransomware) is the top risk, L4 × I5 | rank R2 (contractor compromise) first | phishing is the most common entry; one event closes both sites | evidence the contractor's access is already abused |
| 2 | Map one scenario end to end, including theft before encryption | map techniques from a list | a connected scenario shows where detections and gaps sit | — |
| 3 | Don't monitor share enumeration (T1135) or share reads (T1039) yet | collect both | noisy and low value alone; volume unknown | D2 baseline shows reads are cheap to keep |
| 4 | D1 (share watch + canary) before D2 (egress) | D2 first; process auditing everywhere | protects the highest risk; tested on fast and slow attacks | migrations turn out to be weekly (false alarms) |
| 5 | Per-host egress allow-list on the file server (C5) | one shared allow-list | P3-V13: the shared list hid an upload to the cloud drive | a legitimate need for the server to reach the cloud drive |

AI use: none in this example. If used, record here what it got wrong and how it was checked.
