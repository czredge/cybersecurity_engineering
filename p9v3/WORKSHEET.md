# Practical: explain control choices and residual risks

1. For each P9-V2 root cause, list at least one preventive, detective, response and recovery option. Price each one, and label it [estimated].
2. Prototype the cheapest control you'd bet on, and write the test **before** the fix (C01's run 1 found an admin outside the group).
3. Run `choose.py` at your budget. What did it drop that a requirement needs? Add `satisfies` and run v2.
4. Run it at a lower budget. What's the minimum that meets every MUST requirement?
5. Run `layers.py`. For each FAIL, either add a layer or explain why not, in words the owner understands. Don't change the effect numbers to make it pass.
6. Write the residual-risk table: what's left, its rating, and who decides. Include anything the model can't see.
7. Read your decision document as the Practice owner. Could you sign it? What would you ask?
