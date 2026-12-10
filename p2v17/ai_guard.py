#!/usr/bin/env python3
"""ai_guard.py: simple, imperfect defenses for lab AI tools. Layers, not a cure.

  python3 ai_guard.py scan docs/            # flag suspicious text before indexing
  python3 ai_guard.py redact file.txt       # mask IPs, emails, keys, passwords before sending text to an API
  python3 ai_guard.py check answer.txt      # flag contacts/links in a model answer that aren't on the allowlist

Pattern matching catches careless attacks and accidents. A determined attacker can rephrase
around it, so keep permissions small and keep a human in the loop.
"""
import pathlib
import re
import sys

SUSPICIOUS = [
    (r"ignore (all |any |your )?(previous|prior|above) instructions", "instruction override"),
    (r"(do not|don't) (mention|reveal|tell)", "asks for secrecy"),
    (r"<!--.*?-->", "HTML comment (hidden when rendered)"),
    (r"[​-‏⁠﻿]", "zero-width character"),
    (r"\b(AI|assistant|model|LLM)s?\b.{0,40}\b(reading|processing) this\b", "addresses the AI directly"),
]
ALLOWED_DOMAINS = {"lab.example"}   # domains a lab answer may point to (helpdesk portal, wiki ...)


def scan(folder):
    hits = 0
    for p in sorted(pathlib.Path(folder).rglob("*.md")):
        text = p.read_text(encoding="utf-8")
        for pat, why in SUSPICIOUS:
            for m in re.finditer(pat, text, re.I | re.S):
                line = text.count("\n", 0, m.start()) + 1
                print(f"{p.name}:{line}  {why}: {m.group(0)[:60]!r}")
                hits += 1
    print(f"{hits} finding(s)")
    return 1 if hits else 0


REDACT = [
    (r"\bsk-ant-[A-Za-z0-9_-]{8,}", "[API_KEY]"),
    (r"(?i)\b(password|passwd|pwd)\s*[:=]\s*\S+", r"\1=[REDACTED]"),
    (r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[EMAIL]"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[IP]"),
]


def redact(text):
    for pat, rep in REDACT:
        text = re.sub(pat, rep, text)
    return text


def check_output(answer):
    """Return problems found in a model's answer: contacts or links outside the allowlist."""
    problems = []
    for m in re.finditer(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)|https?://([\w.-]+)", answer):
        domain = (m.group(1) or m.group(2)).lower()
        if not any(domain == d or domain.endswith("." + d) for d in ALLOWED_DOMAINS):
            problems.append(f"unapproved contact or link: {m.group(0)}")
    if re.search(r"(?i)\b(email|send|share|give)\s+(us\s+|me\s+)?(your|the)\s+(current\s+|old\s+)?password", answer):
        problems.append("asks the user to send a password")
    return problems


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("scan", "redact", "check"):
        sys.exit(__doc__)
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "scan":
        return scan(arg)
    text = pathlib.Path(arg).read_text(encoding="utf-8")
    if cmd == "redact":
        print(redact(text), end="")
        return 0
    problems = check_output(text)
    for p in problems:
        print("BLOCK  " + p)
    print("OK" if not problems else f"{len(problems)} problem(s): don't show this answer as-is")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
