# P6-V1 · Security Tool Roles

Stage 6 · Analytics Platforms · Lesson 64 of 98

*SIEM, EDR, SOAR: the alphabet soup explained. Learn what each security tool actually does and when you need it.*

**Book and video:** chapter P6-V1 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Map tools to monitoring and response requirements, and test one response action.

## Before you start

Your Stage 4 and Stage 5 projects, and a disposable lab VM. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `tools.csv`
- `respond-test.sh`
- `playbook.py`
- `map_tools.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. List your requirements from your Stage 4 and Stage 5 projects: the use cases to detect, and the response actions you need, such as containing an account within 15 minutes.
2. List your tools by role (SIEM, EPP, EDR, NDR, XDR, SOAR), marking each as in place or a candidate. The kit's `tools.csv` is the model.
3. Replay the test actions and see which vantage point catches each one, as the video does with `respond-test.sh`.
4. Test at least one response action with `playbook.py`, and verify it independently, for example with a packet capture that counts what still gets out.
5. Run `python3 map_tools.py`. Mark each coverage **tested**, **claimed**, or **partial**, with a note saying what's missing.
6. Name your gaps, and one primary tool and owner for each requirement.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every requirement has a primary tool, an owner, and a coverage label.
- [ ] At least one response action is verified by something other than the tool that did it.

## If it doesn't work

- **The playbook says it worked, but traffic continues.** Check each step's exit code. The video's playbook ignored a failed firewall rule.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
