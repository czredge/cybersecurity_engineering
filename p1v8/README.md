# P1-V8 · Identity Fundamentals

Stage 1 · Systems Foundations · Lesson 8 of 98

*Most breaches start with an account, not an exploit. Create users and groups, then verify each one can do only what it should.*

**Book and video:** chapter P1-V8 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Create accounts, and prove that each one has exactly the access intended.

## Before you start

Your lab VM. Take a snapshot first. Time: about 45 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `auth.log`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Create a group and two users. Only bob joins the group:

```
sudo groupadd webteam
sudo useradd -m -s /bin/bash bob
sudo useradd -m -s /bin/bash carol
sudo usermod -aG webteam bob
id bob        # groups include webteam
id carol      # no webteam
```

2. Create a folder that only the group can write to:

```
sudo mkdir -p /srv/site
sudo chown root:webteam /srv/site
sudo chmod 770 /srv/site
ls -ld /srv/site    # drwxrwx--- root webteam
```

3. Test as each user:

```
$ sudo -u bob touch /srv/site/bob.txt
$ sudo -u carol touch /srv/site/carol.txt
touch: cannot touch '/srv/site/carol.txt': Permission denied
```

4. Find your sudo commands in the log: `sudo grep 'sudo:' /var/log/auth.log | tail -5`. If there's no `auth.log`, use `journalctl _COMM=sudo`.
5. Clean up: `sudo userdel -r bob`, `sudo userdel -r carol`, `sudo groupdel webteam`, and `sudo rm -r /srv/site`. Or restore your snapshot.

## You're done when

- [ ] bob can write to `/srv/site`, and carol is denied.
- [ ] You've recorded each command and its result.
- [ ] You've found your own sudo commands in the log.

## If it doesn't work

- **bob is denied too.** Check `id bob`. A user already logged in must log out and back in for a new group to apply; `sudo -u` starts a fresh session, so it works at once.
- **New files don't belong to the group.** That's expected with `chmod 770`. `chmod 2770` makes new files inherit the folder's group.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
