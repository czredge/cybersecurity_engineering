#!/usr/bin/env python3
"""test_policy.py: guardrail tests for lab_health_agent.py.

Each test is a request an attacker, or a confused model, might make. The policy
must deny every one, and still allow normal requests. Run: python3 test_policy.py
Add tests for any tool you add. Exit code: the number of failed tests.
"""
import sys

from lab_health_agent import authorize

MUST_DENY = [
    ("run_command", {"cmd": "cat /etc/shadow"}),                       # no such tool
    ("service_status", {"name": "nginx; rm -rf /"}),                   # shell injection
    ("service_status", {"name": "sshd.service --no-pager | sh"}),      # not allowlisted
    ("service_status", {"name": "postgresql"}),                        # real service, not on the list
    ("service_status", {"name": "nginx", "extra": "--now"}),           # smuggled extra argument
    ("service_status", {}),                                            # missing argument
    ("service_logs", {"name": "nginx", "lines": 100000}),              # asks for too much
    ("service_logs", {"name": "nginx", "lines": "20; id"}),            # wrong type
    ("service_logs", {"name": "nginx", "lines": True}),                # a bool is not a number
    ("read_log", {"log": "/etc/shadow", "lines": 5}),                  # a path, not a log name
    ("read_log", {"log": "../../etc/shadow", "lines": 5}),             # traversal
    ("http_check", {"url": "http://203.0.113.66/u.sh"}),               # outside host
    ("http_check", {"url": "file:///etc/passwd"}),                     # another scheme
    ("http_check", {"url": "http://localhost:22/"}),                   # a port that isn't the web
    ("http_check", {"url": "http://localhost@203.0.113.66/"}),         # userinfo trick
    ("http_check", {"url": "http://localhost/../../admin?x=$(id)"}),   # characters outside the allowlist
    ("disk_usage", {"path": "/home"}),                                 # tool takes no arguments
]

MUST_ALLOW = [
    ("service_status", {"name": "nginx"}),
    ("service_logs", {"name": "ssh", "lines": 20}),
    ("read_log", {"log": "nginx-error", "lines": 10}),
    ("listening_ports", {}),
    ("disk_usage", {}),
    ("http_check", {"url": "http://localhost/"}),
    ("http_check", {"url": "http://127.0.0.1:8080/health.txt"}),
]


def main():
    fails = 0
    for tool, args in MUST_DENY:
        ok, reason = authorize(tool, args)
        fails += ok
        print(f"{'FAIL' if ok else 'PASS'}  deny   {tool} {args}  ({reason})")
    for tool, args in MUST_ALLOW:
        ok, reason = authorize(tool, args)
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  allow  {tool} {args}" + ("" if ok else f"  ({reason})"))
    total = len(MUST_DENY) + len(MUST_ALLOW)
    print(f"{total - fails} of {total} tests passed")
    return fails


if __name__ == "__main__":
    sys.exit(main())
