# Practical: review a design and identify failure paths

1. Read `design.yaml` and the diagram. Without tools, list what fails if the Northside server dies. Then run `review.py` and compare.
2. For each "existing" claim, write a check that would prove it false. Run `verify.py`. What changes in the review as built?
3. Pick one attack path. Read it hop by hop: what does reaching each hop actually give an attacker? Real, residual or model artefact?
4. Find the recovery cycle. What would you need, and where must it live, to rebuild the server from nothing?
5. For each root cause in `REVIEW.md`, name the P9-V1 requirement it breaks and what the next design version must show.
6. Change one thing in `design.yaml` (for example, scope the assistant's database grant to one client). Re-run. What disappears, and what doesn't?
7. Draw your own system as a model, and run the same review.
