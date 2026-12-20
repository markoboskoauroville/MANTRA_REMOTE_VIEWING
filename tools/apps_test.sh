#!/bin/zsh
# apps_test.sh: the proof of the v72 APPS key (queue item 162, 20.12.2026). Run ONLY when the strategy tab says the
# Mac's screen is free: each APPS press brings an app to the front on the Mac.
#   1. Dock Switcher v18 into /Applications (signed "Mantra Apps"), started; /windows must carry "z".
#   2. The emulator (Pixel_7_API_35, headless) opens Mantra Remote Viewing, linked to this Mac.
#   3. adb screenrecord while APPS is pressed 4 times, 4 s apart; the MP4 and one frame come out.
#   4. Chrome goes back to the front at the end.
set -e
OUT=${OUT:-/Users/markobosko/Developer/MANTRA_REMOTE/docs/proof}
ZIP=${ZIP:-/private/tmp/claude-501/s/283483768176/scratchpad/dl/mac/app.zip}
EMU=emulator-5554
APP="Dock Switcher (Mantra)"
mkdir -p "$OUT"

step=${1:-all}

if [[ $step == all || $step == mac ]]; then
  osascript -e "quit app \"$APP\"" 2>/dev/null || true
  tmp=$(mktemp -d); ditto -x -k "$ZIP" "$tmp"
  rm -rf "/Applications/$APP.app.old"; [[ -d "/Applications/$APP.app" ]] && mv "/Applications/$APP.app" "/Applications/$APP.app.old"
  ditto "$tmp/$APP.app" "/Applications/$APP.app"
  if ! codesign --force --deep --sign "Mantra Apps" "/Applications/$APP.app"; then
    rm -rf "/Applications/$APP.app"; mv "/Applications/$APP.app.old" "/Applications/$APP.app"; echo "sign failed: old copy back"; exit 1
  fi
  rm -rf "/Applications/$APP.app.old"
  open -g "/Applications/$APP.app"; sleep 3
  curl -s -m 4 127.0.0.1:8861/windows | python3 -c 'import json,sys; w=json.load(sys.stdin)["windows"]; print(len(w),"windows; z present:", all("z" in x for x in w))'
fi

if [[ $step == all || $step == phone ]]; then
  adb -s $EMU shell am start -n com.mantra.remote/.MainActivity >/dev/null; sleep 8
  adb -s $EMU shell screenrecord --time-limit 30 /sdcard/apps_v72.mp4 & rec=$!
  sleep 2
  for n in 1 2 3 4; do
    adb -s $EMU shell uiautomator dump /sdcard/ui.xml >/dev/null
    xy=$(adb -s $EMU shell cat /sdcard/ui.xml | python3 -c '
import re,sys
x=sys.stdin.read()
for m in re.finditer(r"text=\"APPS\"[^>]*bounds=\"\[(\d+),(\d+)\]\[(\d+),(\d+)\]\"", x):
    a,b,c,d=map(int,m.groups()); print((a+c)//2,(b+d)//2); break')
    [[ -z $xy ]] && { echo "APPS key not found on the screen"; break; }
    adb -s $EMU shell input tap ${=xy}; echo "APPS press $n at $xy"; sleep 4
  done
  wait $rec || true
  adb -s $EMU pull /sdcard/apps_v72.mp4 "$OUT/apps_v72.mp4" >/dev/null
  ffmpeg -loglevel error -y -ss 9 -i "$OUT/apps_v72.mp4" -frames:v 1 "$OUT/apps_v72.png"
  open -a "Google Chrome"   # his Chrome back in front
  ls -la "$OUT"
fi
