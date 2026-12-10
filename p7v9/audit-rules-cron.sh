#!/usr/bin/env bash
# LAB ONLY (root): DET-001 CR-1 cron watches; start auditd first if needed
auditctl -s | grep -q "pid 0" && { auditd; sleep 1; }
auditctl -w /etc/crontab -p wa -k cron_file
auditctl -w /etc/cron.d -p wa -k cron_file
auditctl -w /etc/cron.hourly -p wa -k cron_file
auditctl -w /etc/cron.daily -p wa -k cron_file
auditctl -w /etc/cron.weekly -p wa -k cron_file
auditctl -w /etc/cron.monthly -p wa -k cron_file
auditctl -w /var/spool/cron -p wa -k cron_file
