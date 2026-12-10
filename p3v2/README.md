# P3-V2 · Assets and Trust Boundaries

Stage 3 · Security Foundations · Lesson 33 of 98

*You can't protect what you haven't listed. Build an asset inventory and draw the trust boundaries attackers cross.*

**Book and video:** chapter P3-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Build an asset inventory and a data-flow diagram, and check them against reality.

## Before you start

Your lab VM. Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `asset-inventory.csv`
- `inventory_check.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start with the data: what the organization holds, and where it lives. Then list assets in all six categories, each with an owner. Use the kit's `asset-inventory.csv` as the model.
2. Compare the inventory with what's actually listening on your server:

```
sudo python3 inventory_check.py
```

   It needs `sudo` to see other users' services. Reconcile every difference: add the asset, or remove the service.
3. Draw the data-flow diagram in Mermaid, starting from the kit's `dataflow.mmd`. Number the flows and mark the trust boundaries. Render it in the Mermaid Live Editor, or with `npx @mermaid-js/mermaid-cli -i dataflow.mmd -o dataflow.svg`.
4. Pick three flows that cross a boundary, and answer the four questions from the video for each.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] Every asset has an owner, in one of six categories.
- [ ] The inventory and the server agree, or each difference is explained.
- [ ] Your diagram numbers every flow and marks every trust boundary.

## If it doesn't work

- **`inventory_check.py` shows no process names.** Run it with `sudo`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
