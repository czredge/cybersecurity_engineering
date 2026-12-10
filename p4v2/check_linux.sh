#!/usr/bin/env bash
# check_linux.sh: verify C1–C7 by testing effective state, not config files. LAB ONLY, root.
set -uo pipefail
NS="ip netns exec srv"; pass=0; fail=0
r() { if [[ $2 == ok ]]; then pass=$((pass+1)); printf 'PASS  %-50s %s\n' "$1" "$3"; else fail=$((fail+1)); printf 'FAIL  %-50s %s\n' "$1" "$3"; fi; }
probe() { ip netns exec cli python3 -c "import socket,sys;s=socket.socket();s.settimeout(1.5);s.bind(('$1',0))
try: s.connect(('10.30.0.1',$2));print('open')
except Exception: print('closed')"; }

c=$(/usr/sbin/sshd -T 2>/dev/null)
v=$(grep -E '^(permitrootlogin|passwordauthentication) ' <<<"$c" | tr '\n' ' ')
grep -qx 'permitrootlogin no' <<<"$c" && grep -qx 'passwordauthentication no' <<<"$c" && s=ok || s=bad; r "C1 SSH: no root, no passwords (sshd -T)" "$s" "$v"

a443=$(probe 10.30.0.20 443); s22=$(probe 10.30.0.20 22); a22=$(probe 10.30.0.10 22); s6379=$(probe 10.30.0.20 6379)
[[ $a443 == open && $s22 == closed && $a22 == open && $s6379 == closed ]] && s=ok || s=bad
r "C2 firewall: 443 all, 22 admin only, rest closed" "$s" "staff→443 $a443 · staff→22 $s22 · admin→22 $a22 · staff→6379 $s6379"

l=$($NS ss -ltnH 'sport = :6379' | awk '{print $4}' | tr '\n' ' ')
auth=$($NS redis-cli -h 127.0.0.1 ping 2>&1 | head -1)
[[ $l == "127.0.0.1:6379 " && $auth == NOAUTH* ]] && s=ok || s=bad; r "C3 Redis: loopback only, password required" "$s" "listen $l· unauthenticated ping: $auth"

n=$(apt-get -s upgrade 2>/dev/null | grep -c '^Inst'); u=$(apt-config dump APT::Periodic::Unattended-Upgrade | grep -o '"[0-9]*"')
[[ $n -eq 0 && $u == '"1"' ]] && s=ok || s=bad; r "C4 patches: none pending, automatic updates on" "$s" "pending $n · Unattended-Upgrade ${u:-unset}"

k=""; s=ok
for kv in kernel.kptr_restrict=1 kernel.dmesg_restrict=1 fs.protected_symlinks=1 fs.protected_hardlinks=1 net.ipv4.conf.all.send_redirects=0; do
  cur=$(sysctl -n "${kv%=*}"); [[ $cur == "${kv#*=}" ]] || { s=bad; k+="${kv%=*}=$cur "; }
done; r "C5 kernel settings (5)" "$s" "${k:-all as expected}"

p=$(stat -c '%a %U:%G' /etc/shadow); ww=$(find /etc -xdev -type f -perm -0002 2>/dev/null | tr '\n' ' ')
[[ $p == "640 root:shadow" && -z $ww ]] && s=ok || s=bad; r "C6 permissions: shadow 640, nothing world-writable" "$s" "shadow $p · world-writable in /etc: ${ww:-none}"

kc=$(auditctl -l 2>/dev/null | grep -cE -- '-k (priv_change|ssh_config|ssh_keys)$')
[[ $kc -ge 3 ]] && s=ok || s=bad; r "C7 audit: sudoers, sshd config, SSH keys watched" "$s" "$kc rules loaded"
echo; echo "$pass passed, $fail failed"; [[ $fail -eq 0 ]]
