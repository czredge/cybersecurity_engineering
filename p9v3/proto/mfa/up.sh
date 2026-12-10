#!/usr/bin/env bash
# start the C01 test sshd; PAM changed like Stage 4 (identity_lab.sh), original kept in /etc/pam.d/sshd.p9v3-orig
D=/home/student/labs/cybersecurity_engineering/p9v3/proto/mfa
[ -f /etc/pam.d/sshd.p9v3-orig ] || cp /etc/pam.d/sshd /etc/pam.d/sshd.p9v3-orig
grep -q pam_google_authenticator /etc/pam.d/sshd || sed -i 's|^@include common-auth|# @include common-auth   (lab C01: keyboard-interactive asks only for the TOTP code)\nauth required pam_google_authenticator.so|' /etc/pam.d/sshd
/usr/sbin/sshd -t -f $D/sshd_mfa.conf && /usr/sbin/sshd -f $D/sshd_mfa.conf -E $D/sshd.log
