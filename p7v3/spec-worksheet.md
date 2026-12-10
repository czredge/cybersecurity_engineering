# P7-V3 worksheet: write a detection specification

1. **Start from a behaviour description** (P7-V1): technique, procedures, evidence per procedure, invariant evidence, gaps.
2. **Fill every field of the required detection record** (`spec-template.yaml`). Purpose and hypothesis in one or two sentences each; protected assets by inventory name.
3. **Measure the benign baseline** for the evidence you'll alert on: how often does it happen legitimately, who does it, with which process? Keep the evidence file.
4. **Plan the tests now:** at least three positive procedures, at least two negative cases from the baseline.
5. **Lint against your real environment** (`spec_lint.py`): collection plan, schema mapping *and* real parser output, audit rules / collection config for the paths, pipeline filters, asset inventory, ATT&CK version.
6. **Every gap becomes a change request** with an owner and a due date. A spec with open change requests is *blocked*, not wrong; a spec with failures needs fixing.
7. **Re-test old decisions:** filters, retention and sampling were validated against old use cases; check them against this one.
