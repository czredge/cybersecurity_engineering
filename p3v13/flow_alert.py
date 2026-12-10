#!/usr/bin/env python3
"""flow_alert.py: candidate detection for exfiltration (T1048.003 and relatives).
Reads a packet capture, sums bytes sent from the file server to each destination, and alerts when a
destination that isn't on the allow-list receives more than a threshold.
Usage: flow_alert.py capture.pcap [--allow allowlist.txt] [--source 10.20.0.5] [--threshold-kb 100]"""
import argparse, re, subprocess
from collections import Counter
p = argparse.ArgumentParser(); p.add_argument("pcap"); p.add_argument("--allow", default="allowlist.txt")
p.add_argument("--source", default="10.20.0.5"); p.add_argument("--threshold-kb", type=float, default=100)
a = p.parse_args()
allow = {}
for l in open(a.allow):
    l = l.split("#", 1)[0].strip()
    if l: ip, *why = l.split(None, 1); allow[ip] = why[0] if why else ""
out = subprocess.run(["tcpdump", "-nn", "-q", "-r", a.pcap], capture_output=True, text=True).stdout
sent, conns = Counter(), Counter()
for src, dst, ln in re.findall(r"IP (\S+)\.\d+ > (\S+)\.\d+: tcp (\d+)", out):
    if src == a.source: sent[dst] += int(ln)
for dst in re.findall(rf"IP {re.escape(a.source)}\.\d+ > (\S+)\.\d+: Flags \[S\]", subprocess.run(["tcpdump", "-nn", "-r", a.pcap], capture_output=True, text=True).stdout):
    conns[dst] += 1
rc = 0
for dst, b in sorted(sent.items(), key=lambda x: -x[1]):
    kb = b / 1024; tag = f"allow-listed ({allow[dst]})" if dst in allow else "not allow-listed"
    if dst not in allow and kb > a.threshold_kb: verdict = "ALERT"; rc = 1
    else: verdict = "ok"
    print(f"{verdict:<6} {a.source} → {dst:<15} {kb:8.0f} KB in {conns[dst]:>2} connection(s)   {tag}")
exit(rc)
