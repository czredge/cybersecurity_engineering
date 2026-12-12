# P1-V4 · Build Your Practice Lab

Stage 1 · Systems Foundations · Lesson 4 of 98

*Every cybersecurity skill needs a safe place to practice. Build a free virtual lab, snapshot it, and prove you can restore it.*

**Book and video:** chapter P1-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Create a VM, take a recovery snapshot, and test restoration.

## Before you start

A computer with virtualization enabled, about 30 GB of free disk space, and ideally 8 GB of memory or more. Time: about 90 minutes, mostly waiting for installs.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**Build**

1. Install VirtualBox, and download the Ubuntu Server 24.04 LTS installer (ISO).
2. Create a VM called `lab-vm`: Linux, Ubuntu (64-bit), **2 CPUs**, **4096 MB** memory, a **25 GB** dynamically allocated disk, network **NAT**.
3. Attach the ISO and install Ubuntu Server with the default options. When the installer asks, name the server `lab-vm` and create a user named `student`. The lab files expect `/home/student`, and some safety checks refuse to run on any host but `lab-vm`.
4. Log in, then update and install nginx:

```
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y nginx
curl -I http://localhost
```

   Expect `HTTP/1.1 200 OK`.
5. Shut down with `sudo poweroff`. In VirtualBox, choose **Take Snapshot** and name it `clean-install`. From your computer's command line: `VBoxManage snapshot lab-vm take clean-install`.

**Break**

6. Start the VM, then:

```
sudo systemctl stop nginx
sudo rm /etc/nginx/nginx.conf
sudo systemctl start nginx
```

   The start fails. `systemctl status nginx` shows `failed`.

**Restore and verify**

7. Power off. Restore `clean-install` from the snapshot list, or run `VBoxManage snapshot lab-vm restore clean-install`. The VM must be off.
8. Start the VM and collect evidence:

```
systemctl is-active nginx        # active
ls -l /etc/nginx/nginx.conf      # the file is back
curl -I http://localhost         # HTTP/1.1 200 OK
```

## You're done when

- [ ] Your VM matches the settings above, and you've recorded them.
- [ ] A snapshot called `clean-install` exists.
- [ ] You have evidence that nginx failed after the break, and works after the restore.

## If it doesn't work

- **VirtualBox says VT-x/AMD-V is not available.** Enable virtualization in your computer's firmware (BIOS/UEFI) settings.
- **Restore is greyed out.** The VM is still running. Power it off first.
- **You use an Apple Silicon Mac.** Check VirtualBox's current support, or use UTM with the ARM64 Ubuntu Server image. The commands inside the VM are the same.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
