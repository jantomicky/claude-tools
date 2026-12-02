#!/usr/bin/env bash
set -euo pipefail
VIDEO="${1:?usage: bash contact-sheet.sh <video.mp4> [second ...]}"
shift
COLS="${COLS:-3}"
WIDTH="${WIDTH:-640}"
SHEET="${VIDEO%.*}.contact.jpg"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$#" -eq 0 ]; then
  DURATION="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO")"
  # shellcheck disable=SC2046
  set -- $(awk -v d="$DURATION" 'BEGIN { for (i = 0; i < 12; i++) printf "%.1f ", (i + 0.5) * d / 12 }')
fi

i=0
for second in "$@"; do
  ffmpeg -y -loglevel error -ss "$second" -i "$VIDEO" -frames:v 1 -vf "scale=$WIDTH:-2" \
    "$TMP/$(printf '%03d' "$i").jpg"
  i=$((i + 1))
done

ROWS=$(((i + COLS - 1) / COLS))
ffmpeg -y -loglevel error -start_number 0 -i "$TMP/%03d.jpg" -vf "tile=${COLS}x${ROWS}" -frames:v 1 "$SHEET"
echo "$(cd "$(dirname "$SHEET")" && pwd)/$(basename "$SHEET")"
echo "seconds, row by row, $COLS per row: $*"
