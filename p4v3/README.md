# P4-V3 · Network Security

Stage 4 · Infrastructure Security · Lesson 48 of 98

*One compromised machine shouldn't mean the whole network. Restrict traffic between lab segments with firewall rules.*

**Book and video:** chapter P4-V3 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Restrict traffic between lab segments, and prove every flow matches the policy.

## Before you start

A disposable lab VM; the lab runs as root with network namespaces. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `netlab.sh`
- `policy.sh`
- `matrix.py`
- `segment.nft`
- `network-worksheet.md`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start the lab network, apply the flat policy, and test every flow:

```
sudo bash netlab.sh up
sudo bash policy.sh flat
sudo python3 matrix.py         # 9 of 17 flows match the policy
```

   Save the output.
2. Write your own `segment.nft` from the policy table in `network-worksheet.md`.
3. Check the syntax with `nft -c -f segment.nft`, load it as the README shows, and run `matrix.py` until every flow matches (17 of 17).
4. Add one flow of your own to the policy and the rules, and test it.
5. Test the administration path through the bastion with `ssh -F ssh_config.lab`, and find your denied attempts in the firewall log.
6. Clean up: `sudo bash netlab.sh down`.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every flow matches the policy.
- [ ] Your own flow is in the policy, the rules, and the test.
- [ ] You've found a denied attempt in the log.

## If it doesn't work

- **`nft -c` reports a syntax error.** Put each closing brace on its own line. The video's first file had the same problem.
- **Nothing appears in the log.** Logging from network namespaces needs `sudo sysctl net.netfilter.nf_log_all_netns=1`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
