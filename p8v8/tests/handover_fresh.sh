#!/usr/bin/env bash
# Acceptance test for T-11: updates and handovers are checked against the record (P8-V7 comms_check v2).
r=$(cd /home/student/labs/cybersecurity_engineering/p8v7 && python3 comms_check.py INC-0043.yaml updates/tech-update-3.md updates/mgmt-update-3.md)
echo "$r" | grep -E "\[record\]|checks passed"; echo "$r" | grep -q "^PASS  \[record\]" && echo "$r" | grep -q "20/20"
