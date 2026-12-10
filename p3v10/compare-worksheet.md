# Compare: block the IP vs detect the behavior

Lab: `sudo ./netlab.sh up`, then `sudo ./pyramid_demo.sh` (lab VM only; it creates and wipes `/srv/examplevet/lab7`). Reference output: `demo-output.txt`. Clean up: `sudo ./netlab.sh down`.

## 1. Where does each sit on the pyramid?

| Indicator / detection | Pyramid level | Why |
|---|---|---|
| block 198.51.100.10 | IP addresses (easy) | |
| sha256 blocklist | | |
| `*.age` extension, `READ_ME` note | | |
| "more than 20 files changed in 5 min" | | |

## 2. Compare

| Question | Block the IP | Detect the behavior |
|---|---|---|
| What relevant threat does it address? | | |
| How does the attacker evade it? What does that cost them? | change address · minutes | |
| How often will it fire on legitimate activity? | | |
| What does an alert make an analyst do? | | |
| Time and effort to deploy | | |
| Maintenance (who updates it, how often) | | |
| How long is it useful? | | |
| What evidence shows it works? (which demo step) | | |
| What remains undetected? | | |

Example row, filled in: *How does the attacker evade the behavior detection?* Encrypt fewer files per run, use another extension, leave no note (step 8). Cost: the attack takes 3 runs instead of 1 here, and much longer on a real share, which gives other detections and people time to notice.

## 3. Improve the detection

Change `detect_mass_change.sh` (keep a copy of the original) so that:

- the slow variant in step 8 is caught, and
- the planned migration in step 7 either doesn't alert, or alerts with enough context to close it quickly.

Ideas to test, not answers: count files *created* with any unfamiliar extension; compare with the number of files *deleted*; look at a longer window; allow-list a change that's announced in advance (and think about how an attacker could abuse that allow-list).

Rerun `pyramid_demo.sh` and record: steps 6, 7 and 8, before and after.

## 4. Conclusion (3–5 sentences)

Which would you deploy first at ExampleVet, and which would you invest in? What does each cost you, and what does each cost the attacker?
