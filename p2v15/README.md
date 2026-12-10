# P2-V15 · Connecting AI to Information

Stage 2 · Automation and AI · Lesson 27 of 98

*Generic AI doesn't know your systems. Make it answer from your own documents instead (the basics of RAG).*

**Book and video:** chapter P2-V15 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Answer questions from a small collection of lab documents, and measure the retrieval.

## Before you start

Your lab VM. An API key is optional. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `questions.txt`
- `rag_lab.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Set up the kit as its README describes. It uses spaCy's `en_core_web_lg` word vectors, which run offline.
2. Look at `docs/` (six fictional lab documents) and `questions.txt` (eight questions, each with the section that should answer it).
3. Run the evaluation, and compare keyword, semantic, and hybrid search:

```
python3 rag_lab.py eval
```

4. Look at every miss: what came back, and why?
5. Write five or six short documents about your own lab, and eight questions with known answers. Include two the documents can't answer. Run the evaluation again.
6. Ask one question with `--dry-run`, and read the full prompt that would be sent.
7. With an API key and approval only: ask for real, and check every citation against the document.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] You've compared the three search methods on known answers.
- [ ] Your two unanswerable questions get "Not in the lab documents".
- [ ] Every citation you checked matches its document.

## If it doesn't work

- **The model download fails.** Install `en_core_web_lg` from its GitHub release, as the README shows.
- **Every search scores about the same.** Check that the script averages content words only. Including every word makes all chunks look alike.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
