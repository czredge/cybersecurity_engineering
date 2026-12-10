# P4-V7 worksheet — Secure a container deployment (LAB ONLY)

Everything here is fictional (ExampleVet, booking-mini, the keys). Run it on a lab VM you can throw away: the before-container is **deliberately** given root on its host.

## 0. Lab setup (what the video used)

Tested with Docker 29.9, distribution registry 3.0, cosign 2.4.1, gitleaks 8.21.2, pip-audit 2.10.1, actionlint 1.7.12.

1. **Base image.** If you can reach Docker Hub, you can use `ubuntu:24.04` plus `apt-get install python3 python3-pip`. The video's lab couldn't reach any registry, so the base was built from Ubuntu packages:

   ```bash
   sudo debootstrap --variant=minbase --components=main,universe \
        --include=python3,python3-pip,ca-certificates noble rootfs http://archive.ubuntu.com/ubuntu
   # add noble-updates and noble-security to rootfs/etc/apt/sources.list, then:
   sudo tar -C rootfs -c . | docker import - lab/ubuntu-python:24.04-unpatched
   ```

   That image has only the release pocket, so it has pending security updates (55 when the video was made). That's the point: it plays the stale `:latest`.

2. **Local registry** on loopback, using `registry.yml` (change `rootdirectory`):

   ```bash
   registry serve registry.yml &
   docker tag lab/ubuntu-python:24.04-unpatched 127.0.0.1:5000/lab/ubuntu-python:latest
   docker push 127.0.0.1:5000/lab/ubuntu-python:latest
   docker build --network host -t 127.0.0.1:5000/lab/ubuntu-python:24.04 base/
   docker push 127.0.0.1:5000/lab/ubuntu-python:24.04      # note the digest it prints
   ```

3. **Signing key** (lab only; the pipeline signs keylessly instead):

   ```bash
   COSIGN_PASSWORD=lab-only cosign generate-key-pair      # cosign.key stays out of the repo
   ```

4. **Wheels.** In `booking/`: `pip download -d wheels -r requirements.txt`. If your versions differ from `requirements.lock`, regenerate it (`name==version --hash=sha256:...` per wheel) — that's the file you'd review in a pull request.

5. **Secrets for the before-demo.** `cp booking/secrets.env.example booking/secrets.env` and fill in made-up values. It's in `.gitignore`. Watch what happens to it anyway.

## 1. As built

```bash
cd booking && cp ../Dockerfile.before Dockerfile.before
docker build -f Dockerfile.before -t 127.0.0.1:5000/examplevet/booking:before .
docker run -d --name booking-before --privileged -v /var/run/docker.sock:/var/run/docker.sock \
       -p 5002:5002 --env-file secrets.env 127.0.0.1:5000/examplevet/booking:before
../check_container.sh 127.0.0.1:5000/examplevet/booking:before booking-before | tee ../check-before.txt
```

Compare with `outputs/check-before.txt`. For each FAIL, write one line: *what could someone do with this?*

## 2. The socket

```bash
docker cp ../sock_demo.py booking-before:/app/ && docker exec booking-before python3 /app/sock_demo.py
```

Explain the result in two sentences. Which ATT&CK techniques? (T1552.007, T1611.) Then **remove `booking-before`**.

## 3. Harden

Write your own `Dockerfile`, `.dockerignore` and run options (compare with the reference `Dockerfile`, `booking/.dockerignore` and `deploy.sh` only after trying). Create the secrets file outside the image:

```bash
sudo install -d /etc/booking-mini
sudo install -o 10001 -g root -m 400 /dev/stdin /etc/booking-mini/container.env <<EOF
BOOKING_SECRET_KEY=$(openssl rand -hex 32)
BOOKING_DATABASE_URL=postgresql://booking:$(openssl rand -hex 12)@db.example/booking
BOOKING_PAYMENT_API_KEY=pay_lab_$(openssl rand -hex 12)
EOF
```

Build, push, note the digest, deploy, and run the checker until all 12 pass. Record every run, including failed ones. If a check is wrong (the video's R6 was), fix the check and say so.

## 4. Provenance

```bash
COSIGN_PASSWORD=lab-only cosign sign -y --key cosign.key --tlog-upload=false --allow-insecure-registry IMAGE@DIGEST
./deploy.sh IMAGE@DIGEST
```

Then add one unreviewed `RUN` line, rebuild, push to the **same tag**, and try `./deploy.sh` with the tag and with the new digest. Both must be refused, and the running container must not change.

## 5. The pipeline

Read `ci/.github/workflows/image.yml` (not run in the video: no GitHub runner). Answer:

| Question | Your answer |
|---|---|
| Which events can push an image? | |
| Which job can sign, and with what identity? | |
| What can a pull-request build do with `packages: write`? | |
| Which steps fail the build before anything is pushed? | |
| Who can deploy to the server, and what stops a person pushing directly to the registry? | |

## 6. What remains

List at least three remaining risks with the monitoring each one needs (shared kernel, the app's own bugs, mounted secrets readable by the app, a compromised pipeline).

## Clean-up

`docker rm -f booking booking-before`, stop the registry, and delete `cosign.key` when you're done.
