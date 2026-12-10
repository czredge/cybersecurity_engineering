#!/usr/bin/env bash
# setup.sh (LAB ONLY): build the protected store from scratch. Generates a lab CA, certificates, passwords and API keys;
# none of them are in the kit. Needs PostgreSQL 16, openssl, python3 + psycopg. Run as root in a disposable VM/container.
set -eu; L=$(cd "$(dirname "$0")" && pwd); cd $L; BIN=/usr/lib/postgresql/16/bin
mkdir -p tls pg out; chown postgres pg
# 1. lab CA + certificates. Python 3.13 verifies strictly: the CA needs key usage, leaves need AKI + serverAuth (run 1 failed without).
cd tls
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=ExampleVet Lab CA (LAB ONLY)" -keyout ca.key -out ca.crt \
  -addext "basicConstraints=critical,CA:TRUE,pathlen:0" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
printf "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1\nauthorityKeyIdentifier=keyid\n" > leaf.ext
for n in server api; do openssl req -newkey rsa:2048 -nodes -subj "/CN=127.0.0.1" -keyout $n.key -out $n.csr 2>/dev/null
  openssl x509 -req -in $n.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -extfile leaf.ext -out $n.crt 2>/dev/null; done
chown postgres server.key server.crt; chmod 600 server.key *.key; openssl verify -x509_strict -CAfile ca.crt server.crt api.crt; cd ..
# 2. cluster: SCRAM, TLS required, connections logged
python3 -c "import secrets;print('LabOnly-'+secrets.token_hex(8))" > pg/.adminpw; chown postgres pg/.adminpw; chmod 600 pg/.adminpw
runuser -u postgres -- $BIN/initdb -D $L/pg/data -U postgres -E UTF8 --locale=C.UTF-8 --auth=scram-sha-256 --pwfile=$L/pg/.adminpw >/dev/null
cat >> pg/data/postgresql.conf <<C
port = 5546
listen_addresses = '127.0.0.1'
unix_socket_directories = '/tmp'
ssl = on
ssl_cert_file = '$L/tls/server.crt'
ssl_key_file = '$L/tls/server.key'
ssl_min_protocol_version = 'TLSv1.2'
password_encryption = 'scram-sha-256'
log_connections = on
log_disconnections = on
log_line_prefix = '%m [%p] user=%u db=%d client=%h '
C
printf "local     all postgres              scram-sha-256\nhostssl   all all   127.0.0.1/32    scram-sha-256\nhostnossl all all   0.0.0.0/0       reject\n" > pg/data/pg_hba.conf
runuser -u postgres -- $BIN/pg_ctl -D $L/pg/data -l $L/pg/server.log start >/dev/null; sleep 2
# 3. roles, policies, grants (passwords generated here, passed as psql variables, kept in pg/.creds)
python3 -c "import secrets,json;json.dump({r:'LabOnly-'+secrets.token_hex(10) for r in ['ingest_north','analyst_north','analyst_south','manager_north','api_gateway','auditor']},open('pg/.creds','w'))"; chmod 600 pg/.creds
export PGPASSWORD=$(cat pg/.adminpw); C="host=127.0.0.1 port=5546 user=postgres sslmode=verify-full sslrootcert=tls/ca.crt"
psql "$C" -q -v ON_ERROR_STOP=1 $(python3 -c "import json;print(' '.join(f'-v pw_{k}={v}' for k,v in json.load(open('pg/.creds')).items()))") -f setup.sql
psql "$C" -q -v ON_ERROR_STOP=1 -f fix-view.sql
echo "next: load events (README), create API keys (make_keys.py), start api.py, run test_access.py"
