# P2-V7 · Infrastructure as Code

Stage 2 · Automation and AI · Lesson 19 of 98

*What if you could rebuild your whole lab from one file? Provision a small environment with Infrastructure as Code.*

**Book and video:** chapter P2-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Provision a small environment with code, change it, detect drift, and destroy it.

## Before you start

Your lab VM and repository. Time: about 60 minutes, including the video.

## Files

In this folder:

- `main.tf`

## Steps

1. Install OpenTofu or Terraform. The commands below use `tofu`; replace it with `terraform` if you prefer.
2. Copy the kit's `main.tf` into a new folder, then:

```
tofu init
tofu plan -out=tfplan      # read it: what will be created?
tofu apply tfplan
tofu state list            # the files now exist
```

3. Change the web port: `tofu plan -var web_port=8081 -out=tfplan`. The plan shows a replacement. Apply it.
4. Delete one of the created files by hand, then run `tofu plan`. It shows the file will be created again: that's drift.
5. Clean up: `tofu destroy`.
6. Add to `.gitignore`: `.terraform/`, `*.tfstate`, `*.tfstate.*`, and `tfplan`. Commit the configuration.

## About this kit

`main.tf` manages two local files under `out/`, so it costs nothing and touches nothing outside this folder. `tofu init` downloads the `hashicorp/local` provider, so the first run needs internet access.

`out/`, `.terraform/`, `terraform.tfstate`, and `tfplan` are created when you run it. Keep them out of Git (step 6).

## You're done when

- [ ] You've applied a reviewed plan, read a replacement, and seen drift detected.
- [ ] Everything is destroyed, and no state file is in Git.

## If it doesn't work

- **`tofu: command not found`.** Follow OpenTofu's install instructions for Ubuntu, or install Terraform from HashiCorp's apt repository.
- **You deleted the folder before destroying.** State is gone, so the tool no longer knows what it made. Always destroy first.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
