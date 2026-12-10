#!/usr/bin/env bash
# policy.sh: LAB ONLY. Load a forwarding policy into the router namespace.
#   flat       route everything (the starting point)
#   segment    default deny between segments; allow only the flows in the policy table; log the rest
set -euo pipefail
cd "$(dirname "$0")" || exit 1
case ${1:-} in
flat)
  ip netns exec rtr nft -c -f flat.nft && ip netns exec rtr nft -f flat.nft ;;
segment)
  ip netns exec rtr nft -c -f segment.nft          # syntax check first
  ip netns exec rtr nft -f segment.nft ;;
*) echo "usage: $0 flat|segment" >&2; exit 2 ;;
esac
echo "policy: $1"
