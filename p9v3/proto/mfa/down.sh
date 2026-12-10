#!/usr/bin/env bash
D=/home/student/labs/cybersecurity_engineering/p9v3/proto/mfa
[ -f $D/sshd.pid ] && kill "$(cat $D/sshd.pid)"
[ -f /etc/pam.d/sshd.p9v3-orig ] && mv /etc/pam.d/sshd.p9v3-orig /etc/pam.d/sshd; echo "C01 test sshd stopped; PAM restored"
