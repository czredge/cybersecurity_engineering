# P7-V1 worksheet: describe a behaviour and its observable evidence

1. **Technique:** pick one relevant to your environment (your Stage 3–5 threat model or use cases). `python3 attack_lookup.py TXXXX.XXX` → tactics, platforms, the log sources its analytics name. Note the ATT&CK version.
2. **Procedures:** at least three ways to do it, in a lab, with a harmless payload; write the cleanup first, and check it left nothing behind (hash the locations before, after, and after cleanup).
3. **Evidence per procedure:** turn on the telemetry the analytics name; record, for each procedure, what was seen, by which source, with which process and account. Query each source separately and check the counts make sense before trusting them.
4. **Invariant vs incidental:** which evidence every procedure had to produce, and which depended on a choice (tool, shell, language, owner).
5. **Gaps:** fields that were empty or misleading (identity, owner), parts of the behaviour that left no evidence, sources you couldn't run.
6. **Write it up** like `behavior.md`: tactic, technique + version, procedures, evidence table, invariant, gaps.
