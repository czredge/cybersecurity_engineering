# AI-assisted components

| Component | AI role | Validation | Result | Uncertain output |
|---|---|---|---|---|
| ECS normalizer (`pipeline/normalize.py` v1) | drafted by an AI assistant before any test | 11 hand-labelled golden samples, ECS type check, parse rate | v1 9/11 (ANSI codes passed the type check; only the golden sample caught them); v3 22/22 | unparsed records keep `event.original` and get `_parse_failure`; never guessed |
| Normalizer v2 refactor | AI-assisted edit | same golden samples | regressed to 8/11 (infinite recursion), caught by parse-failure counts; fixed | as above |
| User-agent classifier (`pipeline/enrich_v2.py`) | rules drafted by an AI assistant | labelled set, then a held-out set labelled before running | v1 5 correct/2 unknown/2 WRONG; v2 held-out 3/4/0 | returns `unknown` rather than a guess |
