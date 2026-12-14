#!/usr/bin/env bash
# Checks the Google Play release notes that pull requests add under play-notes/unreleased/, archives
# them per version on release, and assembles them into the files Gradle Play Publisher reads. See
# CONTRIBUTING.md.
set -euo pipefail
# ${#var} counts bytes in the C locale, which would count each umlaut twice.
export LC_ALL=C.UTF-8

locales=(de-DE en-US)
fragment_limit=150
notes_limit=500
notes_dir=app/src/main/play/release-notes
archive_dir=play-notes
unreleased_dir=$archive_dir/unreleased

fail() {
  echo "::error::$*" >&2
  exit 1
}

# check DIR...: each fragment holds exactly one line per locale and nothing else.
check() {
  local dir file locale text
  for dir in "$@"; do
    for file in "$dir"/*; do
      case "${file##*/}" in
        de-DE.txt | en-US.txt) ;;
        *) fail "$file is neither de-DE.txt nor en-US.txt." ;;
      esac
    done
    for locale in "${locales[@]}"; do
      file="$dir/$locale.txt"
      [ -f "$file" ] || fail "$dir lacks $locale.txt."
      text=$(<"$file")
      [ -n "$text" ] || fail "$file is empty."
      [[ $text != *$'\n'* ]] || fail "$file holds more than one line."
      [ "${#text}" -le "$fragment_limit" ] || fail "$file holds ${#text} characters, more than $fragment_limit."
    done
  done
}

# pr: checks the fragments a pull request touches, and requires one for releasing changes.
# Reads BASE, HEAD, TITLE, AUTHOR, and SKIP from the environment.
pr() {
  local list touched=() added
  # Process substitution would swallow a failing git diff, so the list goes through a variable.
  list=$(git diff --diff-filter=d --name-only "$BASE...$HEAD" -- "$unreleased_dir/" | sed 's|/[^/]*$||' | sort -u)
  [ -z "$list" ] || mapfile -t touched <<<"$list"
  [ "${#touched[@]}" -eq 0 ] || check "${touched[@]}"
  if [[ $TITLE =~ ^(feat|fix|perf)(\(.*\))?!?: ]] && [ "$SKIP" != true ] && [ "$AUTHOR" != 'renovate[bot]' ]; then
    added=$(git diff --no-renames --diff-filter=A --name-only "$BASE...$HEAD" -- "$unreleased_dir/")
    [ -n "$added" ] || fail "This pull request triggers a release, so it needs Google Play release notes in $unreleased_dir/<slug>/de-DE.txt and en-US.txt, or the no-play-notes label if users notice nothing. See CONTRIBUTING.md."
  fi
}

# archive VERSION: merges the fragments under unreleased/ into VERSION/, one bullet per fragment in
# the order they were added, and deletes them. A prerelease leaves them to the next release.
archive() {
  local list dirs=() dir locale
  [[ $1 != *-* ]] || return 0
  [ ! -e "$archive_dir/$1" ] || fail "$archive_dir/$1 exists already."
  # Without --no-renames, a fragment moved within a pull request would show as renamed, not added.
  list=$(git log --reverse --no-renames --diff-filter=A --name-only --format= -- "$unreleased_dir/" |
    sed 's|/[^/]*$||' | awk '!seen[$0]++' | while read -r dir; do
      # A fragment deleted again describes nothing.
      if [ -d "$dir" ]; then echo "$dir"; fi
    done)
  [ -n "$list" ] || return 0
  mapfile -t dirs <<<"$list"
  check "${dirs[@]}"
  mkdir "$archive_dir/$1"
  for locale in "${locales[@]}"; do
    for dir in "${dirs[@]}"; do printf '• %s\n' "$(<"$dir/$locale.txt")"; done >"$archive_dir/$1/$locale.txt"
  done
  rm -r "${dirs[@]}"
  # Fails when fragments that were never committed remain, which keeps them.
  rmdir "$unreleased_dir" 2>/dev/null || true
}

# newer A B: succeeds when version A comes after version B.
newer() {
  [ "$1" != "$2" ] && [ "$(printf '%s\n' "$1" "$2" | sort -V | tail -n1)" = "$1" ]
}

# versions FROM TO: prints the archived versions after FROM up to TO, oldest first.
versions() {
  local dir version
  for dir in "$archive_dir"/*/; do
    version=${dir%/}
    version=${version##*/}
    if [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] && newer "$version" "$1" && ! newer "$version" "$2"; then
      echo "$version"
    fi
  done | sort -V
}

# write FROM TO: writes the release notes for every locale from the versions archived after FROM up
# to TO, unless RELEASE_NOTES_DE or RELEASE_NOTES_EN replaces them. Writes nothing when there are none.
write() {
  local list versions=() version locale notes written=0
  list=$(versions "$1" "$2")
  [ -z "$list" ] || mapfile -t versions <<<"$list"
  for locale in "${locales[@]}"; do
    case "$locale" in
      de-DE) notes=${RELEASE_NOTES_DE:-} ;;
      en-US) notes=${RELEASE_NOTES_EN:-} ;;
    esac
    if [ -z "$notes" ] && [ "${#versions[@]}" -gt 0 ]; then
      notes=$(for version in "${versions[@]}"; do cat "$archive_dir/$version/$locale.txt"; done)
    fi
    [ -n "$notes" ] || continue
    [ "${#notes}" -le "$notes_limit" ] || fail "The $locale release notes hold ${#notes} characters, more than $notes_limit. Pass shorter ones to the Promote workflow."
    mkdir -p "$notes_dir/$locale"
    printf '%s' "$notes" >"$notes_dir/$locale/default.txt"
    written=$((written + 1))
  done
  [ "$written" -eq 0 ] || [ "$written" -eq "${#locales[@]}" ] || fail "Release notes exist for some locales only. Pass both to the Promote workflow."
}

# version TRACK: prints the version of the live release on a Google Play track.
# Reads ACCESS_TOKEN and PACKAGE_NAME from the environment.
version() {
  local api="https://androidpublisher.googleapis.com/androidpublisher/v3/applications/$PACKAGE_NAME/edits"
  local auth=(-H "Authorization: Bearer $ACCESS_TOKEN")
  local edit name version
  edit=$(curl -fsS -X POST "${auth[@]}" "$api" | jq -r .id)
  name=$(curl -fsS "${auth[@]}" "$api/$edit/tracks/$1" |
    jq -r '.releases // [] | (map(select(.status == "inProgress")) + map(select(.status == "completed")))[0].name // empty')
  curl -fsS -X DELETE "${auth[@]}" "$api/$edit" >/dev/null || true
  # Google Play names a release after its versionName unless told otherwise, sometimes with the versionCode in front.
  version=$(grep -oE '[0-9]+\.[0-9]+\.[0-9]+' <<<"$name" | tail -n1 || true)
  [ -n "$version" ] || fail "The live release on Google Play's $1 track has no version in its name '$name'."
  echo "$version"
}

case "${1:-}" in
  archive | check | pr | version | versions | write)
    command=$1
    shift
    "$command" "$@"
    ;;
  *) fail "Usage: $0 archive VERSION | check DIR... | pr | version TRACK | versions FROM TO | write FROM TO" ;;
esac
