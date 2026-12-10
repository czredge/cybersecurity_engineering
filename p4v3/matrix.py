#!/usr/bin/env python3
"""matrix.py: test every flow in the segmentation policy from the source namespace (LAB ONLY, root).
Each row says what SHOULD happen; PASS means the network agrees. Usage: sudo python3 matrix.py"""
import subprocess, sys
FLOWS = [  # source, destination, port, proto, expected, why
    ("staff1",  "10.40.20.5",   443,  "tcp", "allow", "staff use the booking app"),
    ("staff1",  "10.40.20.5",   445,  "tcp", "allow", "staff use the file share"),
    ("staff1",  "10.40.20.5",   22,   "tcp", "deny",  "admin only via the bastion"),
    ("staff1",  "10.40.99.10",  22,   "tcp", "allow", "admins reach the bastion (MFA, P4-V1)"),
    ("staff1",  "10.40.20.5",   5432, "tcp", "deny",  "only the app talks to the database"),
    ("staff1",  "10.40.20.53",  53,   "dns", "allow", "internal resolver"),
    ("staff1",  "203.0.113.53", 53,   "dns", "deny",  "no DNS around the resolver"),
    ("staff1",  "203.0.113.80", 443,  "tcp", "allow", "web browsing"),
    ("guest1",  "10.40.20.5",   445,  "tcp", "deny",  "guests never reach internal systems"),
    ("guest1",  "10.40.10.21",  445,  "tcp", "deny",  "guests never reach staff PCs"),
    ("guest1",  "203.0.113.80", 443,  "tcp", "allow", "guest internet"),
    ("guest1",  "203.0.113.53", 53,   "dns", "allow", "guests use public DNS"),
    ("bastion", "10.40.20.5",   22,   "tcp", "allow", "admin path"),
    ("bastion", "10.40.20.5",   5432, "tcp", "deny",  "database admin through SSH on the server"),
    ("srv",     "203.0.113.80", 443,  "tcp", "allow", "update mirror"),
    ("srv",     "203.0.113.80", 80,   "tcp", "deny",  "no other egress from servers (P3-V13)"),
    ("inet",    "10.40.20.5",   22,   "tcp", "deny",  "no SSH from the internet"),
]
TCP = "import socket;s=socket.socket();s.settimeout(1);s.connect(('{d}',{p}));print('open')"
DNS = ("import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.settimeout(1);"
       "q=b'\\x12\\x34\\x01\\x00\\x00\\x01\\x00\\x00\\x00\\x00\\x00\\x00'+b''.join(bytes([len(x)])+x.encode() for x in 'booking.examplevet.example'.split('.'))+b'\\x00\\x00\\x01\\x00\\x01';"
       "s.sendto(q,('{d}',{p}));s.recv(512);print('open')")
def probe(src, d, p, proto):
    code = (DNS if proto == "dns" else TCP).format(d=d, p=p)
    r = subprocess.run(["ip", "netns", "exec", src, "python3", "-c", code], capture_output=True, text=True, timeout=10)
    return "allow" if r.stdout.strip() == "open" else "deny"
ok = 0
print(f"{'':4}  {'from':<8} {'to':<22} {'expect':<6} {'got':<6} why")
for src, d, p, proto, exp, why in FLOWS:
    got = probe(src, d, p, proto); good = got == exp; ok += good
    print(f"{'PASS' if good else 'FAIL'}  {src:<8} {d + ':' + str(p) + ('/udp' if proto == 'dns' else ''):<22} {exp:<6} {got:<6} {why}")
print(f"\n{ok} of {len(FLOWS)} flows match the policy")
sys.exit(0 if ok == len(FLOWS) else 1)
