#!/usr/bin/env bash
# fix-pagers.sh: second pass. Allowed commands must not open a pager running as root.
set -euo pipefail
write_rule() {   # file, rule
  printf '%s\n' "$2" > "$1.new"
  visudo -cf "$1.new"
  install -m 440 "$1.new" "$1"
  rm "$1.new"
}
write_rule /etc/sudoers.d/10-contractor 'extit ALL=(root) /usr/bin/systemctl restart labapp, /usr/bin/systemctl --no-pager status labapp, /usr/bin/journalctl --no-pager -u labapp'
write_rule /etc/sudoers.d/20-manager 'alice ALL=(root) /usr/bin/systemctl restart labapp, /usr/bin/journalctl --no-pager -u labapp'
