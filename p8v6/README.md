# P8-V6 · Response Automation

Stage 8 · Operations and Response · Lesson 88 of 98

*Analysts spend hours copying data between tools. Automate alert enrichment and case creation with SOAR.*

**Book and video:** chapter P8-V6 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Automate alert enrichment and case creation, with approvals for every change.

## Before you start

Your Stage 7 alerts and the P8-V1 test register. Time: about 75 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

The options below are the ones used in the video.

1. Give every alert a stable ID, and keep state in a small database, so re-runs and re-sends do nothing twice.
2. Enrich each alert from independent sources: assets, intelligence, change records, the test register, and account history.
3. Decide: explained alerts need a marker or a case-log line, not just a window.
4. Group alerts by source, indicator, or account within thirty minutes into cases at the highest severity.
5. Run read-only actions automatically, and require a named approver for any change.
6. Break it: take a source down, and check that alerts are held and retried. Keep both versions and their outputs.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] A second run creates nothing new.
- [ ] Every explained alert cites a marker or case-log line.
- [ ] Alerts are held, not guessed, when a source is down.
- [ ] No change runs without a named human approval.

## If it doesn't work

- **A case opens for your own change.** The change-record source was down. Hold and retry instead of deciding.
- **The wrong case-log line is cited.** Take the nearest line, preferring one written just after the alert.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
