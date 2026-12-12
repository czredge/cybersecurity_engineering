# Cybersecurity Engineering: lab files

<a href="https://payhip.com/b/4TnLz"><img src="assets/cover.jpg" alt="Cybersecurity Engineering, the companion book to the video course" width="320"></a>

Lab files for the **Cybersecurity Engineering** video course and its companion book: one folder per lesson, with the scripts, configuration files, sample data, and worksheets for that lesson's lab.

**Get the book and the videos:** [payhip.com/b/4TnLz](https://payhip.com/b/4TnLz). The book explains every lab step by step, and each chapter links to its video lesson: 98 lessons in 9 stages and a professional capstone.

## Get the files

Inside your practice lab VM. Lesson P1-V4 shows you how to build it, with the hostname `lab-vm` and a user named `student`: the lab files expect `/home/student/labs/cybersecurity_engineering`, and some safety checks refuse to run on any other host.

```
mkdir -p ~/labs && cd ~/labs
git clone https://github.com/czredge/cybersecurity_engineering
ls cybersecurity_engineering   # p1v1  p1v2  ...
```

Without Git, choose **Code**, then **Download ZIP**, unzip it in `~/labs`, and rename the unzipped folder, `cybersecurity_engineering-main`, to `cybersecurity_engineering`. To get updates later, run `git pull` in `~/labs/cybersecurity_engineering`.

## How it's organized

Each lesson has its own folder, named after the lesson: `p1v5` is Stage 1, lesson 5. Start with the folder's `README.md`: it has the lab's goal, files, steps, a "You're done when" checklist, and fixes for common problems. If a step in the book and a folder's README differ, the README wins: it's updated when tools change.

**Recorded runs.** Folders named `out/`, `outputs/`, `evidence/`, `sample-evidence/` and `sample-run/` hold the real results of each lesson's run: logs, before-and-after copies of files, and evidence. They're for reading and comparing, not for running. They show paths from the machine the lessons were recorded on, such as `/home/claude/p5v2/lab`. In your lab, use the paths in the lesson's README steps instead, under `~/labs/cybersecurity_engineering/`.

## Lessons

### Stage 1 · Systems Foundations

| Folder | Lesson |
| --- | --- |
| [`p1v1`](p1v1/) | P1-V1 · How Computers Work |
| [`p1v2`](p1v2/) | P1-V2 · What Happens When You Run a Program |
| [`p1v3`](p1v3/) | P1-V3 · Files, Processes, and Services Explained |
| [`p1v4`](p1v4/) | P1-V4 · Build Your Practice Lab |
| [`p1v5`](p1v5/) | P1-V5 · Storage and Recovery |
| [`p1v6`](p1v6/) | P1-V6 · Addresses, Ports, and DNS |
| [`p1v7`](p1v7/) | P1-V7 · Troubleshooting a Failed Connection |
| [`p1v8`](p1v8/) | P1-V8 · Identity Fundamentals |
| [`p1v9`](p1v9/) | P1-V9 · Applications and Databases |
| [`p1v10`](p1v10/) | P1-V10 · Cloud Fundamentals |
| [`p1v11`](p1v11/) | P1-V11 · AI as a Learning Assistant |
| [`p1v12`](p1v12/) | P1-V12 · Stage 1 Project: Build, Break, Restore |

### Stage 2 · Automation and AI

| Folder | Lesson |
| --- | --- |
| [`p2v1`](p2v1/) | P2-V1 · Command-Line Scripting |
| [`p2v2`](p2v2/) | P2-V2 · Python Fundamentals |
| [`p2v3`](p2v3/) | P2-V3 · Git and Collaboration |
| [`p2v4`](p2v4/) | P2-V4 · Containers |
| [`p2v5`](p2v5/) | P2-V5 · CI/CD |
| [`p2v6`](p2v6/) | P2-V6 · Configuration Management |
| [`p2v7`](p2v7/) | P2-V7 · Infrastructure as Code |
| [`p2v8`](p2v8/) | P2-V8 · Technical Communication |
| [`p2v9`](p2v9/) | P2-V9 · How AI Works |
| [`p2v10`](p2v10/) | P2-V10 · Understanding LLMs |
| [`p2v11`](p2v11/) | P2-V11 · Writing Useful Prompts |
| [`p2v12`](p2v12/) | P2-V12 · Verifying AI Outputs |
| [`p2v13`](p2v13/) | P2-V13 · AI for IT Work |
| [`p2v14`](p2v14/) | P2-V14 · AI APIs |
| [`p2v15`](p2v15/) | P2-V15 · Connecting AI to Information |
| [`p2v16`](p2v16/) | P2-V16 · Workflows and Agents |
| [`p2v17`](p2v17/) | P2-V17 · Securing AI Use |
| [`p2v18`](p2v18/) | P2-V18 · Evaluating AI Results |
| [`p2v19`](p2v19/) | P2-V19 · Stage 2 Projects |

### Stage 3 · Security Foundations

| Folder | Lesson |
| --- | --- |
| [`p3v1`](p3v1/) | P3-V1 · Security Objectives |
| [`p3v2`](p3v2/) | P3-V2 · Assets and Trust Boundaries |
| [`p3v3`](p3v3/) | P3-V3 · Threats, Vulnerabilities, and Risk |
| [`p3v4`](p3v4/) | P3-V4 · Security Principles |
| [`p3v5`](p3v5/) | P3-V5 · Cryptography and Trust |
| [`p3v6`](p3v6/) | P3-V6 · Threat Modeling |
| [`p3v7`](p3v7/) | P3-V7 · The Security Lifecycle |
| [`p3v8`](p3v8/) | P3-V8 · Professional Practice |
| [`p3v9`](p3v9/) | P3-V9 · MITRE ATT&CK Fundamentals |
| [`p3v10`](p3v10/) | P3-V10 · The Pyramid of Pain |
| [`p3v11`](p3v11/) | P3-V11 · From Behavior to Evidence |
| [`p3v12`](p3v12/) | P3-V12 · Comparing Detection Proposals |
| [`p3v13`](p3v13/) | P3-V13 · Detection Priorities and Blind Spots |
| [`p3v14`](p3v14/) | P3-V14 · Stage 3 Project |

### Stage 4 · Infrastructure Security

| Folder | Lesson |
| --- | --- |
| [`p4v1`](p4v1/) | P4-V1 · Identity Security |
| [`p4v2`](p4v2/) | P4-V2 · Endpoint and Server Security |
| [`p4v3`](p4v3/) | P4-V3 · Network Security |
| [`p4v4`](p4v4/) | P4-V4 · Application Security Fundamentals |
| [`p4v5`](p4v5/) | P4-V5 · Data Protection |
| [`p4v6`](p4v6/) | P4-V6 · Cloud Security |
| [`p4v7`](p4v7/) | P4-V7 · Container and Pipeline Security |
| [`p4v8`](p4v8/) | P4-V8 · Vulnerability Management |
| [`p4v9`](p4v9/) | P4-V9 · Stage 4 Project |

### Stage 5 · Data Engineering

| Folder | Lesson |
| --- | --- |
| [`p5v1`](p5v1/) | P5-V1 · Telemetry Fundamentals |
| [`p5v2`](p5v2/) | P5-V2 · Collection Requirements |
| [`p5v3`](p5v3/) | P5-V3 · Collection Methods |
| [`p5v4`](p5v4/) | P5-V4 · Parsing and Normalization |
| [`p5v5`](p5v5/) | P5-V5 · Enrichment |
| [`p5v6`](p5v6/) | P5-V6 · Reliable Ingestion |
| [`p5v7`](p5v7/) | P5-V7 · Storage and Lifecycle |
| [`p5v8`](p5v8/) | P5-V8 · Data Quality and Cost |
| [`p5v9`](p5v9/) | P5-V9 · Stage 5 Project |

### Stage 6 · Analytics Platforms

| Folder | Lesson |
| --- | --- |
| [`p6v1`](p6v1/) | P6-V1 · Security Tool Roles |
| [`p6v2`](p6v2/) | P6-V2 · Platform Architecture |
| [`p6v3`](p6v3/) | P6-V3 · Search and Analytics |
| [`p6v4`](p6v4/) | P6-V4 · Dashboards and Reporting |
| [`p6v5`](p6v5/) | P6-V5 · Platform Protection |
| [`p6v6`](p6v6/) | P6-V6 · Reliability and Operations |
| [`p6v7`](p6v7/) | P6-V7 · Advanced Distributed Design |
| [`p6v8`](p6v8/) | P6-V8 · Stage 6 Project |

### Stage 7 · Detection Engineering

| Folder | Lesson |
| --- | --- |
| [`p7v1`](p7v1/) | P7-V1 · Attacker Behavior |
| [`p7v2`](p7v2/) | P7-V2 · Threat Intelligence |
| [`p7v3`](p7v3/) | P7-V3 · Detection Requirements |
| [`p7v4`](p7v4/) | P7-V4 · Detection Logic |
| [`p7v5`](p7v5/) | P7-V5 · Detection Validation |
| [`p7v6`](p7v6/) | P7-V6 · Tuning and Maintenance |
| [`p7v7`](p7v7/) | P7-V7 · Threat Hunting |
| [`p7v8`](p7v8/) | P7-V8 · Anomaly Detection |
| [`ai-triage`](ai-triage/) | Book only · AI in Detection and Triage |
| [`p7v9`](p7v9/) | P7-V9 · Coverage and Effectiveness |
| [`p7v10`](p7v10/) | P7-V10 · Measuring Detection Value |
| [`p7v11`](p7v11/) | P7-V11 · Stage 7 Project |

### Stage 8 · Operations and Response

| Folder | Lesson |
| --- | --- |
| [`p8v1`](p8v1/) | P8-V1 · Alert Triage |
| [`p8v2`](p8v2/) | P8-V2 · Investigation |
| [`p8v3`](p8v3/) | P8-V3 · Case Management |
| [`p8v4`](p8v4/) | P8-V4 · Containment |
| [`p8v5`](p8v5/) | P8-V5 · Eradication and Recovery |
| [`p8v6`](p8v6/) | P8-V6 · Response Automation |
| [`p8v7`](p8v7/) | P8-V7 · Incident Communication |
| [`p8v8`](p8v8/) | P8-V8 · Continuous Improvement |
| [`p8v9`](p8v9/) | P8-V9 · Stage 8 Project |

### Stage 9 · Security Architecture

| Folder | Lesson |
| --- | --- |
| [`p9v1`](p9v1/) | P9-V1 · Business Requirements and Risk |
| [`p9v2`](p9v2/) | P9-V2 · Architecture and Trust |
| [`p9v3`](p9v3/) | P9-V3 · Control Selection |
| [`p9v4`](p9v4/) | P9-V4 · Detection Architecture |
| [`p9v5`](p9v5/) | P9-V5 · Operating Model and Economics |
| [`p9v6`](p9v6/) | P9-V6 · Design Review and Communication |

### Professional Capstone

| Folder | Lesson |
| --- | --- |
| [`capstone`](capstone/) | Capstone · Build, Monitor and Defend It All |

## Safety

Run the labs only in your own practice lab. Everything here uses fictional data, documentation address ranges, and `.example` domains. Never point these files at systems you don't own or don't have written permission to test.

## Versions

Built and tested in 2026 with Ubuntu 24.04 LTS, Python 3.12 and 3.13, PostgreSQL 16, OpenSSH 9.6, nginx 1.24 and 1.27, Docker 29, the OpenTelemetry Collector 0.164, HAProxy 2.8, OpenTofu 1.8, and MITRE ATT&CK v20. Tools change: adjust commands and versions to match yours.

## ATT&CK

Some lab files include MITRE ATT&CK technique IDs and names. See [NOTICE-MITRE-ATTACK.md](NOTICE-MITRE-ATTACK.md).

## License

Copyright © 2026 CZREdge®. All rights reserved. Provided for learners of the Cybersecurity Engineering course, for education in an isolated lab, without warranty.
