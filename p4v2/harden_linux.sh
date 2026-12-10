#!/usr/bin/env bash
# harden_linux.sh: LAB ONLY (disposable Ubuntu 24.04 VM, run as root).
#   before   build a weak starting point: risky kernel settings, loose file permissions, an exposed Redis
#            and no firewall in a "srv" network namespace (10.30.0.1) reachable from "cli" (.10 admin, .20 staff)
#   harden   apply C1–C7 (idempotent: safe to run again)
#   down     remove the namespaces and lab services (hardening stays)
set -euo pipefail
cd "$(dirname "$0")" || exit 1
NS="ip netns exec srv"
lab_net() {
  ip netns del srv 2>/dev/null || true; ip netns del cli 2>/dev/null || true
  ip netns add srv; ip netns add cli; ip link add v-srv netns srv type veth peer name v-cli netns cli
  ip -n srv addr add 10.30.0.1/24 dev v-srv; ip -n srv link set v-srv up; ip -n srv link set lo up
  ip -n cli addr add 10.30.0.10/24 dev v-cli; ip -n cli addr add 10.30.0.20/24 dev v-cli; ip -n cli link set v-cli up
  $NS python3 -m http.server 443 --bind 0.0.0.0 --directory /var/empty >/dev/null 2>&1 &          # stand-in for the booking app
  $NS python3 -m http.server 22 --bind 0.0.0.0 --directory /var/empty >/dev/null 2>&1 &           # stand-in for sshd (port only)
}
redis_start() {
  pkill -f '^redis-server .*:6379' 2>/dev/null || true
  for _ in $(seq 50); do pgrep -f '^redis-server .*:6379' >/dev/null || break; sleep 0.1; done   # wait: the old one must release the port
  $NS redis-server --daemonize yes --port 6379 "$@" >/dev/null
}
case ${1:-} in
before)
  mkdir -p /var/empty; lab_net
  redis_start --bind 0.0.0.0 --protected-mode no                                   # exposed, no password (P3-V2's finding)
  sysctl -q -w kernel.kptr_restrict=0 kernel.dmesg_restrict=0 fs.protected_symlinks=0 fs.protected_hardlinks=0 \
              net.ipv4.conf.all.accept_redirects=0 net.ipv4.conf.all.send_redirects=1
  rm -f /etc/sysctl.d/60-lab-harden.conf /etc/ssh/sshd_config.d/50-lab-harden.conf /etc/audit/rules.d/50-lab-harden.rules
  chmod 644 /etc/shadow; printf 'db_password=lab-only\n' > /etc/examplevet-app.conf; chmod 666 /etc/examplevet-app.conf
  apt-get remove -y -q unattended-upgrades >/dev/null 2>&1 || true; rm -f /etc/apt/apt.conf.d/20auto-upgrades
  auditctl -D >/dev/null 2>&1 || true
  echo "before: weak lab state ready" ;;
harden)
  # C1 SSH: no root login, no passwords, fewer tries, no X11 (drop-in; first value wins, so the name sorts early)
  cat > /etc/ssh/sshd_config.d/50-lab-harden.conf <<'CONF'
PermitRootLogin no
PasswordAuthentication no
MaxAuthTries 3
X11Forwarding no
CONF
  /usr/sbin/sshd -t
  # C2 host firewall (srv): drop inbound by default; 443 for everyone, 22 for the admin address only
  $NS nft -f - <<'NFT'
flush ruleset
table inet host {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    iif lo accept
    tcp dport 443 accept
    ip saddr 10.30.0.10 tcp dport 22 accept
  }
}
NFT
  # C3 reduce exposure: Redis on loopback only, with a password (lab value)
  redis_start --bind 127.0.0.1 --protected-mode yes --requirepass lab-only-redis-pass
  # C4 patching: install pending updates and turn on automatic security updates
  apt-get -q update >/dev/null 2>&1 || true; apt-get -y -q upgrade >/dev/null 2>&1 || true
  apt-get install -y -q unattended-upgrades >/dev/null
  printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades
  # C5 kernel settings, persisted
  cat > /etc/sysctl.d/60-lab-harden.conf <<'CONF'
kernel.kptr_restrict = 1
kernel.dmesg_restrict = 1
fs.protected_symlinks = 1
fs.protected_hardlinks = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
CONF
  sysctl -q -p /etc/sysctl.d/60-lab-harden.conf
  # C6 file permissions
  chown root:shadow /etc/shadow; chmod 640 /etc/shadow; chmod 640 /etc/examplevet-app.conf
  # C7 audit the changes P4-V1 said to monitor: sudo rules and SSH authorized keys
  cat > /etc/audit/rules.d/50-lab-harden.rules <<'CONF'
-w /etc/sudoers -p wa -k priv_change
-w /etc/sudoers.d/ -p wa -k priv_change
-w /etc/ssh/sshd_config.d/ -p wa -k ssh_config
CONF
  for d in /root/.ssh /home/*/.ssh; do [[ -d $d ]] && echo "-w $d/ -p wa -k ssh_keys"; done >> /etc/audit/rules.d/50-lab-harden.rules
  pgrep -x auditd >/dev/null || auditd; sleep 1; augenrules --load >/dev/null 2>&1 || auditctl -R /etc/audit/rules.d/50-lab-harden.rules >/dev/null
  echo "harden: C1–C7 applied" ;;
down)
  pkill -f '^redis-server .*:6379' 2>/dev/null || true
  ip netns pids srv 2>/dev/null | xargs -r kill 2>/dev/null || true
  ip netns del srv 2>/dev/null || true; ip netns del cli 2>/dev/null || true; echo "lab namespaces removed" ;;
*) echo "usage: $0 before|harden|down" >&2; exit 2 ;;
esac
