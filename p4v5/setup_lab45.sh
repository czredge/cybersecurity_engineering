#!/usr/bin/env bash
# setup_lab45.sh: LAB ONLY (disposable VM, root). Creates ExampleVet's file share with fictional data and
# deliberately loose permissions: every staff member can read and write everything.
set -euo pipefail
S=/srv/examplevet/lab45/share
rm -rf /srv/examplevet/lab45; mkdir -p $S/{records,treatment,invoices,marketing,exports}
for g in staff clinical frontdesk finance; do getent group $g >/dev/null || groupadd $g; done
for u in alice bob carol; do id $u >/dev/null 2>&1 || useradd -m -s /bin/bash $u; usermod -aG staff $u; done
usermod -aG clinical alice; usermod -aG frontdesk bob; usermod -aG finance carol
first=(Sam Alex Jo Riley Casey Morgan Taylor Jordan); last=(Rivera Chen Patel Kim Okafor Novak Silva Haddad)
for i in $(seq -w 1 40); do f=${first[$((10#$i % 8))]}; l=${last[$((10#$i * 3 % 8))]}
  printf 'client C20%s\nname: %s %s\nphone: 555-01%s\nemail: %s.%s@example.com\npet: dog (fictional)\n' "$i" "$f" "$l" "$i" "${f,,}" "${l,,}" > "$S/records/C20$i.txt"; done
for i in $(seq -w 1 20); do printf 'client C20%s\nnote: vaccination given, dose 1 ml (fictional)\nvet: lab\n' "$i" > "$S/treatment/T20$i.txt"; done
for i in $(seq -w 1 15); do printf 'invoice INV-26%s\namount: %s.00 USD (fictional)\n' "$i" "$((RANDOM % 300 + 40))" > "$S/invoices/INV-26$i.txt"; done
for n in spring-checkup open-day dental-month; do printf 'ExampleVet %s flyer (public)\n' "$n" > $S/marketing/$n.txt; done
{ echo "name,phone,email"; for i in 01 02 03 04 05; do echo "client C20$i,555-01$i,client$i@example.com"; done; } > $S/marketing/mailing-list.csv
for m in 2026-08 2026-09 2026-10 2026-11; do { echo "client,phone,balance"; for i in 01 02 03; do echo "C20$i,555-01$i,$((RANDOM % 500))"; done; } > $S/exports/balances-$m.csv; done
touch -d '2026-08-31' $S/exports/balances-2026-08.csv; touch -d '2026-09-30' $S/exports/balances-2026-09.csv
touch -d '2026-10-30' $S/exports/balances-2026-10.csv
chgrp -R staff $S; chmod -R 2777 $S; find $S -type f -exec chmod 666 {} +
echo "share ready: $(find $S -type f | wc -l) files in $S (loose permissions)"
