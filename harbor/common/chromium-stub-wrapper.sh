#!/bin/bash
# Safe placeholder for Harbor's computer-1 runtime on tasks that do not use a
# browser.  Harbor always tries to launch /usr/bin/chromium and waits for a
# window whose title contains "chromium".  A real browser is not installed for
# these tasks; xmessage provides a harmless managed window with no command or
# network capability and keeps the desktop runtime compatible.
set -u

for _ in $(seq 1 1200); do
  [ -f /tmp/target_app_ready ] && break
  sleep 0.1
done

wids=""
if [ -f /tmp/target_app_wids ]; then
  mapfile -t wids < /tmp/target_app_wids
fi

# Start a harmless managed window.  argv[0] is "chromium" so Harbor's process
# liveness check (pgrep -f chromium) observes the expected process name.
setsid nohup bash -c 'exec -a chromium /usr/bin/xmessage -title "Chromium Desktop Helper" -buttons "" -geometry 360x100+900+680 "Browser is not used by this task."' >/tmp/chromium_stub.log 2>&1 </dev/null &
child=$!

SWID=""
for _ in $(seq 1 200); do
  SWID=$(wmctrl -l 2>/dev/null | grep -i 'Chromium Desktop Helper' | head -1 | cut -d' ' -f1)
  [ -n "$SWID" ] && break
  sleep 0.1
done
sleep 0.3

if [ -n "$SWID" ]; then
  wmctrl -i -r "$SWID" -b add,below 2>/dev/null || true
fi
for wid in "${wids[@]}"; do
  [ -n "$wid" ] && wmctrl -i -r "$wid" -b remove,above 2>/dev/null || true
  [ -n "$wid" ] && wmctrl -i -a "$wid" 2>/dev/null || true
  sleep 0.08
done
if [ -f /tmp/target_app_top_wid ]; then
  topwid=$(cat /tmp/target_app_top_wid 2>/dev/null || true)
  [ -n "$topwid" ] && wmctrl -i -a "$topwid" 2>/dev/null || true
fi
wait "$child"
