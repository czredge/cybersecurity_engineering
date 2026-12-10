# Crypto worksheet: inspect a certificate, verify a file hash

## Part 1: run the lab

```bash
sudo apt install age openssl curl
./crypto-lab.sh
```

For each section, write what you saw and what it means.

| Section | What happened | What it proves | What it doesn't prove |
|---|---|---|---|
| 1. Hashing | | | |
| 2. Signatures | | | |
| 3. Encryption | | | |
| 4–5. Certificate | | | |
| 6. TLS | | | |

## Part 2: inspect a real certificate (from your own machine)

Pick a public site you use (for example your bank's or your email provider's login page).

```bash
host=example.org
openssl s_client -connect "$host:443" -servername "$host" -showcerts </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName -fingerprint -sha256
echo | openssl s_client -connect "$host:443" -servername "$host" 2>/dev/null | grep -E "^(New|Verify return)"
```

| Field | Value |
|---|---|
| Site | |
| Subject | |
| Issuer | |
| Valid from / until | |
| Names (SAN) | |
| SHA-256 fingerprint | |
| Protocol and cipher | |
| Verify return code | |
| Chain (from `-showcerts`): server → intermediate(s) → root | |

Questions:

1. Does the hostname you typed appear in the SAN list?
2. How many days until it expires? Who would notice if it lapsed?
3. If you're on a work or school network, is the issuer what you expected? (Some networks inspect TLS with their own root certificate.)

## Part 3: verify a real download

Pick a tool that publishes checksums (many GitHub releases do; Ubuntu publishes `SHA256SUMS` and `SHA256SUMS.gpg`).

```bash
sha256sum -c --ignore-missing <checksums-file>
```

| Item | Value |
|---|---|
| File | |
| Checksums file and where it came from | |
| Result | |
| Is there a signature? How did you verify it? | |
| What would an attacker need to control to fool this check? | |

## Part 4: one line each

- A hash proves … but not …
- A signature proves … but not …
- Encryption protects … but not …
- A valid certificate proves … but not …
- TLS protects … but not …
