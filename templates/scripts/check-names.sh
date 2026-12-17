#!/usr/bin/env bash
# Fails if a banned name appears in tracked files, in commit messages, or
# in author and committer details.
#
# The list never lives in this repository. Give it one of two ways:
#   BANNED_NAMES       an extended regular expression, e.g. 'name1|name2'
#   BANNED_NAMES_FILE  path to a file outside the repository, one pattern
#                      per line; blank lines and lines starting with # are
#                      skipped
# In CI, set BANNED_NAMES as a secret.
#
# The script prints where a match is (file paths, commit hashes) and never
# the matching text, so the names do not leak into logs or transcripts.
#
# Exit codes: 0 clean, 1 a banned name was found, 2 no list is configured.
set -euo pipefail

if ! top="$(git rev-parse --show-toplevel 2>/dev/null)"; then
  echo "check-names: not inside a git repository" >&2
  exit 2
fi
cd "$top"

pattern="${BANNED_NAMES:-}"
if [ -z "$pattern" ] && [ -n "${BANNED_NAMES_FILE:-}" ]; then
  if [ ! -r "$BANNED_NAMES_FILE" ]; then
    echo "check-names: BANNED_NAMES_FILE is set but cannot be read" >&2
    exit 2
  fi
  pattern="$(grep -v -E '^[[:space:]]*(#|$)' "$BANNED_NAMES_FILE" \
    | paste -s -d '|' - || true)"
fi
if [ -z "$pattern" ]; then
  echo "check-names: no list configured; set BANNED_NAMES or" \
    "BANNED_NAMES_FILE" >&2
  exit 2
fi

status=0

# Tracked files: contents and paths.
files="$(git grep -l -I -i -E -e "$pattern" -- . 2>/dev/null || true)"
paths="$(git ls-files | grep -i -E -e "$pattern" || true)"
if [ -n "$files" ] || [ -n "$paths" ]; then
  echo "banned name in tracked files:" >&2
  if [ -n "$files" ]; then
    while IFS= read -r file; do
      if printf '%s\n' "$file" | grep -q -i -E -e "$pattern"; then
        continue
      fi
      echo "  $file" >&2
    done <<<"$files"
  fi
  if [ -n "$paths" ]; then
    count="$(printf '%s\n' "$paths" | wc -l | tr -d ' ')"
    echo "  ($count file(s) whose own path contains a banned name)" >&2
  fi
  status=1
fi

# Commit messages and author details, on every ref.
if git rev-parse --verify -q HEAD >/dev/null; then
  hits=""
  while IFS= read -r sha; do
    if git show -s --format='%an%n%ae%n%cn%n%ce%n%B' "$sha" \
      | grep -q -i -E -e "$pattern"; then
      hits="$hits $sha"
    fi
  done < <(git rev-list --all)
  if [ -n "$hits" ]; then
    echo "banned name in the message or author details of commits:" >&2
    for sha in $hits; do echo "  ${sha:0:10}" >&2; done
    status=1
  fi
fi

if [ "$status" -eq 0 ]; then
  echo "check-names: clean"
fi
exit "$status"
