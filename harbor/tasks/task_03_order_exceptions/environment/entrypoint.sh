#!/bin/bash
set -euo pipefail

export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export HOME=/home/oai

mkdir -p /home/oai/Documents /home/oai/Desktop /home/oai/share /tmp/.X11-unix /var/lib/harborops /var/log
chmod 1777 /tmp/.X11-unix
mkdir -p /logs/agent 2>/dev/null || true
chmod 777 /logs/agent 2>/dev/null || true

rm -f /var/lib/harborops/state.json /var/lib/harborops/state.json.tmp
chmod 700 /var/lib/harborops
/usr/bin/python3 -I /opt/harborops/init_state.py
chmod 600 /var/lib/harborops/state.json
chown -R oai:oai /home/oai

/usr/bin/python3 -I /opt/harborops/app.py > /var/log/harborops.log 2>&1 &
rm -f /tmp/target_app_ready /tmp/target_app_wids /tmp/target_app_top_wid

/usr/sbin/runuser -u oai -- env HOME=/home/oai DISPLAY=:1 bash -s > /var/log/task_gui_start.log 2>&1 <<'EOS' &
source /usr/local/bin/desktop_session.sh
prepare_desktop_session
touch /tmp/target_app_ready
EOS

exec sleep infinity
