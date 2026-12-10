# P3-V3 · Threats, Vulnerabilities, and Risk

Stage 3 · Security Foundations · Lesson 34 of 98

*Threat, vulnerability, risk: people mix them up constantly. Learn the difference and write your first real risk assessment.*

**Book and video:** chapter P3-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Produce a short risk assessment with a register and a one-page summary.

## Before you start

Your P3-V2 inventory. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `risks.csv`
- `risk_register.py`
- `risk-assessment-template.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Write five or six risks as one-sentence statements: *threat* exploits *vulnerability* to cause *impact* on *asset*.
2. Fill in `risks.csv`: existing controls (and whether each is **verified**), likelihood and impact on the written scales, and a rationale for each score.
3. Produce the register and heat maps: `python3 risk_register.py risks.csv`. It shows current risk and residual risk after planned treatment.
4. For the top three risks, choose a treatment (reduce, avoid, transfer, or accept) and an owner.
5. Write one page for the clinic manager with the kit's `risk-assessment-template.md`: the top risks, what you recommend, and what they're being asked to accept.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every score has a written rationale.
- [ ] The top three risks have a treatment and an owner.
- [ ] Your one-page summary says plainly what the manager is accepting.

## If it doesn't work

- **All your risks score the same.** Your scales are too vague. Write down what each level means, such as "likely: expected within a year".

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
