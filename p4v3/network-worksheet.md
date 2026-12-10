# Network worksheet: restrict traffic between lab segments

Lab only: a disposable Ubuntu VM as root (namespaces, nftables, dnsmasq, OpenSSH). Needs `nftables dnsmasq-base openssh-server python3`.
For router logs from namespaces: `sudo sysctl -w net.netfilter.nf_log_all_netns=1`, then read them with `dmesg | grep -E 'DROP-FWD|DNS-BYPASS|GUEST-INSIDE'`.

```bash
sudo ./netlab.sh up
sudo ./policy.sh flat    && sudo python3 matrix.py | tee my-flat.txt        # expect 9 of 17
sudo ./policy.sh segment && sudo python3 matrix.py | tee my-segment.txt     # expect 17 of 17
sudo ip netns exec staff1 ssh -F ssh_config.lab -o ProxyJump=none srv true  # expect: timed out
sudo ip netns exec staff1 ssh -F ssh_config.lab srv 'ip -4 -o addr show eth0'
sudo ./netlab.sh down
```

`ssh_config.lab` contains an absolute path to `.keys/labadmin`; edit `IdentityFile` to your folder. Reference outputs: `outputs/`.

## 1. Policy table first

Write the flows your environment needs *before* writing rules:

| From | To | Port/proto | Allow? | Reason | Owner |
|---|---|---|---|---|---|
| | | | | | |

## 2. Rules

Write your own `segment.nft` (or change ours). Rules: default drop; one allow per flow, with a `comment`; log what's denied; `nft -c -f` before loading. Add your flows to `FLOWS` in `matrix.py`.

## 3. Evidence

- Paste two denied log lines and say which policy row they relate to.
- Show the server's SSH log proving admin access came from the bastion.
- Show one DNS query from the internal resolver log.

## 4. What remains

1. Which allowed flows could ransomware or an intruder still use? What detection covers each (P3-V12/13)?
2. A vendor asks for "temporary" access from staff to the database. Write the exception: narrow rule, reason, owner, expiry date, and the test you'd add.
3. VPN: using `wireguard-example.conf`, explain why `AllowedIPs = 10.40.99.10/32` is safer than `10.40.0.0/16`. If your lab has WireGuard, test it.
