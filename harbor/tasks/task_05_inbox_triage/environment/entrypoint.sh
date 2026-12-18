#!/bin/bash
set -euo pipefail

export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export HOME=/home/oai

mkdir -p /home/oai/Inbox /home/oai/Desktop /home/oai/Documents /home/oai/share /var/log /tmp/.X11-unix
chmod 1777 /tmp/.X11-unix
mkdir -p /logs/agent 2>/dev/null || true
chmod 777 /logs/agent 2>/dev/null || true

/usr/bin/python3 -I /opt/inbox_triage/init_state.py
chown -R oai:oai /home/oai
rm -f /tmp/target_app_ready /tmp/target_app_wids /tmp/target_app_top_wid

/usr/sbin/runuser -u oai -- env HOME=/home/oai DISPLAY=:1 bash -s > /var/log/task_gui_start.log 2>&1 <<'EOS' &
source /usr/local/bin/desktop_session.sh
prepare_desktop_session
rm -f /tmp/.t05_archive.sock
setsid nohup /usr/bin/python3 -I -S -B /usr/local/libexec/t05_archive_dispatcher.py > /tmp/t05_archive_dispatcher.log 2>&1 < /dev/null &
for _ in $(seq 1 60); do
  [ -S /tmp/.t05_archive.sock ] && break
  sleep 0.1
done
setsid nohup /usr/local/libexec/desktop_guard.py desktop-t05 /home/oai/Inbox > /tmp/thunar.log 2>&1 < /dev/null &
twid=""
for _ in $(seq 1 240); do
  twid=$(wmctrl -l 2>/dev/null | grep -i 'Inbox' | head -1 | cut -d' ' -f1)
  [ -n "$twid" ] && break
  sleep 0.25
done
sleep 1
if [ -n "$twid" ]; then
  wmctrl -i -r "$twid" -b add,maximized_vert,maximized_horz 2>/dev/null || true
  wmctrl -i -a "$twid" 2>/dev/null || true
fi
setsid nohup /usr/local/libexec/desktop_guard.py mousepad /home/oai/Desktop/triage_policy.txt > /tmp/mousepad.log 2>&1 < /dev/null &
mwid=""
for _ in $(seq 1 240); do
  mwid=$(wmctrl -l 2>/dev/null | grep -i 'triage_policy.txt' | head -1 | cut -d' ' -f1)
  [ -n "$mwid" ] && break
  sleep 0.25
done
sleep 1
if [ -n "$mwid" ]; then
  wmctrl -i -r "$mwid" -b add,maximized_vert,maximized_horz 2>/dev/null || true
  wmctrl -i -a "$mwid" 2>/dev/null || true
fi
printf '%s\n%s\n' "$twid" "$mwid" > /tmp/target_app_wids
echo "$mwid" > /tmp/target_app_top_wid
touch /tmp/target_app_ready
EOS

exec sleep infinity
