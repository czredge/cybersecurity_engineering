# Evidence worksheet: authentication, process, file, network

Lab (disposable VM, as root, from this folder):

```bash
sudo apt-get install -y auditd inotify-tools tcpdump   # if missing
sudo ./evidence_lab.sh up       # start the four collectors
sudo ./evidence_lab.sh attack   # replay the scenario
sudo ./evidence_lab.sh down     # stop; raw evidence stays in ./evidence
sudo python3 show_evidence.py   # summary + one merged timeline
```

`evidence-summary.txt` and `sample-evidence/` are the run shown in the video, if you can't run the lab.

## 1. The four kinds

| | Authentication | Process | File | Network |
|---|---|---|---|---|
| Lab source | sshd log (VERBOSE) | auditd `execve` rule | inotify on the share | tcpdump |
| Production source at ExampleVet | | | | |
| Key fields (name 4+) | | | | |
| What it shows in this attack | | | | |
| What it **can't** show | what they did next | | who / which process | |
| On by default on Ubuntu Server? | | | | |
| Volume in this run (lines, bytes) | | 904 lines, ~205 KB | | |
| Retention needed (and why) | | | | |
| Clock source / time zone | | | | |

Hints: look at the raw files in `evidence/` as well as the summary. `ausearch -if evidence/audit.log -k proc_exec -i | less` decodes audit records. `tcpdump -nn -A -r evidence/net.pcap` shows packets.

## 2. Link them

1. Which field links a process back to a login? (Look for `auid` and `ses` in `audit.log`.)
2. Which two records disagree about order in the timeline? Why can that happen, and what would make it worse across machines?
3. The file events don't say who changed the files. Which other source could you join them with, and on what?

## 3. Back to your P3-V9 mapping

For each step, name the evidence that would turn *assumed* or *unknown* into *observed*:

| Step | Technique | Evidence today | Evidence needed (source + fields) | Available at ExampleVet? |
|---|---|---|---|---|
| | | | | |

ATT&CK v20 detection strategies list the data components for each technique (for example T1486 → DET0215, Linux analytic AN0603: File Modification and Process Creation from auditd). Use them as a starting point, not a guarantee.

## 4. Safety

Lab only. `evidence_lab.sh attack` encrypts the fictional share in `/srv/examplevet/lab7` and changes the `extit` account's `authorized_keys`. Evidence may contain usernames and paths; treat it as you would real evidence (P3-V8).
