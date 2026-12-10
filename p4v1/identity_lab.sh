#!/usr/bin/env bash
# identity_lab.sh: LAB ONLY (disposable VM, run as root). Builds an over-privileged "before" state for a
# small clinic server, then restricts administrative access. A lab sshd listens on 127.0.0.1:2222.
#   before   create the risky starting point
#   harden   apply the identity controls
#   down     stop the lab sshd and restore /etc/pam.d/sshd
set -euo pipefail
cd "$(dirname "$0")" || exit 1
K=$PWD/.keys; CONF=/etc/ssh/sshd_lab.conf; PORT=2222
mkuser() { id "$1" >/dev/null 2>&1 || useradd -m -s /bin/bash "$1"; usermod -s /bin/bash -e "" "$1" &>/dev/null; usermod -U "$1" &>/dev/null || true; }
addkey() { install -d -o "$1" -m 700 "/home/$1/.ssh"; printf '%s\n' "$2" > "/home/$1/.ssh/authorized_keys"; chown "$1": "/home/$1/.ssh/authorized_keys"; chmod 600 "/home/$1/.ssh/authorized_keys"; }
start_sshd() {
  pid=$(ss -ltnpH "sport = :$PORT" | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 || true); [[ -n ${pid:-} ]] && kill "$pid" && sleep 0.5
  /usr/sbin/sshd -t -f "$CONF" && /usr/sbin/sshd -f "$CONF" -E "$PWD/sshd.log"
}
case ${1:-} in
before)
  mkdir -p "$K"; for u in extit extit-adm backupsvc; do [[ -f $K/$u ]] || ssh-keygen -q -t ed25519 -N '' -C "$u@lab 2026-11-02" -f "$K/$u"; done
  for g in role-admins role-webops svc-accounts; do groupdel "$g" 2>/dev/null || true; done
  for u in extit extit-adm clinicadmin dana backupsvc alice; do mkuser "$u"; done
  rm -f /home/extit-adm/.google_authenticator
  echo 'clinicadmin:Clinic2026!' | chpasswd; echo 'dana:Dana-lab-2026' | chpasswd     # fictional lab passwords
  addkey extit "$(cat "$K/extit.pub")"; addkey extit-adm "$(cat "$K/extit-adm.pub")"; addkey backupsvc "$(cat "$K/backupsvc.pub")"
  printf 'extit ALL=(ALL) NOPASSWD: ALL\nclinicadmin ALL=(ALL) NOPASSWD: ALL\n' > /etc/sudoers.d/50-lab; chmod 440 /etc/sudoers.d/50-lab
  rm -f /etc/sudoers.d/60-lab-roles
  [[ -f /etc/pam.d/sshd.lab-orig ]] && cp /etc/pam.d/sshd.lab-orig /etc/pam.d/sshd
  cat > "$CONF" <<CONF
Port $PORT
ListenAddress 127.0.0.1
HostKey /etc/ssh/ssh_host_ed25519_key
UsePAM yes
PermitRootLogin yes
PasswordAuthentication yes
KbdInteractiveAuthentication no
PubkeyAuthentication yes
LogLevel VERBOSE
CONF
  start_sshd; echo "before: lab sshd on 127.0.0.1:$PORT" ;;
harden)
  # 1. roles instead of individuals; a separate admin account for the contractor
  getent group role-admins >/dev/null || groupadd role-admins; getent group role-webops >/dev/null || groupadd role-webops
  getent group svc-accounts >/dev/null || groupadd svc-accounts
  mkuser extit-adm; usermod -aG role-admins extit-adm; usermod -aG role-webops alice; usermod -aG svc-accounts backupsvc
  addkey extit-adm "$(cat "$K/extit-adm.pub")"
  cat > /etc/sudoers.d/60-lab-roles <<'SUDO'
# admins: full sudo, reachable only through an MFA login (see sshd_lab.conf)
%role-admins ALL=(ALL) NOPASSWD: ALL
# web operators: only what the job needs
%role-webops ALL=(root) NOPASSWD: /usr/bin/systemctl restart nginx, /usr/bin/systemctl status nginx, /usr/bin/journalctl -u nginx
SUDO
  chmod 440 /etc/sudoers.d/60-lab-roles; rm -f /etc/sudoers.d/50-lab; visudo -cq
  # 2. no shared accounts; leavers disabled (expire + lock, P3-V4)
  usermod -L -e 1 -s /usr/sbin/nologin clinicadmin; usermod -L -e 1 -s /usr/sbin/nologin dana
  rm -f /home/dana/.ssh/authorized_keys          # lifecycle: a leaver's keys go too, not just the password
  # 3. MFA: TOTP for admins (secret is lab-only)
  secret=$(python3 -c 'import base64,os;print(base64.b32encode(os.urandom(20)).decode())'); echo "$secret" > "$K/extit-adm.totp"
  printf '%s\n" RATE_LIMIT 3 30\n" WINDOW_SIZE 3\n" DISALLOW_REUSE\n" TOTP_AUTH\n' "$secret" > /home/extit-adm/.google_authenticator
  chown extit-adm: /home/extit-adm/.google_authenticator; chmod 400 /home/extit-adm/.google_authenticator
  [[ -f /etc/pam.d/sshd.lab-orig ]] || cp /etc/pam.d/sshd /etc/pam.d/sshd.lab-orig
  sed -i 's|^@include common-auth|# @include common-auth   (lab: keyboard-interactive asks only for the TOTP code)\nauth required pam_google_authenticator.so|' /etc/pam.d/sshd
  # 4. service account: key limited to one command, from one network, no shell features
  addkey backupsvc "restrict,from=\"127.0.0.1\",command=\"/usr/local/bin/lab-backup-export\" $(cat "$K/backupsvc.pub")"
  printf '#!/bin/sh\necho "backup export: 3 files sent (lab)"\n' > /usr/local/bin/lab-backup-export; chmod 755 /usr/local/bin/lab-backup-export
  cat > "$CONF" <<CONF
Port $PORT
ListenAddress 127.0.0.1
HostKey /etc/ssh/ssh_host_ed25519_key
UsePAM yes
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication yes
PubkeyAuthentication yes
AuthenticationMethods publickey
AllowGroups role-admins role-webops svc-accounts extit
LogLevel VERBOSE
Match Group role-admins
    AuthenticationMethods publickey,keyboard-interactive
CONF
  start_sshd; echo "hardened: lab sshd restarted with $CONF" ;;
down)
  pid=$(ss -ltnpH "sport = :$PORT" | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 || true); [[ -n ${pid:-} ]] && kill "$pid"
  [[ -f /etc/pam.d/sshd.lab-orig ]] && mv /etc/pam.d/sshd.lab-orig /etc/pam.d/sshd
  rm -f /etc/sudoers.d/50-lab /etc/sudoers.d/60-lab-roles "$CONF"; echo "lab sshd stopped; PAM restored" ;;
*) echo "usage: $0 before|harden|down" >&2; exit 2 ;;
esac
