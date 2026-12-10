# Runbook: SSH access

## Who can log in
Only named user accounts with SSH keys can log in. Password authentication is disabled in /etc/ssh/sshd_config.d/10-lab.conf.

## Root access
Direct root login over SSH is disabled in the lab (PermitRootLogin no). Administrators log in as themselves and use sudo. Verify the effective setting with `sudo sshd -T | grep permitrootlogin`.

## Adding a user's key
Append the public key to ~/.ssh/authorized_keys for that user, with permissions 600 on the file and 700 on ~/.ssh.
