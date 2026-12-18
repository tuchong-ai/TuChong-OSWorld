#!/bin/bash
set -euo pipefail

export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export HOME=/home/oai

mkdir -p /home/oai/Documents /home/oai/Desktop /home/oai/share /tmp/.X11-unix /var/lib/schedulehub /var/log
chmod 1777 /tmp/.X11-unix
mkdir -p /logs/agent 2>/dev/null || true
chmod 777 /logs/agent 2>/dev/null || true

rm -f /var/lib/schedulehub/state.json /var/lib/schedulehub/state.json.tmp
chmod 700 /var/lib/schedulehub
/usr/bin/python3 -I /opt/schedulehub/init_state.py
chmod 600 /var/lib/schedulehub/state.json
chown -R oai:oai /home/oai

/usr/bin/python3 -I /opt/schedulehub/app.py > /var/log/schedulehub.log 2>&1 &
rm -f /tmp/target_app_ready /tmp/target_app_wids /tmp/target_app_top_wid

/usr/sbin/runuser -u oai -- env HOME=/home/oai DISPLAY=:1 bash -s > /var/log/task_gui_start.log 2>&1 <<'EOS' &
source /usr/local/bin/desktop_session.sh
prepare_desktop_session
touch /tmp/target_app_ready
EOS

exec sleep infinity
