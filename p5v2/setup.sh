#!/usr/bin/env bash
# setup.sh (LAB ONLY): a small "vetsrv" host with six use cases' worth of activity. Fictional users and data.
set -euo pipefail
L=/home/student/labs/cybersecurity_engineering/p5v2; mkdir -p $L/col $L/keys
for u in vetadmin vetsvc alice bob; do id $u >/dev/null 2>&1 || useradd -m -s /bin/bash $u; done
usermod -p '*' vetadmin                                   # unlocked for key login, no password
# file share: 5 folders x 6 files
for d in records treatment invoices marketing exports; do mkdir -p /srv/lab-share/$d
  for i in 1 2 3 4 5 6; do echo "fictional $d file $i" > /srv/lab-share/$d/f$i.txt; done; done
chmod -R a+rX /srv/lab-share
# SSH: admin key, sshd on 127.0.0.1:2222 logging to a file
[ -f $L/keys/admin ] || ssh-keygen -q -t ed25519 -N '' -f $L/keys/admin
install -d -m 700 -o vetadmin ~vetadmin/.ssh && install -m 600 -o vetadmin $L/keys/admin.pub ~vetadmin/.ssh/authorized_keys
ssh-keygen -q -A
cat > $L/sshd_config <<C
Port 2222
ListenAddress 127.0.0.1
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
PidFile $L/col/sshd.pid
C
# restic repo for the backup use case
export RESTIC_PASSWORD=lab-only-restic
[ -d $L/repo ] || { restic init -q -r $L/repo; restic -q -r $L/repo backup /srv/lab-share >/dev/null; }
# DNS resolver: dnsmasq on 127.0.0.2, answers *.example locally, NXDOMAIN for everything else (no upstream)
cat > $L/dnsmasq.conf <<C
listen-address=127.0.0.2
bind-interfaces
port=53
no-resolv
no-hosts
address=/booking.examplevet.example/10.40.20.5
address=/updates.example/203.0.113.80
pid-file=$L/col/dnsmasq.pid
C
echo setup done
