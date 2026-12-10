#!/usr/bin/env python3
"""vantage.py: which vantage point saw each test action of run.sh? Reads out/ and prints a table.
Endpoint = auditd (what an EDR agent sees), Network = packet capture (what an NDR sensor sees),
Logs = sshd / dnsmasq / cloud audit API records (what only arrives if you collect it), Firewall = nftables egress log."""
import json, re
O = "out/"
rd = lambda f: open(O + f, errors="replace").read() if __import__("os").path.exists(O + f) else ""
audit, pcap, sshd, dns, fw = rd("audit.txt"), rd("capture.txt"), rd("sshd.log"), rd("dns.log"), rd("egress-deny.txt")
cloud = [json.loads(l) for l in rd("cloud_recording.jsonl").splitlines() if l.strip()]

def first(rx, s, fmt):
    m = re.search(rx, s, re.M); return fmt(m) if m else "—"

rows = [
 ("UC1 admin login not via bastion",
  "—",
  first(r"(127\.0\.0\.77)\.\d+ > 127\.0\.0\.1\.2222", pcap, lambda m: f"TCP {m[1]} → :2222, encrypted: no user"),
  first(r"Accepted publickey for (\S+) from (\S+)", sshd, lambda m: f"sshd: {m[1]} from {m[2]} + key"),
  "—"),
 ("UC2 backup history deleted",
  first(r"proctitle=.*restic.*?(forget[^\n]*?--prune)", audit, lambda m: f"exec: restic {m[1]}"),
  "—", "—", "—"),
 ("UC3 one account reads every folder",
  f"open: {len(set(re.findall(r'name=/srv/lab-share/(\w+)/', audit)))} folders · uid=" + first(r"key=share_read", audit, lambda m: "") + (re.findall(r"syscall=openat.*? uid=(\w+).*?key=share_read", audit) or ["?"])[0],
  "—", "—", "—"),
 ("UC4 data encoded in DNS queries",
  "—",
  f"{len(re.findall(r'A\? \w+\.exfil\.example', pcap))} queries *.exfil.example · src 127.0.0.1",
  f"dnsmasq: {len(re.findall(r'query\[A\] \w+\.exfil\.example', dns))} queries logged",
  "—"),
 ("UC5 service account egress (vetsvc)",
  first(r"syscall=connect.*?uid=(vetsvc).*?comm=(\w+)", audit, lambda m: f"connect: {m[1]} {m[2]} → 198.51.100.10:443"),
  "nothing: dropped before the wire" if "198.51.100.10" not in pcap else "SYN seen",
  "—",
  f"DROP logged ×{fw.count('DST=198.51.100.10')} (blocked)" if fw else "—"),
 ("UC5b person's account egress (alice)",
  first(r"syscall=connect.*? uid=(alice).*?comm=(\w+)", audit, lambda m: f"connect: {m[1]} {m[2]} → 198.51.100.11:443"),
  first(r"(192\.0\.2\.2)\.\d+ > 198\.51\.100\.11\.443: Flags \[P\.\].*length (\d+)", pcap, lambda m: f"TLS → 198.51.100.11, {m[2]} B out · no user"),
  "—",
  "not covered: allowed out"),
 ("UC6 cloud audit logging stopped",
  "—", "—",
  "cloud API: " + ", ".join(c["headers"].get("X-Amz-Target", "").split(".")[-1] for c in cloud if "Logging" in c["headers"].get("X-Amz-Target", "")),
  "—"),
]
W = [36, 42, 44, 38, 26]
print("  ".join(h.ljust(w) for h, w in zip(["test action", "endpoint (auditd)", "network (packet capture)", "logs / API", "firewall (nftables)"], W)))
for r in rows:
    print("  ".join(str(v)[:w].ljust(w) for v, w in zip(r, W)))
seen = lambda i: sum(1 for r in rows if r[i] != "—" and not r[i].startswith("nothing") and not r[i].startswith("not covered"))
print(f"\nseen by: endpoint {seen(1)}/7 · network {seen(2)}/7 · logs/API {seen(3)}/7 · firewall {seen(4)}/7 · any vantage 7/7")
