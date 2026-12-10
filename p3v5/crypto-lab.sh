#!/usr/bin/env bash
# crypto-lab.sh: hashing, signatures, encryption, certificates and TLS, in a throwaway folder.
# Lab only. Needs: openssl, age (sudo apt install age), curl. Fictional data.
set -uo pipefail
work=$(mktemp -d); trap 'kill "${srv:-0}" 2>/dev/null; rm -rf "$work"' EXIT
cd "$work" || exit 1
step() { printf '\n== %s\n' "$*"; }

printf '{"consultation": 55.00, "vaccination": 38.00}\n' > prices.json
printf 'client_id,name,phone\nC1001,Alex Rivera,555-0142\n' > clients.csv

step "1. Hashing: one character changes everything"
printf 'consultation 55.00\n' | sha256sum
printf 'consultation 55.01\n' | sha256sum

step "2. Signatures: a recomputed hash passes, a signature doesn't"
openssl genpkey -algorithm ed25519 -out sign.key 2>/dev/null
openssl pkey -in sign.key -pubout -out sign.pub
openssl pkeyutl -sign -inkey sign.key -rawin -in prices.json -out prices.json.sig
sed -i 's/55.00/5.50/' prices.json
sha256sum prices.json > prices.sha256 && sha256sum -c prices.sha256
openssl pkeyutl -verify -pubin -inkey sign.pub -rawin -in prices.json -sigfile prices.json.sig

step "3. Encryption (age): right key, wrong key, one changed byte"
age-keygen -o backup.key 2>/dev/null; age-keygen -o other.key 2>/dev/null
age -r "$(grep -o 'age1[0-9a-z]*' backup.key)" -o clients.csv.age clients.csv
age -d -i backup.key clients.csv.age | head -2
age -d -i other.key clients.csv.age
cp clients.csv.age bad.age; printf '\x00' | dd of=bad.age bs=1 seek=200 conv=notrunc 2>/dev/null
age -d -i backup.key bad.age

step "4. A tiny PKI: lab root CA signs a server certificate"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout root.key -out root.crt -days 3650 \
  -subj "/O=ExampleVet Lab/CN=ExampleVet Lab Root CA" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout booking.key -out booking.csr -subj "/O=ExampleVet Lab/CN=booking.examplevet.test" 2>/dev/null
printf 'subjectAltName=DNS:booking.examplevet.test\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n' > ext.cnf
openssl x509 -req -in booking.csr -CA root.crt -CAkey root.key -CAcreateserial -out booking.crt -days 90 -extfile ext.cnf 2>/dev/null
openssl x509 -in booking.crt -noout -subject -issuer -dates -ext subjectAltName -fingerprint -sha256

step "5. Verifying the certificate"
openssl verify -CAfile root.crt booking.crt
openssl verify -CAfile root.crt -attime "$(date -d '+120 days' +%s)" booking.crt
openssl verify booking.crt

step "6. TLS"
openssl s_server -accept 127.0.0.1:8443 -cert booking.crt -key booking.key -www -quiet >/dev/null 2>&1 & srv=$!
sleep 1
echo | openssl s_client -connect 127.0.0.1:8443 -servername booking.examplevet.test -CAfile root.crt \
  -verify_hostname booking.examplevet.test 2>/dev/null | grep -E "^(New|Verify return)"
echo | openssl s_client -connect 127.0.0.1:8443 -CAfile root.crt -verify_hostname vetbooking-login.example 2>/dev/null | grep "Verify return"
curl --noproxy '*' -sS --resolve booking.examplevet.test:8443:127.0.0.1 -o /dev/null https://booking.examplevet.test:8443/ 2>&1 | head -1
curl --noproxy '*' -sS --cacert root.crt --resolve booking.examplevet.test:8443:127.0.0.1 -o /dev/null -w "HTTP %{http_code}\n" https://booking.examplevet.test:8443/
