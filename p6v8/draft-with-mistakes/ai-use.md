# AI-assisted components

| Component | AI role | Validation | Result | What it got wrong / limits |
|---|---|---|---|---|
| access tests (`test_access.py`) | test matrix drafted with an AI assistant | each expected value checked against an admin query; run twice | 15/24 → 24/24 after real fixes | one test left rows behind (D1 failed on run 3) |
| ops alert rules (`ops_check.py`) | thresholds suggested by an AI assistant | applied to an overload run and a healthy run | fire on overload; quiet when healthy after a 5 MB floor | first backlog rule fired 7 times on a healthy run |
| capacity estimate | expansion-ratio arithmetic checked by AI | recomputed by hand from measured bytes | ≈10 days headroom [estimated] | labelled estimated/assumed: not ExampleVet's real mix |
