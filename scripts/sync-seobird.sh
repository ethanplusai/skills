#!/usr/bin/env bash
# Export the committed skill only. Stage the replacement before touching the public copy.
set -euo pipefail
source_repo="${1:?usage: scripts/sync-seobird.sh /path/to/seobird}"
root="$(cd "$(dirname "$0")/.." && pwd)"
skill=skills/seobird-seo
commit=$(git -C "$source_repo" rev-parse HEAD)
if [ -n "$(git -C "$source_repo" status --porcelain -- "$skill")" ] ||
   [ -n "$(git -C "$root" status --porcelain -- "$skill")" ]; then
  echo "Commit skill edits before syncing." >&2
  exit 1
fi
stage=$(mktemp -d "$root/skills/.sync.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
git -C "$source_repo" archive "$commit:$skill" | tar -xf - -C "$stage"
for file in SKILL.md scripts/compare_pages.py scripts/find_queries.py scripts/score_visibility.py scripts/research/doctor.py; do
  test -s "$stage/$file" || { echo "Missing $file" >&2; exit 1; }
done
test -x "$stage/scripts/research/seo" || { echo "Missing executable research CLI" >&2; exit 1; }
# Keep a recoverable copy until the rename succeeds.
mv "$root/$skill" "$stage.old"
mv "$stage" "$root/$skill" || { mv "$stage.old" "$root/$skill"; exit 1; }
rm -rf "$stage.old"
echo "Synced $commit into $skill"
