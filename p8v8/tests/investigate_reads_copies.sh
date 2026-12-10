#!/usr/bin/env bash
# Acceptance test for T-10: investigation tooling reads collected copies, never live host files (no new audit traces).
hits=$(grep -n 'open("/home/' /home/student/labs/cybersecurity_engineering/p8v2/investigate.py)
[ -z "$hits" ] && echo "PASS investigate.py opens no live home-directory files" || { echo "FAIL investigate.py reads live files: $hits"; exit 1; }
