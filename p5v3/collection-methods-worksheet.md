# P5-V3 worksheet — Collect endpoint, server and network events (LAB ONLY)

One throwaway VM plays every role. Fictional users and data. The scripts expect the P5-V2 lab (users `vetadmin`, `bob`, the admin key and `sshd_config`) — run P5-V2's `setup.sh` first, or adapt the paths.

## Tools (versions used in the video)

- OpenTelemetry Collector **contrib** 0.164.0 (`otelcol-contrib`, from the project's GitHub releases)
- rsyslog 8.2312, nginx 1.24, dnsmasq, auditd, restic, moto 5.2.5, Python 3
- If you can reach Elastic's downloads, do the same exercise with **Elastic Agent** managed by **Fleet** (one agent policy with the System, Auditd, Nginx and AWS integrations), or Filebeat. Record which you used.

```bash
sudo useradd -r -s /usr/sbin/nologin otelcol
sudo ./start.sh otelcol        # sources, gateway, two agents (as otelcol), rsyslog, two custom collectors
sudo python3 verify.py         # one marked event per source; how long until each reaches the gateway
sudo ./stop.sh                 # by PID. Never pkill -f / pgrep -f with a pattern your own command line contains
```

## 1. Agents, least privilege

Start the agents as an unprivileged user. For each file they can't read, decide the narrowest fix (group membership, an ACL, the daemon's own `log_group` setting) and write down why it's not "run as root". **Check that each agent actually collects something**: one in the video failed silently.

## 2. Multi-record events

Look at one auditd event in `/var/log/audit/audit.log` (same serial in `msg=audit(…:SERIAL)`). Which record carries the rule's key? Which has the arguments? What would a key-only filter lose?

## 3. Syslog

Forward a network source with rsyslog over TCP in RFC 5424. Inspect a record in `central/events.json`: where is the host name? How many timestamps are in it? Write these down for P5-V4.

## 4. API pull or custom collector

Read `api_pull.py`: when does the checkpoint move, and why then? Read `restic_snapshots.py`: what does `--no-lock` prevent? Write your own collector for one source with no integration, and test what happens if it's killed mid-run.

## 5. Verify

Run `verify.py`. For each source record: arrived yes/no, delay, method, and what decides the delay (agent batch timeout, poll interval). Make sure your verifier can't match old records.

## Deliverables

Configs, collector code, `verify.py` output, and a table: source · role · method · delay · permissions granted · known gaps.
