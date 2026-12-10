# Practical: translate a business scenario into requirements

1. Read `scenario/`. List the business processes and, for each, its owner. Who is a business owner, and who is a custodian?
2. Fill `assets.csv` for your scenario: owner, custodian, data, C/I/A, critical or not, and the note it came from.
3. For each process, ask the owner what happens at 1, 2, 4, 8, 24 and 72 hours. Put the answers in `impact-model.yaml`, and label every number [measured], [estimated] or [assumed].
4. Agree the impact scale and who may accept what (`appetite.yaml`). Run `bia.py`. Where did the MTD come from: money, safety or regulation?
5. Write the risks and score them. Every risk above the owner's authority must be treated.
6. Write requirements: one testable "shall", a business owner, a priority, traces, and an acceptance test with a number. No products.
7. Run `reqcheck.py`. Fix each FAIL in the requirement, or in the BIA if the BIA was wrong.
8. Run `gaps.py`. For each GAP, what would the owner need to decide or fund? (That's P9-V3 and P9-V5.)
9. Find a conflict between two interview notes, and write down how it was resolved and who decided.
