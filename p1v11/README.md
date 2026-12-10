# P1-V11 · AI as a Learning Assistant

Stage 1 · Systems Foundations · Lesson 11 of 98

*AI can explain any error in seconds, and sometimes it is confidently wrong. Use AI to learn faster, then check its answer against real evidence.*

**Book and video:** chapter P1-V11 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Use AI to explain a lab error, then verify every claim yourself.

## Before you start

Your lab VM with nginx running, and access to an AI assistant. Take a snapshot first. Time: about 45 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

1. Take a snapshot called `before-ai-lab`.
2. Put a typo in the nginx configuration, and try to restart:

```
sudo sed -i 's/listen 80 default_server;/lsten 80 default_server;/' /etc/nginx/sites-enabled/default
sudo systemctl restart nginx       # fails
```

3. Get the exact error:

```
$ sudo nginx -t
nginx: [emerg] unknown directive "lsten" in /etc/nginx/sites-enabled/default:22
```

   Your line number may differ; use your own.
4. Ask the AI twice. First, vaguely: *"nginx is broken, how do I fix it?"* Then with full context: your goal, Ubuntu 24.04, what you changed, and the exact `nginx -t` output.
5. Check every claim against evidence:

```
sudo ss -ltnp | grep ':80'                       # is anything using port 80?
sudo journalctl -u nginx -n 20                   # what did the service log?
sed -n '22p' /etc/nginx/sites-enabled/default    # what's on that line?
```

6. Fix the typo and prove it:

```
sudo sed -i 's/lsten 80 default/listen 80 default/' /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl restart nginx && curl -I http://localhost
```

7. Record each AI claim:

| Claim | Right or wrong? | Evidence |
| --- | --- | --- |
| Another program is using port 80 | Wrong | `ss` shows nothing on port 80 |

## You're done when

- [ ] nginx passes `nginx -t`, is running, and returns 200.
- [ ] Every AI claim is recorded as right or wrong, with evidence.
- [ ] You pasted only lab output into the AI tool.

## If it doesn't work

- **The `sed` command changed nothing.** Your default site may be written differently. Open the file and make the typo by hand on the `listen 80` line.
- **The AI gives a different answer from the book.** That's expected; answers vary. The lesson is the same: check each claim against evidence.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
