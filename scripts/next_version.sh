#!/usr/bin/env bash
# Print the next SemVer tag from the commits merged since the last tag.
# Breaking change (feat!:) -> major, feat: -> minor, fix: -> patch, otherwise nothing.
set -euo pipefail

last_tag="$(git for-each-ref --count=1 --sort=-version:refname \
  --format='%(refname:short)' 'refs/tags/v[0-9]*')"

if [[ -n "$last_tag" ]]; then
  range="${last_tag}..HEAD"
else
  last_tag="v0.0.0"
  range="HEAD"
fi

if [[ ! "$last_tag" =~ ^v([0-9]+)\.([0-9]+)\.([0-9]+)$ ]]; then
  echo "Last tag is not a SemVer tag: $last_tag" >&2
  exit 1
fi
major="${BASH_REMATCH[1]}"
minor="${BASH_REMATCH[2]}"
patch="${BASH_REMATCH[3]}"

# One line per merge on main: the squash commit title, which is the PR title.
titles="$(git log --first-parent --format=%s "$range")"

if grep -qE '^[a-z]+(\([^)]*\))?!:' <<< "$titles"; then
  echo "v$((major + 1)).0.0"
elif grep -qE '^feat(\([^)]*\))?:' <<< "$titles"; then
  echo "v${major}.$((minor + 1)).0"
elif grep -qE '^fix(\([^)]*\))?:' <<< "$titles"; then
  echo "v${major}.${minor}.$((patch + 1))"
fi
