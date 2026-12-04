#!/usr/bin/env bash
# render.sh, lint, poster, render and check one design piece.
#
#   render.sh <piece-dir> <poster-second> [poster|gif|motion]
#
# poster  the composition's frame at <poster-second>, captured at 2x, and nothing else.
# gif     the poster, the MP4, then the GIF encoded from the MP4 with a palette pass, encoded
#         again with fewer colours while it weighs over 5 MB.
# motion  the default. The poster is copied over assets/cover.png where the piece has one,
#         BEFORE the render, so the video opens on the current version and never on the last
#         one. Then the MP4 and the first-to-last frame match.
# Every render goes to a temporary file first, so a failed render never leaves the previous
# file looking like a pass. The engine's telemetry is turned off before the first call.
set -euo pipefail

usage="usage: render.sh <piece-dir> <poster-second> [poster|gif|motion]"
dir="${1:?$usage}"
at="${2:?$usage}"
mode="${3:-motion}"
case "$mode" in poster|gif|motion) ;; *) echo "STOP: render failed, unknown variant $mode"; exit 1 ;; esac
cd "$dir"
slug="$(basename "$PWD")"
hf() { npx --yes hyperframes "$@"; }
hf telemetry disable >/dev/null 2>&1 || true

# The engine prints `0 errors, 0 warnings` on a clean file and `0 error(s)` beside a warning.
# Both forms pass; any other count stops.
lint="$(hf lint 2>&1 || true)"
if ! printf '%s\n' "$lint" | grep -qE '(^|[^0-9])0 error(s|\(s\))'; then
  printf '%s\n' "$lint" | tail -25
  echo "STOP: render failed, the lint reports errors"
  exit 1
fi
printf '%s\n' "$lint" | grep -E 'error' | head -3

w="$(grep -o 'data-width="[0-9]*"' index.html | head -1 | grep -o '[0-9]*')"
h="$(grep -o 'data-height="[0-9]*"' index.html | head -1 | grep -o '[0-9]*')"
[ -n "$w" ] && [ -n "$h" ] || { echo "STOP: render failed, the root carries no data-width or data-height"; exit 1; }
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

hf snapshot --at "$at" --no-end --zoom "0,0,$w,$h" --zoom-scale 2 --describe false -o "$tmp/poster" >/dev/null
mkdir -p renders
cp "$tmp"/poster/frame-00-*.png "renders/$slug-poster.png"
echo "poster  renders/$slug-poster.png  $(ffprobe -v error -show_entries stream=width,height -of csv=p=0 "renders/$slug-poster.png")"
[ "$mode" = poster ] && exit 0

if [ "$mode" = motion ] && [ -f assets/cover.png ]; then
  cp "renders/$slug-poster.png" assets/cover.png
  echo "cover   assets/cover.png refreshed from the poster"
fi

hf render --fps 30 --quality delivery -o "$tmp/$slug.mp4" 2>&1 | grep -E 'MB ·|rror' || true
if [ ! -s "$tmp/$slug.mp4" ]; then echo "STOP: render failed, no MP4 written"; exit 1; fi
mv "$tmp/$slug.mp4" "renders/$slug.mp4"
echo "video   renders/$slug.mp4  $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of csv=p=0 "renders/$slug.mp4")"

if [ "$mode" = motion ]; then
  ffmpeg -v error -y -i "renders/$slug.mp4" -frames:v 1 "$tmp/first.png"
  ffmpeg -v error -y -sseof -0.1 -i "renders/$slug.mp4" -update 1 "$tmp/last.png"
  psnr="$(ffmpeg -i "$tmp/first.png" -i "$tmp/last.png" -lavfi psnr -f null - 2>&1 | grep -o 'average:[0-9.inf]*' | cut -d: -f2)"
  echo "loop    first against last frame, PSNR ${psnr} dB, the gate asks above 30"
  exit 0
fi

# gif: palette pass, then fewer colours while the file is over 5 MB.
limit=5242880
colours=200
while :; do
  ffmpeg -v error -y -i "renders/$slug.mp4" -vf "fps=15,scale=$w:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full:max_colors=$colours[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle" "$tmp/$slug.gif"
  size="$(wc -c < "$tmp/$slug.gif" | tr -d ' ')"
  if [ "$size" -le "$limit" ] || [ "$colours" -le 48 ]; then break; fi
  colours=$((colours - 40))
done
mv "$tmp/$slug.gif" "renders/$slug.gif"
echo "gif     renders/$slug.gif  $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "renders/$slug.gif")  ${size} bytes at ${colours} colours"
[ "$size" -le "$limit" ] || echo "gif     over 5 MB at the lowest palette: shorten the loop or simplify the frame"
