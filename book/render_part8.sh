#!/usr/bin/env bash
# Draw the Part VIII figures and rasterize them at 3x with headless Chrome.
set -e
cd "$(dirname "$0")/figures"
python3 part8_figs.py "$@"
cd part8
for f in ${1:+$1}*.svg; do
  wh=$(grep -o 'viewBox="0 0 [0-9]* [0-9]*"' "$f" | head -1 | sed 's/viewBox="0 0 //; s/"//; s/ /,/')
  google-chrome --headless=new --no-sandbox --hide-scrollbars --force-device-scale-factor=3 \
    --default-background-color=FFFFFFFF --window-size="$wh" --screenshot="$PWD/${f%.svg}.png" "file://$PWD/$f" >/dev/null 2>&1
done
