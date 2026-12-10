#!/usr/bin/env bash
# netlab.sh: LAB ONLY (disposable VM, root). Builds ExampleVet's clinic network from network namespaces:
#   staff 10.40.10.0/24 · servers 10.40.20.0/24 · guest Wi-Fi 10.40.30.0/24 · admin 10.40.99.0/24 · "internet" 203.0.113.0/24
# all joined by one router namespace (rtr), which is where segmentation is enforced (policy.sh).
#   up | down
set -euo pipefail
cd "$(dirname "$0")" || exit 1
HOSTS="rtr staff1 guest1 bastion srv inet"
seg() {  # host  ip/cidr  router-side-ip/cidr  short-name
  ip link add "r-$4" netns rtr type veth peer name eth0 netns "$1"
  ip -n "$1" addr add "$2" dev eth0; ip -n "$1" link set eth0 up; ip -n "$1" link set lo up
  ip -n rtr addr add "$3" dev "r-$4"; ip -n rtr link set "r-$4" up
  ip -n "$1" route add default via "${3%/*}"
}
listen() { ip netns exec "$1" python3 "$PWD/listen.py" "${@:2}" >/dev/null 2>&1 & echo $! >> .pids; }
case ${1:-} in
up)
  "$0" down >/dev/null 2>&1 || true
  for h in $HOSTS; do ip netns add "$h"; done
  ip -n rtr link set lo up; ip netns exec rtr sysctl -q -w net.ipv4.ip_forward=1
  seg staff1  10.40.10.21/24 10.40.10.1/24 staff
  seg srv     10.40.20.5/24  10.40.20.1/24 srv
  seg guest1  10.40.30.50/24 10.40.30.1/24 guest
  seg bastion 10.40.99.10/24 10.40.99.1/24 adm
  seg inet    203.0.113.80/24 203.0.113.1/24 inet
  ip -n srv addr add 10.40.20.53/24 dev eth0; ip -n inet addr add 203.0.113.53/24 dev eth0
  : > .pids
  listen srv 10.40.20.5 443 445 5432             # stand-ins: booking app, file share (SMB), PostgreSQL
  # real sshd on the server and the bastion, keys only, for the admin path
  id labadmin >/dev/null 2>&1 || useradd -m -s /bin/bash labadmin
  usermod -p '*' labadmin          # no password, but not 'locked' (sshd without PAM refuses locked accounts even for keys)
  mkdir -p .keys; [[ -f .keys/labadmin ]] || ssh-keygen -q -t ed25519 -N '' -C "labadmin@lab $(date +%F)" -f .keys/labadmin
  install -d -o labadmin -m 700 /home/labadmin/.ssh; install -o labadmin -m 600 .keys/labadmin.pub /home/labadmin/.ssh/authorized_keys
  for h in srv:10.40.20.5 bastion:10.40.99.10; do
    printf 'ListenAddress %s\nPidFile /run/sshd-%s.pid\nPasswordAuthentication no\nPermitRootLogin no\nAllowUsers labadmin\nLogLevel VERBOSE\n' "${h#*:}" "${h%%:*}" > "/etc/ssh/sshd_lab_${h%%:*}.conf"
    ip netns exec "${h%%:*}" /usr/sbin/sshd -f "/etc/ssh/sshd_lab_${h%%:*}.conf" -E "$PWD/sshd-${h%%:*}.log"
  done
  listen staff1 10.40.10.21 445 3389             # stand-ins: a Windows PC shares files and remote desktop
  listen inet 203.0.113.80 80 443                # stand-in: a web site and the update mirror
  ip netns exec srv dnsmasq --no-daemon --no-resolv --no-hosts --listen-address=10.40.20.53 --bind-interfaces \
     --address=/booking.examplevet.example/10.40.20.5 --address=/#/203.0.113.80 --log-queries --log-facility="$PWD/dns-internal.log" \
     >/dev/null 2>&1 & echo $! >> .pids
  ip netns exec inet dnsmasq --no-daemon --no-resolv --no-hosts --listen-address=203.0.113.53 --bind-interfaces \
     --address=/#/203.0.113.80 >/dev/null 2>&1 & echo $! >> .pids
  sleep 1; echo "lab network up: $(echo "$HOSTS" | wc -w) namespaces" ;;
down)
  [[ -f .pids ]] && xargs -r kill < .pids 2>/dev/null; rm -f .pids
  for h in srv bastion; do [[ -f /run/sshd-$h.pid ]] && kill "$(cat "/run/sshd-$h.pid")" 2>/dev/null; rm -f "/etc/ssh/sshd_lab_$h.conf"; done
  for h in $HOSTS; do ip netns del "$h" 2>/dev/null || true; done; echo "lab network removed" ;;
*) echo "usage: $0 up|down" >&2; exit 2 ;;
esac
