#!/usr/bin/env bash
#
# publish.sh — copy today's briefing markdown (and optional podcast mp3)
# into the site folder, regenerate HTML, and (optionally) git-push.
#
# Pipeline:
#   $SOURCE_DIR/<DATE>-briefing.md       →  $SITE_DIR/briefings/<DATE>-briefing.md
#   $SOURCE_DIR/podcast/<DATE>-podcast.mp3 (if exists)
#                                        →  $SITE_DIR/briefings/audio/<DATE>-podcast.mp3
#   build_site.py rebuilds HTML.
#   If $GIT_PUSH=1 and $SITE_DIR is a git repo, commit + push.
#
# Usage:
#   ./publish.sh               # today
#   ./publish.sh 2026-05-18    # specific date

set -euo pipefail

# ============================================================
# CONFIG — edit these for your setup, or set as env vars.
# ============================================================

# Where your raw daily briefing markdown files live. Each file is
# named "<YYYY-MM-DD>-briefing.md". Podcast mp3s (optional) live in
# <SOURCE_DIR>/podcast/<YYYY-MM-DD>-podcast.mp3.
: "${SOURCE_DIR:=$HOME/briefings-src}"

# Where the static site is built. This is also where build_site.py
# expects to find a `briefings/` subfolder. If you want HTML to land
# in a separate site repo (e.g. your portfolio), point this there.
: "${SITE_DIR:=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"

# Set to 1 to git add/commit/push after a successful build. Requires
# $SITE_DIR to be a git working tree with a configured remote.
: "${GIT_PUSH:=0}"

# ============================================================

DATE="${1:-$(date +%Y-%m-%d)}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_FILE="$SOURCE_DIR/${DATE}-briefing.md"

echo "→ Publishing briefing for $DATE"
echo "  source: $SOURCE_DIR"
echo "  site:   $SITE_DIR"

if [[ ! -f "$SRC_FILE" ]]; then
  echo "error: source markdown not found: $SRC_FILE" >&2
  exit 1
fi

mkdir -p "$SITE_DIR/briefings"
/bin/cp -f "$SRC_FILE" "$SITE_DIR/briefings/"
echo "  copied $(basename "$SRC_FILE") → briefings/"

SRC_MP3="$SOURCE_DIR/podcast/${DATE}-podcast.mp3"
if [[ -f "$SRC_MP3" ]]; then
  mkdir -p "$SITE_DIR/briefings/audio"
  /bin/cp -f "$SRC_MP3" "$SITE_DIR/briefings/audio/"
  echo "  copied $(basename "$SRC_MP3") → briefings/audio/"
fi

cd "$REPO_DIR"
python3 build_site.py "$SITE_DIR/briefings"

if [[ "$GIT_PUSH" != "1" ]]; then
  echo "✓ built. (set GIT_PUSH=1 to commit + push)"
  exit 0
fi

if [[ ! -d "$SITE_DIR/.git" ]]; then
  echo "warn: GIT_PUSH=1 but $SITE_DIR is not a git repo — skipping commit." >&2
  exit 0
fi

cd "$SITE_DIR"
git add briefings/
if git diff --cached --quiet; then
  echo "  nothing to commit — site is already up to date"
  exit 0
fi
git commit -m "Briefing $DATE"
git push
echo "✓ pushed."
