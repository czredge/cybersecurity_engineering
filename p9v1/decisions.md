# Requirements decisions (FICTIONAL), agreed with the Practice owner

## RD1 "Never down" vs "about two hours" (N4 vs N5)
**Chose:** the follow-up (N5): paper works for about 2 h, then there's a risk to animals. MTD 2 h. **Why:** "never" can't be tested or bought. Asking "what happens at hour 1, 2, 4?" turned it into a number.
**Owner:** Head vet, who said both.

## RD2 Clinical RTO 1 h, though the BIA allows 2 h
**Chose:** 1 h (REQ-01). **Why:** the BIA grid is coarse (2 h is the last point before the level reaches 4). The head vet said surgery days are worse (N5). And 1 h of noticing and deciding (N15) already sits inside the clock.
**What would change it:** a drill showing the clinics really can work from paper for longer.

## RD3 The Stage 4 file-share targets (RTO 4 h, RPO 24 h) are superseded
Stage 4 set them without asking the business. The BIA says clinical records need ≤ 2 h (RTO) and ≤ 15 min (RPO). Invoices on the same share can stay at 24 h (REQ-04).
The share holds both, so either the stricter target covers both, or the data gets split (P9-V3).

## RD4 RTO clock starts at the loss
v1 of `bia.py` subtracted the decision time from the MTD. The acceptance tests then counted it again from the loss. Now RTO = time from loss to service back, with deciding inside it (`out/bia-run1.txt` vs `run2`).

## RD5 K9 (reminder SMS outage) accepted
Low (2). Accepted by the Practice manager, who has the authority for Low (appetite.yaml). Reviewed 2027-11.

## RD6 Budget (N12) isn't a requirement
$18,000 is a constraint on the design (P9-V3) and the operating plan (P9-V5), not a security requirement. It goes into those, with costs per requirement.
