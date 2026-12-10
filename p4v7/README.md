# P4-V7 · Container and Pipeline Security

Stage 4 · Infrastructure Security · Lesson 52 of 98

*Containers and pipelines are now part of the attack surface. Secure a container deployment from build to run.*

**Book and video:** chapter P4-V7 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Secure a container deployment, from image to pipeline.

## Before you start

A disposable lab VM with Docker and cosign. Time: about 90 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `check_container.sh`
- `sock_demo.py`
- `deploy.sh`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

The options below are the ones used in the video.

1. Start a local registry: `docker run -d -p 127.0.0.1:5000:5000 registry:3`.
2. Build and run the before image, then check it, and save the output:

```
docker build -t booking-mini:before .
bash check_container.sh booking-mini:before
```

3. Run `sock_demo.py` inside the container, and explain the result. Only in a throwaway VM: it really reads the host's `/etc/shadow`.
4. Write your own Dockerfile and run options until all twelve checks pass: copy only what's needed, pin the base by digest, run as a non-root user, use a read-only root file system, drop all capabilities, and set limits.
5. Push it to the registry, sign it with cosign, and deploy it by digest with `deploy.sh`. Then try to deploy an unsigned image; it must be refused.
6. Read the workflow file, and write down who can push, who can sign, and who can deploy.

## Script options

<!-- Maintainers: list every option of each script here. The book says this README lists them. -->

## You're done when

- [ ] All twelve checks pass.
- [ ] Only signed images, deployed by digest, are accepted.
- [ ] You've written down who can push, sign, and deploy.

## If it doesn't work

- **The base image pull fails.** Docker Hub limits anonymous pulls; sign in, or wait.
- **A check flags a file path as a secret.** Match secret names exactly; the video's first checker had the same bug.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
