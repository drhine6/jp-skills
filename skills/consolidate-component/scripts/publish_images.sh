#!/usr/bin/env bash
# usage: publish_images.sh <branch> <image>...
# Puts the images on an images-only branch of origin without touching the
# working tree, the index or the current branch. Adds a commit on top of the
# branch when it exists. Never force-pushes. Prints one URL per image.
set -euo pipefail
branch=${1:?branch}; shift
[ $# -gt 0 ] || { echo "no images given" >&2; exit 1; }
idx=$(mktemp); rm -f "$idx"; trap 'rm -f "$idx"' EXIT
parent=""
if git ls-remote --exit-code --heads origin "$branch" >/dev/null 2>&1; then
  git fetch -q origin "$branch"
  parent=$(git rev-parse FETCH_HEAD)
  GIT_INDEX_FILE="$idx" git read-tree "$parent"
fi
names=()
for f in "$@"; do
  [ -f "$f" ] || { echo "missing: $f" >&2; exit 1; }
  blob=$(git hash-object -w "$f"); name=$(basename "$f")
  GIT_INDEX_FILE="$idx" git update-index --add --cacheinfo "100644,${blob},${name}"
  names+=("$name")
done
tree=$(GIT_INDEX_FILE="$idx" git write-tree)
msg="Before and after screenshots: ${names[*]}"
if [ -n "$parent" ]; then commit=$(git commit-tree "$tree" -p "$parent" -m "$msg")
else commit=$(git commit-tree "$tree" -m "$msg"); fi
git push -q origin "${commit}:refs/heads/${branch}"
slug=$(git remote get-url origin | sed -E 's#(git@github\.com:|https://github\.com/)##; s#\.git$##')
for n in "${names[@]}"; do echo "https://github.com/${slug}/blob/${branch}/${n}?raw=true"; done
