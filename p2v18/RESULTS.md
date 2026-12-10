# Results from production (Ubuntu 24.04, Python 3.13, scikit-learn 1.9.1)

| System | Test set | Accuracy | Suspicious recall | Consistency | Latency (per line) | Cost per run |
|---|---|---|---|---|---|---|
| ml (TF-IDF + LR) | its own templated held-out data | 1.00 | — | — | — | local |
| ml | golden.tsv (24) | 0.62 (15/24) | 5/8 | 1.00 (3 runs) | ~0.05 ms | local |
| ml | holdout.tsv (14) | 0.64 (9/14) | 2/5 | 1.00 | ~0.04 ms | local |
| rules (written while looking at golden.tsv) | golden.tsv | 0.96 (23/24) | 8/8 | 1.00 | ~0.003 ms | local |
| rules | holdout.tsv | 0.29 (4/14) | 0/5 | 1.00 | ~0.004 ms | local |
| llm | — | not run (no API key in production) | | | | |

Latency numbers vary by machine. Run the llm system yourself, with approval, using `--repeats 5`.
