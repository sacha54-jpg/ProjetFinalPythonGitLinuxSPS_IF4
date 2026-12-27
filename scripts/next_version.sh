#!/usr/bin/env bash
# Compute the next SemVer version from the commits merged since the last tag.
# In GitHub Actions, the result is written to $GITHUB_OUTPUT as next=<version>.

# Highest version tag, or v0.0.0 when there is none yet.
last_tag() {
  local tag
  tag="$(git for-each-ref --count=1 --sort=-version:refname \
    --format='%(refname:short)' 'refs/tags/v[0-9]*')"
  echo "${tag:-v0.0.0}"
}

# Commit messages (title and body) of main since a given tag.
commits_since() {
  if [[ "$1" == "v0.0.0" ]]; then
    git log --first-parent --format='%s%n%b'
  else
    git log --first-parent --format='%s%n%b' "$1..HEAD"
  fi
}

# Read commit messages on stdin and print major, minor, patch or none.
bump_type() {
  local messages
  messages="$(cat)"
  if grep -qE '^[a-z]+(\([^)]*\))?!:|^BREAKING CHANGE:' <<< "$messages"; then
    echo major
  elif grep -qE '^feat(\([^)]*\))?:' <<< "$messages"; then
    echo minor
  elif grep -qE '^fix(\([^)]*\))?:' <<< "$messages"; then
    echo patch
  else
    echo none
  fi
}

# next_version v1.4.2 minor -> v1.5.0
next_version() {
  local major minor patch
  IFS=. read -r major minor patch <<< "${1#v}"
  case "$2" in
    major) echo "v$((major + 1)).0.0" ;;
    minor) echo "v${major}.$((minor + 1)).0" ;;
    patch) echo "v${major}.${minor}.$((patch + 1))" ;;
  esac
}

main() {
  local last bump next
  last="$(last_tag)"
  bump="$(commits_since "$last" | bump_type)"

  if [[ "$bump" == "none" ]]; then
    echo "No feat or fix since $last: no release."
    return 0
  fi

  next="$(next_version "$last" "$bump")"
  echo "$last -> $next ($bump)"
  if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    echo "next=$next" >> "$GITHUB_OUTPUT"
  fi
}

# Run main only when the script is executed, not when it is sourced to test its functions.
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  set -euo pipefail
  main "$@"
fi
