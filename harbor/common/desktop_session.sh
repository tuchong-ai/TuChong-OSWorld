#!/bin/bash
# Wait for Harbor's Xvfb + minimal XFCE session (xfwm4 only).
# The image's xfce4-session Failsafe config starts xfwm4 and nothing else, so
# there is no panel, desktop icon runner, or session-respawned launcher.
prepare_desktop_session() {
  for _ in $(seq 1 240); do [ -S /tmp/.X11-unix/X1 ] && break; sleep 0.25; done
  for _ in $(seq 1 240); do wmctrl -m >/dev/null 2>&1 && break; sleep 0.25; done
  for _ in $(seq 1 40); do
    wmctrl -m 2>/dev/null | grep -q '^Name:' && break
    sleep 0.1
  done
  # Reuse the session bus launched by xfce4-session so guarded apps can read
  # desktop settings without spawning their own dbus-launch process.
  xsess=$(pgrep -u oai -x xfce4-session | head -1 || true)
  if [ -n "$xsess" ] && [ -r "/proc/$xsess/environ" ]; then
    bus=$(tr '\0' '\n' < "/proc/$xsess/environ" 2>/dev/null | sed -n 's/^DBUS_SESSION_BUS_ADDRESS=//p' | head -1)
    [ -n "$bus" ] && export DBUS_SESSION_BUS_ADDRESS="$bus"
  fi
}
