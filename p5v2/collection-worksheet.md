# P5-V2 worksheet — Create a collection plan tied to security use cases (LAB ONLY)

Run on a throwaway VM (the scripts create users, an nftables table and audit rules). Fictional users and data. Tested on Ubuntu 24.04 with auditd, dnsmasq, nftables, OpenSSH, restic, `bind9-dnsutils`, and moto 5.2.5 (`pip install "moto[server]" boto3`).

```bash
sudo apt-get install -y auditd dnsmasq nftables openssh-server restic bind9-dnsutils curl
# edit L=/home/student/labs/cybersecurity_engineering/p5v2 in the scripts to your folder
sudo ./setup.sh
sudo ./start.sh default && sudo ./tests.sh && sudo python3 check.py default    # what the defaults give you
sudo ./stop.sh
sudo ./start.sh plan && sudo ./tests.sh && sudo python3 check.py plan          # with the plan
sudo ./baseline.sh 120                                                          # normal activity, for volume
sudo ./stop.sh
```

If your system's resolver already uses port 53 on 127.0.0.2, change `listen-address` in `dnsmasq.conf`. If your shell has `HTTPS_PROXY` set, read the UC5 note in `collection-plan.csv` first.

## 1. Use cases

From your Stage 4 `residual.md`, pick 4–6 techniques with monitoring needs. For each, write: the use case in one line, the **question** an analyst must answer, the ATT&CK technique, and the evidence type (authentication, process, file, DNS, network, cloud audit).

## 2. Defaults

Write one test action per use case (`tests.sh` shows the pattern) and a check that finds its evidence (`check.py`). Run them with default configuration. Record PASS/FAIL and, for each FAIL, *why* nothing was recorded.

## 3. The smallest change

For each FAIL, the smallest configuration change that records the evidence. Prefer a narrow rule (one executable, one directory) over "log everything". Write down the exact config.

## 4. Validate

Run the tests again. Every use case must PASS before the plan counts. Keep the failed runs and what caused them. (The video's: an unquoted `>=` in an audit rule, a proxy hiding egress, and a bug in the test itself.)

## 5. Volume

Run normal activity for at least two minutes with the plan on. Measure bytes per source. Look for records **no rule asked for** (auditd PAM session records were 55% in the video). Extrapolate per day and label it **[estimated]**: say what you assumed.

## 6. The plan

Fill in `collection-plan.csv` for your environment: `use_case, question_it_answers, attack, evidence_type, source, required_fields, scope, config, on_by_default, validation_test, validated, volume_mb_day_estimated, retention, priority, owner, notes`. Include a row for the unplanned volume, with a decision.
