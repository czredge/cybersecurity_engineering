#!/usr/bin/env bash
# drift_simulate.sh: LAB ONLY. Three "temporary" changes of the kind that are made during troubleshooting and never undone.
set -euo pipefail
printf '# temporary: vendor support session, remove after\nPasswordAuthentication yes\n' > /etc/ssh/sshd_config.d/10-debug.conf
ip netns exec srv nft add rule inet host input tcp dport 6379 accept          # "just for debugging"
chmod 666 /etc/examplevet-app.conf                                             # "the app couldn't read it"
echo "drift simulated: 3 changes"
