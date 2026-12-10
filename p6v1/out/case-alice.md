14:05:02.042  ## contain alice (playbook v1)
14:05:02.046  groups: alice staff clinicstaff role-webops clinical
14:05:02.059  running processes: 2
14:05:02.059    413       00:10 sh -c while :; do curl --noproxy "*" -s -m 1 -o /dev/null https://198.51.100.11/; sleep 2; done
14:05:02.059    423       00:01 sleep 2
14:05:02.059  approved
14:05:02.077  disable account: expired (blocks new logins, including SSH keys)
14:05:02.078  actions done in 0.02 s; verify separately
14:05:14.154  release alice: account re-enabled
14:05:14.175  network: Error: Could not process rule: No such file or directory
delete table inet contain
                  ^^^^^^^
14:05:33.333  ## contain alice (playbook v2)
14:05:33.338  groups: alice staff clinicstaff role-webops clinical
14:05:33.349  running processes: 2
14:05:33.349    508       00:10 sh -c while :; do curl --noproxy "*" -s -m 1 -o /dev/null https://198.51.100.11/; sleep 2; done
14:05:33.349    518       00:01 sleep 2
14:05:33.349  approved
14:05:33.362  disable account: expired (blocks new logins, including SSH keys)
14:05:33.368  network-isolate processes of uid 30033 (loopback kept, so telemetry still flows): /dev/stdin:3:90-90: Error: syntax error, unexpected '}', expecting newline or semicolon
    meta skuid 30033 ip daddr != 127.0.0.0/8 log prefix "CONTAIN-alice " level info drop }
                                                                                         ^
/dev/stdin:5:1-1: Error: syntax error, unexpected end of file
}
^
14:05:33.368  actions done in 0.02 s; verify separately
14:05:45.428  release alice: account re-enabled
14:05:45.456  network: Error: Could not process rule: No such file or directory
delete table inet contain
                  ^^^^^^^
14:06:20.086  ## contain alice (playbook v2)
14:06:20.091  groups: alice staff clinicstaff role-webops clinical
14:06:20.110  running processes: 2
14:06:20.110    621       00:10 sh -c while :; do curl --noproxy "*" -s -m 1 -o /dev/null https://198.51.100.11/; sleep 2; done
14:06:20.110    632       00:01 sleep 2
14:06:20.110  approved
14:06:20.128  disable account: expired (blocks new logins, including SSH keys)
14:06:20.137  network-isolate processes of uid 30033 (loopback kept, so telemetry still flows): ok
14:06:20.145  in place: skuid 30033 ip daddr != 127.0.0.0/8 log prefix "CONTAIN-alice " level info drop
14:06:20.145  actions done in 0.03 s; verify separately
14:06:32.217  release alice: account re-enabled
14:06:32.239  network: isolation removed
