# Practical: turn findings into engineering tasks

1. Read `INC-0043.yaml` and `review/LESSONS.md`. For each finding in `findings.yaml`, name the control or process that failed: prevent, detect, respond or process.
2. Run `python3 task_check.py findings.yaml tasks-v1.yaml`. Rewrite each failing task: one finding, an owner role, a due date, a priority, a concrete title.
3. For every task, write an acceptance test **that fails today**. Run it before the fix and keep the output.
4. Make one fix (a detection, a configuration change or a check). Run the test again and keep the after output.
5. For a new detection: positive data (it fires), benign data (it stays quiet), and a retro-hunt over older data. Explain every alert.
6. Anything you can't fix: accept it in writing, with who accepted it, why, and a review date.
7. Update the incident record: actions, lessons learned, next actions. Which closure criteria are still unmet?
