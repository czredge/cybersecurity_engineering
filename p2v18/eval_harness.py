#!/usr/bin/env python3
"""eval_harness.py: compare log classifiers against known answers (golden.tsv).

  python3 eval_harness.py rules              # keyword rules (like P2-V14's --mock)
  python3 eval_harness.py ml                 # TF-IDF + logistic regression trained on templated data (like P2-V9)
  python3 eval_harness.py llm --repeats 5    # Claude API via classify_logs_api.py (needs ANTHROPIC_API_KEY)
  python3 eval_harness.py rules --misses     # also list every wrong answer

Measures: accuracy, recall per label, a confusion matrix, consistency across repeated runs,
latency per line, and estimated cost. Usefulness needs a person: see rubric.md.
"""
import argparse
import random
import re
import statistics
import sys
import time

LABELS = ["benign", "suspicious", "needs_review"]


def load_golden(path="golden.tsv"):
    rows = [ln.rstrip("\n").split("\t") for ln in open(path, encoding="utf-8")][1:]
    return [r[1] for r in rows], [r[0] for r in rows]


# ---------- system 1: keyword rules ----------
RULES = [(r"invalid user|Invalid user|authenticating user root|/etc/shadow|incorrect password attempts|UID=0|\| ?sh\b|Accepted password for root", "suspicious"),
         (r"Accepted password|FAILURE|error|Out of memory|UFW BLOCK|Stopped ufw", "needs_review")]


def rules_classify(lines):
    out = []
    for ln in lines:
        out.append(next((lab for pat, lab in RULES if re.search(pat, ln)), "benign"))
    return out, None


# ---------- system 2: ML trained on templated synthetic data ----------
def templated(n, seed=7):
    r = random.Random(seed)
    users, bad = ["alice", "bob", "carol"], ["admin", "test", "oracle", "guest"]
    inn, ext = ["192.168.1.20", "10.0.2.15"], ["203.0.113.77", "198.51.100.23"]
    T = {"benign": [lambda: f"sshd: Accepted publickey for {r.choice(users)} from {r.choice(inn)} port {r.randint(40000, 60000)}",
                    lambda: f"sshd: session closed for user {r.choice(users)}",
                    lambda: "CRON: (root) CMD (/usr/local/bin/lab-status.sh)",
                    lambda: f"sudo: {r.choice(users)} : COMMAND=/usr/bin/systemctl status nginx"],
         "suspicious": [lambda: f"sshd: Failed password for invalid user {r.choice(bad)} from {r.choice(ext)} port {r.randint(40000, 60000)}",
                        lambda: f"sshd: Disconnected from authenticating user root {r.choice(ext)} [preauth]",
                        lambda: f"sudo: {r.choice(users)} : 3 incorrect password attempts ; COMMAND=/bin/bash"],
         "needs_review": [lambda: f"sshd: Accepted password for {r.choice(users)} from {r.choice(ext)} port {r.randint(40000, 60000)}",
                          lambda: "systemd: nginx.service: Main process exited, code=exited, status=1/FAILURE",
                          lambda: "kernel: Out of memory: Killed process 4242 (python3)"]}
    data = [(r.choice(T[lab])(), lab) for lab in LABELS for _ in range(n)]
    r.shuffle(data)
    return [d[0] for d in data], [d[1] for d in data]


_ML = {}


def ml_classify(lines):
    if "model" not in _ML:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        X, y = templated(200)
        cut = int(len(X) * 0.75)
        vec = TfidfVectorizer(token_pattern=r"[A-Za-z]+")
        model = LogisticRegression(max_iter=1000).fit(vec.fit_transform(X[:cut]), y[:cut])
        held = model.predict(vec.transform(X[cut:]))
        _ML.update(model=model, vec=vec, held=sum(a == b for a, b in zip(held, y[cut:])) / len(held))
        print(f"note: ML accuracy on held-out *templated* lines: {_ML['held']:.2f}", file=sys.stderr)
    return list(_ML["model"].predict(_ML["vec"].transform(lines))), None


# ---------- system 3: Claude API (P2-V14 script) ----------
def llm_classify(lines):
    import os
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ERROR ANTHROPIC_API_KEY is not set: the llm system needs a key (and approval)")
    import anthropic
    import classify_logs_api as api
    results, usage, _ = api.classify(anthropic.Anthropic(max_retries=2), lines)
    by_line = {r["line"]: r["label"] for r in results}
    return [by_line[i] for i in range(1, len(lines) + 1)], usage


SYSTEMS = {"rules": rules_classify, "ml": ml_classify, "llm": llm_classify}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("system", choices=list(SYSTEMS))
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--misses", action="store_true")
    ap.add_argument("--golden", default="golden.tsv", help="file of known answers (label<TAB>line<TAB>why)")
    ap.add_argument("--price-in", type=float, default=1.00, help="example $/million input tokens; use real rates")
    ap.add_argument("--price-out", type=float, default=5.00, help="example $/million output tokens; use real rates")
    a = ap.parse_args()

    lines, truth = load_golden(a.golden)
    runs, secs, cost = [], [], 0.0
    for _ in range(a.repeats):
        t0 = time.perf_counter()
        pred, usage = SYSTEMS[a.system](lines)
        secs.append(time.perf_counter() - t0)
        runs.append(pred)
        if usage:
            cost += usage.input_tokens / 1e6 * a.price_in + usage.output_tokens / 1e6 * a.price_out
    pred = runs[0]
    n = len(truth)
    acc = sum(p == t for p, t in zip(pred, truth)) / n
    consistent = sum(len({r[i] for r in runs}) == 1 for i in range(n)) / n

    print(f"system: {a.system}   test set: {a.golden} ({n} lines)   runs: {a.repeats}")
    print(f"accuracy        {acc:.2f}   ({sum(p == t for p, t in zip(pred, truth))}/{n}, first run)")
    for lab in LABELS:
        idx = [i for i, t in enumerate(truth) if t == lab]
        print(f"recall {lab:<13} {sum(pred[i] == lab for i in idx)}/{len(idx)}")
    print(f"consistency     {consistent:.2f}   (lines with the same label in every run)")
    per_line_ms = [s / n * 1000 for s in secs]
    print(f"latency         {statistics.median(per_line_ms):.3f} ms/line median   (whole batch {statistics.median(secs) * 1000:.1f} ms)")
    print(f"est. cost       ${cost / a.repeats:.4f} per run" + ("   (example rates)" if a.system == "llm" else "   (runs locally)"))
    print("\nconfusion (rows = known answer, columns = predicted)")
    print(" " * 14 + "".join(f"{lab[:12]:>13}" for lab in LABELS))
    for t in LABELS:
        print(f"{t:<14}" + "".join(f"{sum(1 for p, tt in zip(pred, truth) if tt == t and p == q):>13}" for q in LABELS))
    if a.misses:
        print("\nmisses")
        for p, t, ln in zip(pred, truth, lines):
            if p != t:
                print(f"  want {t:<12} got {p:<12} {ln[16:96]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
