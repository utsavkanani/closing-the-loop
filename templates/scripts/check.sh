#!/usr/bin/env bash
# Every offline check in one command: lint, format, types, tests, and the
# tests again in a second time zone. CI runs this same script. It needs no
# network. Replace each TODO with the project's command.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

step() { printf '\n== %s\n' "$1"; }
todos=0
todo() { printf '   TODO: %s\n' "$1"; todos=$((todos + 1)); }

step "lint"
todo "run the linter, for example: <linter> ."

step "format"
todo "check formatting without rewriting, for example: <formatter> --check ."

step "types"
todo "run the type checker in strict mode"

step "tests"
todo "run the test suite"

# Tests run a second time in a time zone far from UTC, to catch code that
# reads the local clock or converts times by accident.
step "tests in another time zone"
export TZ="Pacific/Chatham"
todo "run the test suite again"
unset TZ

# A check that checked nothing must not look like a check that passed.
if [ "$todos" -gt 0 ]; then
  printf '\n%d step(s) still TODO; nothing was checked there.\n' "$todos" >&2
  exit 1
fi
printf '\nAll checks passed.\n'
