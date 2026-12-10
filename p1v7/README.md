# P1-V7 · Troubleshooting a Failed Connection

Stage 1 · Systems Foundations · Lesson 7 of 98

*"It can't connect" is the most common ticket in IT. Diagnose a failed connection from the command line and prove the cause with a packet capture.*

**Book and video:** chapter P1-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Diagnose two failed connections with command-line tools and a packet capture.

## Before you start

Your lab VM with nginx running. Take a snapshot first. Time: about 60 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**Set up**

1. Point a test name at the VM itself, and check that it works:

```
echo "127.0.0.1 lab-web" | sudo tee -a /etc/hosts
curl -I http://lab-web      # HTTP/1.1 200 OK
```

**Fault 1: a stopped service**

2. Stop nginx: `sudo systemctl stop nginx`
3. In a second terminal, start a capture on the loopback interface: `sudo tcpdump -i lo -n port 80`
4. In the first terminal, run `curl -I http://lab-web`. It fails at once: curl 8 reports `Couldn't connect to server`, and older versions say `Connection refused`. The capture shows the cause:

```
IP 127.0.0.1.51234 > 127.0.0.1.80: Flags [S], ...
IP 127.0.0.1.80 > 127.0.0.1.51234: Flags [R.], ...
```

5. Fix and verify: `sudo systemctl start nginx`, then `curl -I http://lab-web`.

**Fault 2: a wrong name**

6. Point the name somewhere else: `sudo sed -i 's/^127.0.0.1 lab-web$/203.0.113.99 lab-web/' /etc/hosts`
7. Run `curl -I --max-time 10 http://lab-web`. It hangs, then times out.
8. Find out why: `getent hosts lab-web` shows `203.0.113.99`. A capture with `sudo tcpdump -i any -n host 203.0.113.99` shows SYNs sent again and again, with no reply.
9. Fix and verify: point the name back to `127.0.0.1` and run `curl` again.

**Clean up:** `sudo sed -i '/lab-web/d' /etc/hosts`, then `curl -I http://localhost`.

**Record each fault like this**

| Symptom | Command that revealed the cause | Evidence | Fix | Verification |
| --- | --- | --- | --- | --- |
| curl fails at once | tcpdump on lo | SYN answered by reset | Started nginx | curl returns 200 |

## You're done when

- [ ] You have a record row for each fault, with the evidence for each.
- [ ] Your hosts file is clean, and nginx answers on localhost.

## If it doesn't work

- **tcpdump shows nothing.** Check the interface. Fault 1 needs `-i lo`, because lab-web points at 127.0.0.1.
- **Fault 2 reports `No route to host` instead of a timeout.** Some network setups answer that way. Either way, `getent hosts lab-web` reveals the wrong address.
- **`traceroute` isn't installed.** Run `sudo apt install traceroute`, or use `tracepath`, which is usually preinstalled.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
