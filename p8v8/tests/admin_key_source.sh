#!/usr/bin/env bash
# Acceptance test for T-06: the admin key works only from the approved admin source (127.0.0.10).
K=/home/student/labs/cybersecurity_engineering/p8v4/keys/admin-new; F=0
s() { timeout 8 ssh -q -i $K -p 2222 -o BatchMode=yes -o ConnectTimeout=3 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -b $1 vetadmin@127.0.0.1 id -un 2>/dev/null; }
[ "$(s 127.0.0.10)" = vetadmin ] && echo "PASS admin key from 127.0.0.10 (admin workstation): accepted" || { echo "FAIL admin key from 127.0.0.10 refused"; F=1; }
[ "$(s 127.0.0.78)" = vetadmin ] && { echo "FAIL admin key from 127.0.0.78 (not approved): accepted"; F=1; } || echo "PASS admin key from 127.0.0.78 (not approved): refused"
grep -q '^from="127.0.0.10"' /home/vetadmin/.ssh/authorized_keys && echo "PASS authorized_keys restricts the key's source" || { echo "FAIL no from= restriction"; F=1; }
exit $F
