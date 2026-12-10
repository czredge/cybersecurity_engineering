#!/usr/bin/env bash
# First pass. Audit after running: journalctl/systemctl status still open a root pager; see fix-pagers.sh.
# fix-privileges.sh: corrections for the ExampleVet lab findings. Lab only. Review before running.
set -euo pipefail
# Departed user: lock, expire, and remove the shell (a locked password alone doesn't stop SSH keys)
usermod -L -e 1 -s /usr/sbin/nologin dana
# Service account: no interactive login, no root-equivalent group
usermod -s /usr/sbin/nologin labapp
gpasswd -d labapp docker
# Front desk doesn't need admin
gpasswd -d bob sudo
# Contractor: only what the role needs, with a password prompt (no NOPASSWD)
cat > /etc/sudoers.d/10-contractor.new <<'RULES'
extit ALL=(root) /usr/bin/systemctl restart labapp, /usr/bin/systemctl status labapp, /usr/bin/journalctl -u labapp
RULES
visudo -cf /etc/sudoers.d/10-contractor.new
install -m 440 /etc/sudoers.d/10-contractor.new /etc/sudoers.d/10-contractor
rm /etc/sudoers.d/10-contractor.new
# Root's cron must not run a file others can edit
chown root:root /usr/local/sbin/vet-backup.sh
chmod 755 /usr/local/sbin/vet-backup.sh
