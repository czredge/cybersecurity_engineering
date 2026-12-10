# P2-V1 · Command-Line Scripting

Stage 2 · Automation and AI · Lesson 13 of 98

*Stop checking servers by hand. Write a script that reports service, disk and network health in one run.*

**Book and video:** chapter P2-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Collect service, disk, and network status in one script that reports through its exit code.

## Before you start

Your lab VM with nginx. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `lab-status.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Create `lab-status.sh`. One line per check, for example:

```
#!/usr/bin/env bash
fail=0
for svc in nginx ssh; do
  if systemctl is-active --quiet "$svc"; then echo "OK   service $svc"
  else echo "FAIL service $svc"; fail=1; fi
done
used=$(df --output=pcent / | tail -1 | tr -dc '0-9')
if [ "$used" -lt 90 ]; then echo "OK   disk / ${used}%"; else echo "FAIL disk / ${used}%"; fail=1; fi
gw=$(ip route | awk '/^default/ {print $3; exit}')
if ping -c 1 -W 2 "$gw" >/dev/null; then echo "OK   gateway $gw"; else echo "FAIL gateway $gw"; fail=1; fi
exit "$fail"
```

2. Check the syntax, make it executable, and run it:

```
bash -n lab-status.sh && chmod +x lab-status.sh
./lab-status.sh; echo "exit=$?"        # all OK, exit=0
```

3. Test the failure path: `sudo systemctl stop nginx`, run it again, and expect a `FAIL` line and `exit=1`. Then `sudo systemctl start nginx`.
4. Compare yours with the kit's `lab-status.sh`, and save yours in your Stage 1 project folder.

## You're done when

- [ ] The script prints one line per check.
- [ ] It exits 0 when everything passes, and 1 when nginx is stopped.

## If it doesn't work

- **`ssh` shows FAIL.** Your VM may have no SSH server. Check another service that runs, such as `cron`.
- **Permission denied.** Run `chmod +x lab-status.sh`, or start it with `bash lab-status.sh`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
