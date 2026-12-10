# P3-V5 · Cryptography and Trust

Stage 3 · Security Foundations · Lesson 36 of 98

*Certificates and hashes are how computers decide what to trust. Inspect a real certificate and verify a file hash yourself.*

**Book and video:** chapter P3-V5 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Inspect a real certificate and verify a real file hash, and say what each check proves.

## Before you start

Your lab VM, with `age` installed (`sudo apt install age`). Time: about 60 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `crypto-lab.sh`
- `_checksums.txt`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Repeat every demo from the video in a throwaway folder: `bash crypto-lab.sh`.
2. Inspect a real certificate from a public site:

```
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
```

   Record the subject, issuer, validity dates, names, and the chain.
3. Download a real release that publishes checksums, then verify it:

```
sha256sum -c --ignore-missing <project>_checksums.txt     # expect: OK
```

   If the project publishes a signature (GPG, Sigstore, or minisign), verify that too.
4. For each check, write one line: what it proves, and what it doesn't.

## You're done when

- [ ] You've recorded a certificate's subject, issuer, dates, names, and chain.
- [ ] A real download verifies `OK`.
- [ ] Each check has a line on what it proves and what it doesn't.

## If it doesn't work

- **`crypto-lab.sh` fails at the encryption step.** Install `age`: `sudo apt install age`.
- **No signature is published.** Note it: a checksum from the same page only protects against corruption, not a compromised release page.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
