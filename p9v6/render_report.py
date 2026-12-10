#!/usr/bin/env python3
"""render_report.py: REPORT.md (checked, with [src: …] tags) → REPORT-owner.md (for the reader: numbered footnotes, same words)."""
import re
s = open("REPORT.md").read(); notes = []
def sub(m):
    key = f'{m[1]} — "{m[2]}"'
    if key not in notes: notes.append(key)
    return f"<sup>{notes.index(key) + 1}</sup>"
body = re.sub(r' ?\[src: (\S+) "([^"]+)"\]', sub, s)
open("REPORT-owner.md", "w").write(body.rstrip() + "\n\n---\nSources (lab files; each was checked to contain the quoted text by decision_check.py):\n" +
                                   "".join(f"{i + 1}. {n}\n" for i, n in enumerate(notes)))
print(f"{len(notes)} sources → footnotes")
