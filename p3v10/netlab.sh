#!/usr/bin/env bash
# netlab.sh: LAB ONLY. Two network namespaces joined by a veth pair:
#   clinic (10.20.0.5)  <->  c2 (198.51.100.10 and 198.51.100.11, documentation range)
# c2 serves ./payload over HTTP on port 8000. Usage: sudo ./netlab.sh up|down
set -euo pipefail
case ${1:-} in
up)
  ip netns add clinic; ip netns add c2
  ip link add v-clinic netns clinic type veth peer name v-c2 netns c2
  ip -n clinic addr add 10.20.0.5/24 dev v-clinic; ip -n clinic link set v-clinic up; ip -n clinic link set lo up
  ip -n c2 addr add 198.51.100.10/24 dev v-c2; ip -n c2 addr add 198.51.100.11/24 dev v-c2
  ip -n c2 link set v-c2 up; ip -n c2 link set lo up
  ip -n clinic route add 198.51.100.0/24 dev v-clinic; ip -n c2 route add 10.20.0.0/24 dev v-c2
  mkdir -p payload
  ip netns exec c2 python3 -m http.server 8000 --bind 0.0.0.0 --directory payload >/dev/null 2>&1 &
  echo $! > .c2.pid; sleep 1; echo "lab network up (c2 web server pid $(cat .c2.pid))" ;;
down)
  [[ -f .c2.pid ]] && kill "$(cat .c2.pid)" 2>/dev/null; rm -f .c2.pid
  ip netns del clinic 2>/dev/null; ip netns del c2 2>/dev/null; echo "lab network removed" ;;
*) echo "usage: $0 up|down" >&2; exit 2 ;;
esac
