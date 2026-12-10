# AI claims: P1-V11

## The two questions

**Vague:** nginx is broken, how do I fix it?

**With context:** (paste your goal, Ubuntu version, what you changed, and the exact `sudo nginx -t` output)

## Claims

Split each answer into separate claims. Check each one against evidence from your own VM before you act on it.

| # | Answer | Claim | Right or wrong? | Evidence |
| --- | --- | --- | --- | --- |
| 1 | Vague | Another program is using port 80 | Wrong | `sudo ss -ltnp \| grep ':80'` shows nothing on port 80 |
| 2 | | | | |
| 3 | | | | |

## What made the difference

In two or three sentences: which piece of context changed the answer most, and why?
