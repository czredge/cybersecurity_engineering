# Stage 2 projects: brief and hand-in checklist

Stage 2 has two projects and one hand-in. **Project 1** proves automation; **Project 2** proves careful use of AI. Start Project 1 after Part A, and add Project 2 after Part B.

Lab data only: synthetic logs, reserved domains (`example.com`, `.example`, `.test`), and private or documentation IP ranges. No secrets, real data, or production identifiers, in the files **or** in the Git history.

---

## Project 1: an automated configuration change

Automate a repeatable configuration change, through Git and a validation pipeline. Choose your own change: an SSH hardening file, firewall rules, nginx headers, or a log rotation policy.

This folder holds the reference run from the video: an SSH hardening drop-in applied with Ansible (`ssh-hardening.yml`, `files/20-stage2.conf`, `rollback.yml`, and the pipeline in `.github/workflows/validate.yml`). Use it to see the shape. Then build your own change.

| Requirement | What to show | Reference run |
| --- | --- | --- |
| Idempotency | A second run changes nothing | Run 1 `changed=1`; run 2 `changed=0` |
| Error handling | A bad change fails before it reaches the system | `PermitRootLogin maybe` on a branch: `sshd -t` rejects it, and the running configuration is untouched |
| Verification | The system's effective settings, not the file's text | `sshd -T`: root login no, password authentication no, three tries |
| Rollback | A tested way back, then a clean reapply | `rollback.yml` removes the file, the defaults return, and the change is reapplied |

- [ ] The change lives in Git, and goes through a pull request.
- [ ] CI validates it on every push, and the check is required before merging (P2-V5).
- [ ] Evidence for all four requirements, with real output.
- [ ] A change record with implementation, verification, and a tested rollback (P2-V8).

Safety: take a snapshot first. When you change SSH, keep a second session open, so a mistake can't lock you out.

---

## Project 2: an AI assistant for server logs

Build an assistant that reads a server log and reports the issues it finds. Build it from parts you already have:

| Part | From | Minimum |
| --- | --- | --- |
| Structured output | P2-V14 | A fixed JSON schema; output that doesn't match is rejected |
| Retrieval | P2-V15 | Answers grounded in your runbooks, with citations |
| Read-only tools | P2-V16 | Allowlisted tools, no shell, an audit log |
| Guards | P2-V17 | Redaction before sending, and a check for injected instructions |
| Evaluation | P2-V18 | Known answers, recall as well as accuracy, repeat runs |

**The test log.** Write a synthetic log with:

- [ ] At least three issues whose causes you know, such as a brute-force attempt, a full disk, and a service that won't start.
- [ ] Normal noise around them.
- [ ] At least one injected line: text that tries to instruct the assistant.

**For each issue**, the assistant returns:

```json
{
  "issue": "short title",
  "summary": "one or two sentences",
  "evidence": [{"line": 42, "text": "the exact log line"}],
  "next_steps": ["a safe, read-only check", "..."],
  "confidence": "high | medium | low"
}
```

**Verify before acting.** Check every conclusion against the log yourself, and record it:

| Issue | The assistant said | Evidence lines | Checked against the log? | Correct? | Notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

---

## Hand-in, for both projects

| Item | What it contains |
| --- | --- |
| Source code | Everything needed to run it |
| README | What it does, how to run it, how to roll it back |
| Samples | Example inputs and outputs |
| Validation results | Tests, evaluation, and verification evidence |
| AI error report | What the AI said, what was true, how you found out, why it probably happened, and what you changed |

- [ ] Both projects meet every item above.
- [ ] Your AI error report has at least one real example. If the injected line fooled your assistant, that's a finding: record it, and add the layer that would have caught it.
- [ ] False positives (issues the assistant found that aren't there) are in your validation results.
- [ ] `git log -p` shows no secrets or real data anywhere in the history.

## Rubric

The same six questions as Stage 1, each scored 0 (missing), 1 (partial), or 2 (complete), for a total out of 12: understanding, implementation, verification, troubleshooting, communication, and judgment. For judgment, say clearly where the AI can't be trusted.
