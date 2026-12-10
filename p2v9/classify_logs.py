#!/usr/bin/env python3
"""classify_logs.py: a tiny log classifier, for P2-V9.

It generates 600 synthetic auth-log lines, each labeled benign or suspicious,
trains on 450 of them (TF-IDF features and logistic regression), tests on the
150 it has never seen, then labels new lines with a confidence.

    python3 classify_logs.py

To try your own lines, add them to NEW_LINES below and run it again.
All log lines are synthetic. The seed is fixed, so every run gives the same numbers.
"""
import random

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

SEED = 17
N_LINES = 600
TEST_SIZE = 150

NEW_LINES = [
    "sshd[2211]: Failed password for invalid user deploy from 203.0.113.77 port 41552 ssh2",
    "sshd[2214]: Accepted publickey for alice from 10.0.2.2 port 50544 ssh2: ED25519 SHA256:lab",
    "kernel: [ 812.441] e1000 0000:00:03.0 enp0s3: NIC Link is Up 1000 Mbps Full Duplex",
]

USERS = ["alice", "bob", "carol", "dave"]
BAD_USERS = ["admin", "test", "oracle", "guest", "ubuntu", "postgres", "user", "ftp"]
INSIDE = ["10.0.2.2", "10.0.2.15", "10.0.2.20"]
OUTSIDE = ["203.0.113.7", "203.0.113.9", "198.51.100.23", "198.51.100.40", "192.0.2.61"]


def make_line(rng, label):
    pid = rng.randint(1000, 9999)
    port = rng.randint(30000, 65000)
    if label == "benign":
        user, src = rng.choice(USERS), rng.choice(INSIDE)
        return rng.choice([
            f"sshd[{pid}]: Accepted publickey for {user} from {src} port {port} ssh2: ED25519 SHA256:lab",
            f"sshd[{pid}]: pam_unix(sshd:session): session opened for user {user}(uid=1000) by (uid=0)",
            f"sshd[{pid}]: pam_unix(sshd:session): session closed for user {user}",
            f"sudo: {user} : TTY=pts/0 ; PWD=/home/{user} ; USER=root ; COMMAND=/usr/bin/apt update",
            f"sudo: pam_unix(sudo:session): session opened for user root(uid=0) by {user}(uid=1000)",
            f"CRON[{pid}]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)",
            f"systemd-logind[{pid}]: New session {rng.randint(1, 90)} of user {user}.",
        ])
    user, src = rng.choice(BAD_USERS), rng.choice(OUTSIDE)
    return rng.choice([
        f"sshd[{pid}]: Failed password for invalid user {user} from {src} port {port} ssh2",
        f"sshd[{pid}]: Invalid user {user} from {src} port {port}",
        f"sshd[{pid}]: Failed password for root from {src} port {port} ssh2",
        f"sshd[{pid}]: Disconnected from authenticating user root {src} port {port} [preauth]",
        f"sudo: {rng.choice(USERS)} : user NOT in sudoers ; TTY=pts/1 ; COMMAND=/bin/bash",
        f"sudo: {rng.choice(USERS)} : 3 incorrect password attempts ; TTY=pts/1 ; COMMAND=/usr/bin/su",
    ])


def main():
    rng = random.Random(SEED)
    labels = [rng.choice(["benign", "suspicious"]) for _ in range(N_LINES)]
    lines = [make_line(rng, y) for y in labels]
    x_train, x_test, y_train, y_test = train_test_split(
        lines, labels, test_size=TEST_SIZE, random_state=SEED, stratify=labels)

    model = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=1000, random_state=SEED))
    model.fit(x_train, y_train)
    print(f"accuracy {accuracy_score(y_test, model.predict(x_test)):.2f}"
          f"   ({len(x_train)} training lines, {len(x_test)} test lines)")

    classes = list(model.classes_)
    for line in NEW_LINES:
        probs = model.predict_proba([line])[0]
        best = probs.argmax()
        print(f"{classes[best]:<10} {probs[best]:.2f}  {line}")


if __name__ == "__main__":
    main()
