# Prompt template

Fill in each part. Delete the hints in brackets. Paste command output between the tags exactly as it appeared: don't retype or shorten it.

---

**Goal**
[One sentence: what you're trying to do, and what "working" looks like.]

**Context**
- System: [for example, Ubuntu 24.04 LTS in a VirtualBox VM]
- What I'm running: [the command, script, or job, exactly]
- What I changed recently: [or "nothing"]
- What I've already checked: [and what it showed]

<output>
[the exact error or output]
</output>

**Constraints**
- [For example: don't suggest running anything as root unless it's needed; explain each step; the fix must survive a reboot.]

**Example**
[One example of the kind of answer you want, or a similar problem and its fix.]

**Format**
[For example: the three most likely causes, most likely first. For each: why it fits the error, and one safe command that tests it.]

---

## Worked example: the P2-V11 cron job

**Goal**
Run `kev_report.py` from cron every two minutes, and have it write a report.

**Context**
- System: Ubuntu 24.04 LTS, my own user's crontab.
- What I'm running:

<crontab>
*/2 * * * * python3 ~/stage1-project/kev_report.py kev_sample.json >> ~/kev.log 2>&1
</crontab>

- What I changed recently: added this crontab line.
- What I've already checked: the same command works when I run it from `~/stage1-project`.

<output>
ERROR could not load catalog from kev_sample.json: [Errno 2] No such file or directory: 'kev_sample.json'
</output>

**Constraints**
Keep the job in my own crontab, not root's. Explain the cause before the fix.

**Format**
The three most likely causes, most likely first. For each: why it fits the error, and one command I can run to test it.
