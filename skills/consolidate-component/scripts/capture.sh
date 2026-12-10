#!/usr/bin/env bash
# usage: capture.sh <url> <output.png> [height=700] [width=1100]
# Headless Chrome at 2x pixels. Requests the page once first so a dev server
# compiles it, then waits for it to settle before the screenshot.
set -euo pipefail
url=${1:?url}; out=${2:?output png}; h=${3:-700}; w=${4:-1100}
chrome=${CHROME_BIN:-}
if [ -z "$chrome" ]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "$(command -v google-chrome || true)" "$(command -v chromium || true)" \
           "$(command -v chromium-browser || true)"; do
    if [ -n "$c" ] && [ -x "$c" ]; then chrome=$c; break; fi
  done
fi
[ -n "$chrome" ] || { echo "no Chrome found; set CHROME_BIN" >&2; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 120 "$url" || true)
[ "$code" = 200 ] || { echo "page answered $code: $url" >&2; exit 1; }
profile=$(mktemp -d); trap 'rm -rf "$profile"' EXIT
"$chrome" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$profile" \
  --force-device-scale-factor=2 --window-size="$w,$h" --virtual-time-budget=8000 \
  --screenshot="$out" "$url" >/dev/null 2>&1
[ -s "$out" ] || { echo "no image written" >&2; exit 1; }
echo "$out $(wc -c < "$out" | tr -d ' ') bytes"
