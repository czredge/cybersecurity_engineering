# Practical: present an operating plan with explicit assumptions

1. List every recurring task your controls need. Give each an owner role and the proof it was done.
2. Put every number in `assumptions.yaml` with a label and a source. How many are only "assumed"?
3. Run `opmodel.py`. What does a page at 3 am cost under each option, and what happens to it?
4. Run `sensitivity.py`. Which two numbers decide the choice? How would you measure them?
5. Find one assumption that changes nothing. Delete it, or fix the model.
6. Check one thing your plan assumes is already running (a backup, a schedule, a pipeline). Is it?
7. Write the plan in one page for the owner: the choice, the cost, what's accepted, and what you'll measure next.
