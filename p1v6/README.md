# P1-V6 · Addresses, Ports, and DNS

Stage 1 · Systems Foundations · Lesson 6 of 98

*IP address, gateway, DNS, open ports: four things every analyst checks first. Map them on a real machine and work out its subnet.*

**Book and video:** chapter P1-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map your lab VM's address, gateway, DNS server, and listening ports, then calculate its subnet.

## Before you start

Your lab VM from P1-V4. Time: about 45 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**On your lab VM**

```
$ ip -4 addr show enp0s3 | grep inet
    inet 10.0.2.15/24 brd 10.0.2.255 scope global dynamic enp0s3
$ ip route | grep default
default via 10.0.2.2 dev enp0s3 proto dhcp ...
$ resolvectl status | grep 'DNS Servers'
       DNS Servers: 10.0.2.3
$ getent hosts example.com
$ sudo ss -ltnup
```

The values shown are VirtualBox NAT defaults; yours may differ. In the `ss` output, look for nginx on port 80 and the local DNS stub on `127.0.0.53:53`.

**On Windows:** `ipconfig /all` shows the address, gateway, and DNS servers. `nslookup example.com` does a lookup, and `Get-NetTCPConnection -State Listen` lists listening ports.

**Then calculate:** for `10.0.2.15/24`, the network address is `10.0.2.0`, the broadcast address is `10.0.2.255`, and there are 254 addresses for devices. Do the same for your own values.

## You're done when

- [ ] You've recorded your address, prefix, gateway, DNS server, and every listening port.
- [ ] You've worked out your network address, broadcast address, and number of device addresses.
- [ ] You can explain each listening port, or you've written it down as a question.

## If it doesn't work

- **`/etc/resolv.conf` says `127.0.0.53`.** That's Ubuntu's local resolver stub. `resolvectl status` shows the real upstream server.
- **`getent hosts` returns nothing.** The VM may have no internet access. Check the gateway first (P1-V7).

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
