# AI-assisted components

| Component | AI role | Validation | Result | Uncertain output |
|---|---|---|---|---|
| ECS normalizer (`pipeline/normalize.py` v1) | drafted by an AI assistant before any test | tested on our data | v1 9/11 (ANSI codes passed the type check; only the golden sample caught them); v3 22/22 | unparsed records keep `event.original` and get `_parse_failure`; never guessed |
| Normalizer v2 refactor | AI-assisted edit | re-ran it | regressed to 8/11 (infinite recursion), caught by parse-failure counts; fixed | as above |
| User-agent classifier (`pipeline/enrich_v2.py`) | rules drafted by an AI assistant | looked right | |
