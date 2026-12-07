#!/usr/bin/env bash
# Copies SEObird's seobird-seo skill into skills/seobird-seo.
# SEObird's repo is private, so the public catalog ships this copy. Edit the skill in SEObird,
# then run: scripts/sync-seobird.sh /path/to/seobird
set -euo pipefail
src="${1:?usage: scripts/sync-seobird.sh /path/to/seobird}/skills/seobird-seo"
dest="$(cd "$(dirname "$0")/.." && pwd)/skills/seobird-seo"
[ -f "$src/SKILL.md" ] || { echo "no skill at $src" >&2; exit 1; }
rm -rf "$dest"
mkdir -p "$dest"
# Only files SEObird tracks, so caches and local files never come across.
git -C "$src" ls-files -z . | (cd "$src" && xargs -0 cp --parents -t "$dest")
echo "Synced $(git -C "$src" rev-parse --short HEAD) into skills/seobird-seo"
