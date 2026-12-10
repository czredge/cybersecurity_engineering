#!/usr/bin/env bash
# Acceptance test for REQ-08 / C01: every admin account needs key + TOTP on the server's SSH. Real logins against the test sshd.
D=/home/student/labs/cybersecurity_engineering/p9v3/proto/mfa; F=0; export SSH_ASKPASS=$D/askpass.sh SSH_ASKPASS_REQUIRE=force CODEFILE=$D/.code
login() { # user key source code → prints the remote user name if logged in
  printf '%s' "$4" > $CODEFILE; setsid -w timeout 10 ssh -q -i "$2" -p 2223 -b "$3" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o NumberOfPasswordPrompts=1 -o PreferredAuthentications=publickey,keyboard-interactive "$1@127.0.0.1" id -un 2>/dev/null < /dev/null; }
code() { oathtool --totp -b "$(head -1 /home/$1/.google_authenticator)"; }
res() { if [ "$2" = "$3" ]; then echo "PASS $1"; else echo "FAIL $1 (got '${2:-refused}', want '${3:-refused}')"; F=1; fi; }
SUP=/home/student/labs/cybersecurity_engineering/p8v9/kit/sim-013/keys/supplier; ADM=/home/student/labs/cybersecurity_engineering/p8v4/keys/admin-new
res "extit-adm key only (no code): refused"       "$(login extit-adm $SUP 127.0.0.66 '')" ""
res "extit-adm key + wrong code: refused"         "$(login extit-adm $SUP 127.0.0.66 000000)" ""
sleep 31; res "extit-adm key + valid TOTP: accepted" "$(login extit-adm $SUP 127.0.0.66 "$(code extit-adm)")" "extit-adm"
res "vetadmin key only (no code): refused"        "$(login vetadmin $ADM 127.0.0.10 '')" ""
if [ -f /home/vetadmin/.google_authenticator ]; then sleep 31; res "vetadmin key + valid TOTP: accepted" "$(login vetadmin $ADM 127.0.0.10 "$(code vetadmin)")" "vetadmin"; fi
rm -f $CODEFILE; exit $F
