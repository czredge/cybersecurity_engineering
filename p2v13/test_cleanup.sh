#!/usr/bin/env bash
# test_cleanup.sh: twelve checks for a log-cleanup script, in a throwaway folder.
#
# Usage: bash test_cleanup.sh ./cleanup_logs.sh
#        bash test_cleanup.sh ./cleanup_draft.sh
#
# Every check builds a fresh `mktemp -d` fixture, and runs the script under test
# with a folder inside the fixture as its working directory, so even a badly
# written script can only touch the fixture. Exit code: the number of failed checks.
# shellcheck disable=SC2329  # helpers are called through check()
set -uo pipefail

[ $# -eq 1 ] || { echo "usage: bash $0 ./script.sh" >&2; exit 2; }
script=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
[ -f "$script" ] || { echo "not found: $1" >&2; exit 2; }

fails=0
n=0
check() {  # check "description" CONDITION...
  local desc=$1; shift
  n=$((n + 1))
  if "$@"; then printf 'PASS  %2d  %s\n' "$n" "$desc"; else printf 'FAIL  %2d  %s\n' "$n" "$desc"; fails=$((fails + 1)); fi
}
exists() { [ -e "$1" ]; }
gone() { [ ! -e "$1" ]; }

fixture() {
  # $d/app/logs: logs of different ages, an odd name, and a non-log
  # $d/notes:    an old .log outside the target folder (must never be touched)
  # $d/home:     a home folder with its own kev.log, where cron would start
  d=$(mktemp -d)
  mkdir -p "$d/app/logs" "$d/notes" "$d/home"
  touch -d '10 days ago' "$d/app/logs/old.log" "$d/app/logs/old copy.log" "$d/app/logs/keep.txt" "$d/notes/notes.log"
  touch -d '7 days ago 12 hours ago' "$d/app/logs/week-and-a-half-day.log"
  touch -d '1 day ago' "$d/app/logs/new.log"
  touch "$d/home/kev.log"
}
run_in() {  # run_in FOLDER ARGS... : run the script from FOLDER, save output and exit code
  local where=$1; shift
  (cd "$where" && bash "$script" "$@") >"$d/out" 2>&1
  rc=$?
}
run() { run_in "$d" "$@"; }                 # from the fixture's top folder
kept_recent() { [ -e "$d/$L/new.log" ] && [ -e "$d/$L/keep.txt" ]; }
kept_outside() { [ -e "$d/notes/notes.log" ] && [ -e "$d/home/kev.log" ]; }
ok_and_gone() { [ "$rc" -eq 0 ] && [ ! -e "$1" ]; }
L=app/logs

fixture; run
check "no argument: exits non-zero" [ "$rc" -ne 0 ]
check "no argument: deletes nothing" exists "$d/notes/notes.log"
rm -rf "$d"

fixture; run "$d/does-not-exist"
check "missing directory: exits non-zero" [ "$rc" -ne 0 ]
rm -rf "$d"

fixture; run "$d/$L" 7
check "default is a dry run: nothing deleted" exists "$d/$L/old.log"
check "dry run lists the old log" grep -q 'old.log' "$d/out"
rm -rf "$d"

fixture; run "$d/$L" 7 --delete
check "--delete: removes an old .log" gone "$d/$L/old.log"
check "--delete: handles a name with a space" gone "$d/$L/old copy.log"
check "--delete: 7 days means 7 days (a 7.5-day-old log goes)" gone "$d/$L/week-and-a-half-day.log"
check "--delete: keeps recent logs and non-logs" kept_recent
check "--delete: never touches files outside DIR" kept_outside
rm -rf "$d"

fixture; run_in "$d/home" "$d/$L" --delete
check "run from a folder holding kev.log: still finds the old logs" gone "$d/$L/old.log"
rm -rf "$d"

fixture; run "$d/$L" 08 --delete
check "DAYS written as 08 works (no octal error)" ok_and_gone "$d/$L/old.log"
rm -rf "$d"

echo "$((n - fails)) of $n checks passed"
exit "$fails"
