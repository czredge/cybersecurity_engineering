#!/usr/bin/env bash
# cleanup_logs.sh: list, or delete, .log files older than N days in one folder tree.
# The reviewed version of the AI's draft (cleanup_draft.sh), for P2-V13.
#
# Usage: cleanup_logs.sh DIR [DAYS] [--delete]   (--delete can go anywhere)
#   Without --delete it's a dry run: it lists what it would delete, and changes nothing.
#   DAYS defaults to 7, and is exact: 7 days is 10080 minutes (find -mmin), so a
#   file 7.5 days old is included. (find -mtime +7 would skip it.)
#
# Exit codes: 0 success, 1 find or rm reported an error, 2 bad usage.
set -euo pipefail

usage() { echo "usage: $(basename "$0") DIR [DAYS] [--delete]" >&2; exit 2; }

delete=0
args=()
for a in "$@"; do
  case "$a" in
    --delete) delete=1 ;;
    -*) echo "error: unknown option: $a" >&2; usage ;;
    *) args+=("$a") ;;
  esac
done
set -- "${args[@]+"${args[@]}"}"
[ $# -ge 1 ] && [ $# -le 2 ] || usage

dir=$1
days=${2:-7}
[[ "$days" =~ ^[0-9]+$ ]] || { echo "error: DAYS must be a whole number: $days" >&2; exit 2; }
minutes=$(( 10#$days * 1440 ))   # 10# reads "08" as eight, not as a bad octal number
[ -d "$dir" ] || { echo "error: not a directory: $dir" >&2; exit 2; }
[ "$(cd "$dir" && pwd -P)" != "/" ] || { echo "error: refusing to run on /" >&2; exit 2; }

count=0
status=0
while IFS= read -r -d '' f; do
  if [ "$delete" -eq 1 ]; then
    if rm -- "$f"; then echo "deleted $f"; count=$((count + 1)); else status=1; fi
  else
    echo "would delete $f"
    count=$((count + 1))
  fi
done < <(find "$dir" -type f -name '*.log' -mmin +"$minutes" -print0)

# find's own errors (such as an unreadable folder) must reach the exit code too.
if ! find "$dir" -name '*.log' -mmin +"$minutes" >/dev/null 2>&1; then status=1; fi

if [ "$delete" -eq 1 ]; then
  echo "deleted $count file(s)"
else
  echo "dry run: $count file(s) would be deleted; add --delete to delete them"
fi
exit "$status"
