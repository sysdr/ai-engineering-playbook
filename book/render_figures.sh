#!/usr/bin/env bash
# Draw the line-art SVG figures, then rasterize them with headless Chrome at 3x for the PDF.
# Needs the fonts in theme/fonts installed locally (fc-cache) so Chrome can use them.
set -e
cd "$(dirname "$0")/figures"
python3 figures.py
for f in *.svg; do
  wh=$(grep -o 'viewBox="0 0 [0-9]* [0-9]*"' "$f" | head -1 | sed 's/viewBox="0 0 //; s/"//; s/ /,/')
  bg=FFFFFFFF; [ "$f" = cover.svg ] && bg=0B1220FF
  google-chrome --headless=new --no-sandbox --hide-scrollbars --force-device-scale-factor=3 \
    --default-background-color=$bg --window-size="$wh" --screenshot="$PWD/${f%.svg}.png" "file://$PWD/$f" >/dev/null 2>&1
done
