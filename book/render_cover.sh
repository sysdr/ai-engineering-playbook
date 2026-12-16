#!/usr/bin/env bash
# Draw the whole-book cover art and rasterize it at 3x with headless Chrome on white.
set -e
cd "$(dirname "$0")/figures"
python3 cover_book.py
wh=$(grep -o 'viewBox="0 0 [0-9]* [0-9]*"' cover-book.svg | head -1 | sed 's/viewBox="0 0 //; s/"//; s/ /,/')
google-chrome --headless=new --no-sandbox --hide-scrollbars --force-device-scale-factor=3 \
  --default-background-color=FFFFFFFF --window-size="$wh" --screenshot="$PWD/cover-book.png" "file://$PWD/cover-book.svg" >/dev/null 2>&1
