# P5-V4 worksheet — Normalize different sources into consistent fields (LAB ONLY)

Everything here is offline and fictional: `samples.jsonl` holds the 308 raw records collected in P5-V1 and P5-V3.

```bash
pip install pyyaml
git clone --depth 1 --branch v9.5.0 https://github.com/elastic/ecs ecs-src     # ECS field definitions (generated/ecs/ecs_flat.yml)
python3 validate.py normalize        # the first draft: see what fails
python3 validate.py normalize_v2     # the fixed version
```

## 1. Golden samples first

Before writing (or asking an AI to write) a parser, choose **at least five records per source** that cover the variants you've seen (success, failure, odd lines) and write the ECS fields a correct parser must produce. Store them like `golden.jsonl`. Include at least one record you expect to *fail* to parse.

## 2. Map to ECS

For each source, list: the timestamp field and its zone, and which ECS fields you'll fill (`@timestamp`, `event.category`/`type`/`outcome`/`action`, `source.ip`, `user.name`, `host.name`, `process.*`, `http.*`, `url.path`, `dns.question.*`…). Look each one up in `ecs_flat.yml`: type, array or not, allowed values. Anything ECS doesn't have goes under your own namespace.

## 3. Timestamps

For every source, write the rule: *offset stated / epoch / UTC / no zone → declared as … / none → observed time + tag*. Check one record by hand. If a source has no timestamp, say what you'd change in collection.

## 4. Validate

Run `validate.py` with your normalizer. Record: golden matches, type problems, parse failures per source, and the cross-source time check. Fix, and run again. Keep every run's output, including the ones that got worse.

## 5. Uncertain output

Feed your normalizer a line it has never seen. It must keep `event.original`, add `_parse_failure`, and invent nothing. Show the output.

## 6. If an AI drafted your parser

Record what it got wrong and which check caught it. In the video: colour codes passed the type check but not the golden sample; a refactor caused infinite recursion that the parse-failure counts exposed.
