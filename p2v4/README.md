# P2-V4 · Containers

Stage 2 · Automation and AI · Lesson 16 of 98

*"It works on my machine" ends here. Deploy an app in a container, break it, and troubleshoot it like a pro.*

**Book and video:** chapter P2-V4 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Deploy lab-web in a container, then cause and fix two faults.

## Before you start

Your lab VM and Git repository. Take a snapshot first. Time: about 75 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `Dockerfile`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Install Docker: `sudo apt install -y docker.io`, then `sudo usermod -aG docker $USER`, and log out and back in.
2. Write a `Dockerfile` next to a `site/` folder holding your page:

```
FROM nginx:1.27-alpine
COPY site/ /usr/share/nginx/html/
```

   Pin a version tag. If a newer stable nginx tag exists, use it.
3. Build, run, and prove it works:

```
docker build -t lab-web:1.0 .
docker run -d --name lab-web -p 8080:80 lab-web:1.0
curl -I http://localhost:8080      # HTTP/1.1 200 OK
docker logs lab-web                # your request appears
```

4. **Fault 1, port conflict:** start a second container on the same port: `docker run -d --name lab-web2 -p 8080:80 lab-web:1.0`. Record the error: `Bind for 0.0.0.0:8080 failed: port is already allocated`. Remove it with `docker rm lab-web2`.
5. **Fault 2, wrong mapping:** `docker rm -f lab-web`, then run it with `-p 8080:8080`. `curl http://localhost:8080` fails with `Recv failure: Connection reset by peer`. Check `docker port lab-web`, then fix the mapping to `8080:80`.
6. Commit the Dockerfile to your repository.

## You're done when

- [ ] curl returns 200 from port 8080, and the request appears in `docker logs`.
- [ ] You've recorded both errors, their causes, and the fixes.

## If it doesn't work

- **`permission denied` on the Docker socket.** Log out and back in after joining the `docker` group, or use `sudo` for now.
- **The image pull fails.** Docker Hub limits anonymous pulls. Wait, or sign in with `docker login`.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
