#!/usr/bin/env bash
# Acceptance test for T-07: the compromised admin key (SHA256:fHlRg…) is trusted nowhere on this host.
OLD=SHA256:fHlRgNTQwamzB5iTQ2GVLRRskvhylacdJMamGtflfcg; n=0; c=0
for f in /home/*/.ssh/authorized_keys /root/.ssh/authorized_keys; do [ -f "$f" ] || continue; c=$((c+1))
  ssh-keygen -lf "$f" 2>/dev/null | grep -q "$OLD" && { echo "FAIL old key trusted in $f"; n=$((n+1)); }; done
[ $n = 0 ] && echo "PASS old key in 0 of $c authorized_keys files on this host (other hosts: see T-07 procedure)"; [ $n = 0 ]
