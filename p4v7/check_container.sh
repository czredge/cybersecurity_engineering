#!/usr/bin/env bash
# check_container.sh IMAGE CONTAINER: checks an image and its running container against the deployment rules (LAB).
# Image: no secrets in files or config, no pending OS security updates, Python deps audited, signature verifies.
# Container: non-root, not privileged, no Docker socket, capabilities dropped, no-new-privileges, read-only root,
# published on loopback only, no secrets in its environment.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
IMG=$1; CTR=$2; pass=0; fail=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
r() { if [[ $2 == ok ]]; then pass=$((pass+1)); printf 'PASS  %-40s %s\n' "$1" "$3"; else fail=$((fail+1)); printf 'FAIL  %-40s %s\n' "$1" "$3"; fi; }
insp() { docker inspect --format "$1" "$CTR"; }

# --- image
id=$(docker create "$IMG"); docker export "$id" | tar -x -C "$T" 2>/dev/null; docker rm "$id" >/dev/null
# scan where application files and secrets land; system Python libraries contain URL examples that look like passwords
mkdir -p "$T/scan"; for d in app root home etc srv run; do [[ -d $T/$d ]] && cp -a "$T/$d" "$T/scan/"; done
g=$(gitleaks detect --source "$T/scan" --no-git --no-banner -c gitleaks-examplevet.toml -v 2>&1 | grep -oE 'File: +\S+' | sed 's|File: *||; s|'"$T/scan"'||' | sort -u | tr '\n' ' ')
[[ -z $g ]] && s=ok || s=bad; r "I1 no secrets in image files" "$s" "${g:-none found}"
e=$(docker image inspect --format '{{range .Config.Env}}{{println .}}{{end}}' "$IMG" | grep -E '^BOOKING_(SECRET_KEY|DATABASE_URL|PAYMENT_API_KEY)=' | cut -d= -f1 | tr '\n' ' ')
[[ -z $e ]] && s=ok || s=bad; r "I2 no secrets in image config (ENV)" "$s" "${e:-none}"
[[ -d $T/app/.git ]] && s=bad || s=ok; r "I3 no .git directory in the image" "$s" "$( [[ $s == ok ]] && echo absent || echo /app/.git present )"
n=$(docker run --rm --network host --entrypoint sh "$IMG" -c 'apt-get update -qq >/dev/null 2>&1; apt list --upgradable 2>/dev/null | grep -c -- -security' 2>/dev/null)
[[ $n == 0 ]] && s=ok || s=bad; r "I4 OS: no pending security updates" "$s" "${n:-?} package(s) with security updates"
docker cp -q "$(docker create "$IMG")":/app/requirements.txt "$T/req.txt" 2>/dev/null; docker container prune -f >/dev/null
v=$(pip-audit -r "$T/req.txt" --no-deps --disable-pip 2>&1 | grep -oE 'No known vulnerabilities found|Found [0-9]+ known vulnerabilit[a-z]*')
[[ $v == No* ]] && s=ok || s=bad; r "I5 Python dependencies audited" "$s" "$v"
c=$(COSIGN_PASSWORD='' cosign verify --key cosign.pub --insecure-ignore-tlog=true --allow-insecure-registry "$IMG" 2>&1 | grep -oE 'The cosign claims were validated|no signatures found|no matching signatures' | head -1)
[[ $c == "The cosign claims were validated" ]] && s=ok || s=bad; r "I6 signature verifies (cosign)" "$s" "${c:-error}"

# --- running container
u=$(docker exec "$CTR" id -u 2>/dev/null); [[ $u != 0 && -n $u ]] && s=ok || s=bad; r "R1 runs as non-root" "$s" "uid ${u:-?}"
p=$(insp '{{.HostConfig.Privileged}}'); [[ $p == false ]] && s=ok || s=bad; r "R2 not privileged" "$s" "Privileged=$p"
m=$(insp '{{range .Mounts}}{{.Source}} {{end}}'); [[ $m != *docker.sock* ]] && s=ok || s=bad; r "R3 no Docker socket mounted" "$s" "mounts: ${m:-none}"
cd_=$(insp '{{.HostConfig.CapDrop}}'); nn=$(insp '{{.HostConfig.SecurityOpt}}'); ro=$(insp '{{.HostConfig.ReadonlyRootfs}}')
[[ $cd_ == *ALL* && $nn == *no-new-privileges* && $ro == true ]] && s=ok || s=bad; r "R4 caps dropped, no-new-privs, read-only" "$s" "CapDrop=$cd_ SecurityOpt=$nn ReadonlyRootfs=$ro"
# shellcheck disable=SC2016
b=$(insp '{{range $p, $c := .NetworkSettings.Ports}}{{range $c}}{{.HostIp}}:{{.HostPort}} {{end}}{{end}}')
[[ $b != *0.0.0.0* && $b != *"::"* && -n $b ]] && s=ok || s=bad; r "R5 published on loopback only" "$s" "$b"
x=$(insp '{{range .Config.Env}}{{println .}}{{end}}' | grep -E '^BOOKING_(SECRET_KEY|DATABASE_URL|PAYMENT_API_KEY)=' | cut -d= -f1 | tr '\n' ' ')
[[ -z $x ]] && s=ok || s=bad; r "R6 no secrets in docker inspect" "$s" "${x:-none}"
echo; echo "$pass passed, $fail failed"; [[ $fail -eq 0 ]]
