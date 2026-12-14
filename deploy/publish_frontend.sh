#!/usr/bin/env bash
# Publish built browser assets without restarting the API or modifying user data.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/frontend/.cache/node24/bin:$PATH"
mkdir -p frontend/.cache
stage="$(mktemp -d "$PWD/frontend/.cache/release.XXXXXXXX")"
trap 'rm -r -- "$stage"' EXIT
npm --prefix frontend run build -- --base=/skill/public/18085/ --outDir="$stage"
python3 code/backend/build_course.py --out "$stage/assets"
node --test tests/unit/*.test.mjs
COURSE_URL="file://$stage/assets/" node tests/integration/course.cjs
grep -q 'src="/skill/public/18085/assets/' "$stage/index.html"
dest=frontend/dist
mkdir -p "$dest/assets" backups
if [[ -f "$dest/index.html" ]]; then
  previous="$(mktemp -d "$PWD/backups/frontend.XXXXXXXX")"
  cp "$dest/index.html" "$previous/index.html"
  for file in user-test.html defense.html defense.pdf; do
    if [[ -f "$dest/assets/$file" ]]; then cp "$dest/assets/$file" "$previous/"; fi
  done
  printf 'Previous frontend: %s\n' "$previous"
fi
cp -a "$stage/assets/." "$dest/assets/"
mv "$stage/index.html" "$dest/index.html"
sha256sum "$dest/index.html" "$dest/assets/user-test.html" "$dest/assets/defense.html"
