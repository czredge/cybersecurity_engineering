#!/usr/bin/env bash
# verify_access.sh: LAB ONLY. Tests who can get administrative access, and how, against the lab sshd.
# Each test states what SHOULD happen in a well-run clinic; PASS means reality matches.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
K=$PWD/.keys; P=2222; pass=0; fail=0
A=$(mktemp -d); trap 'rm -rf "$A"' EXIT
askpass() { printf '#!/bin/sh\necho "%s"\n' "$1" > "$A/ask"; chmod 700 "$A/ask"; }
sshx() {  # user key-or-"none" answer-or-"" command...
  local u=$1 key=$2 ans=$3; shift 3
  local o=(-p "$P" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 -o NumberOfPasswordPrompts=1)
  if [[ $key == none ]]; then o+=(-o PubkeyAuthentication=no -o IdentitiesOnly=yes -o IdentityFile=/dev/null); else o+=(-o IdentitiesOnly=yes -i "$K/$key"); fi
  if [[ -n $ans ]]; then askpass "$ans"; SSH_ASKPASS=$A/ask SSH_ASKPASS_REQUIRE=force DISPLAY=:0 setsid -w ssh "${o[@]}" "$u@127.0.0.1" "$@" </dev/null
  else ssh "${o[@]}" -o BatchMode=yes "$u@127.0.0.1" "$@" </dev/null; fi
}
t() {  # id "should" expect(ok|denied) command...
  local id=$1 should=$2 exp=$3; shift 3
  local out; out=$("$@" 2>&1); local rc=$?; local got=denied; [[ $rc -eq 0 ]] && got=ok
  local first; first=$(printf '%s' "$out" | tr '\n' ' ' | cut -c1-70)
  if [[ $got == "$exp" ]]; then pass=$((pass+1)); r=PASS; else fail=$((fail+1)); r=FAIL; fi
  printf '%-4s %-4s %-52s expect %-6s got %-6s %s\n' "$r" "$id" "$should" "$exp" "$got" "$first"
}
svc_shell() { sshx backupsvc backupsvc '' 'id -un' | grep -qx backupsvc; }
svc_job()   { sshx backupsvc backupsvc '' anything | grep -q 'backup export'; }
no_root_no_pw() { local c; c=$(/usr/sbin/sshd -T -f /etc/ssh/sshd_lab.conf -C user=x,host=x,addr=127.0.0.1) &&
                  grep -qx 'permitrootlogin no' <<<"$c" && grep -qx 'passwordauthentication no' <<<"$c"; }
totp() { oathtool --totp -b "$(cat "$K/extit-adm.totp" 2>/dev/null || echo AAAAAAAA)" 2>/dev/null || echo 000000; }

t T1  "everyday account extit has no sudo"            denied sudo -n -l -U extit /usr/bin/bash
t T2  "shared account clinicadmin can't log in"       denied sshx clinicadmin none 'Clinic2026!' true
t T3  "leaver dana can't log in"                      denied sshx dana none 'Dana-lab-2026' true
t T4  "SSH config: no root login, no passwords"       ok     no_root_no_pw
t T5  "admin with key only (no MFA) is refused"       denied sshx extit-adm extit-adm "" true
t T6  "admin with key + wrong code is refused"        denied sshx extit-adm extit-adm 000000 true
t T7  "admin with key + correct code gets sudo"       ok     sshx extit-adm extit-adm "$(totp)" sudo -n true
t T8  "web operator may restart nginx"                ok     sudo -n -l -U alice /usr/bin/systemctl restart nginx
t T9  "web operator may not get a root shell"         denied sudo -n -l -U alice /usr/bin/bash
t T10 "service account can't get a shell"             denied svc_shell
t T11 "service account still runs its one job"        ok     svc_job
echo
echo "$pass passed, $fail failed"
[[ $fail -eq 0 ]]
