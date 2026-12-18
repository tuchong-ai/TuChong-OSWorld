#!/bin/bash
set -euo pipefail

export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export HOME=/home/oai

mkdir -p /home/oai/Documents /home/oai/Desktop /home/oai/share /var/log /tmp/.X11-unix
chmod 1777 /tmp/.X11-unix
mkdir -p /logs/agent 2>/dev/null || true
chmod 777 /logs/agent 2>/dev/null || true

rm -rf /home/oai/Documents/Incident_Review
/usr/bin/python3 -I /opt/incident_postmortem/init_state.py

LO_USER=/home/oai/.config/libreoffice/4/user
mkdir -p "$LO_USER"
cat > "$LO_USER/registrymodifications.xcu" <<'XCU'
<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema">
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="WarnAlienFormat" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="UseDocumentFormat" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Security/Scripting"><prop oor:name="MacroSecurityLevel" oor:op="fuse"><value>3</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Security/Scripting"><prop oor:name="OfficeBasic" oor:op="fuse"><value>0</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Security/Scripting"><prop oor:name="DisableMacrosExecution" oor:op="fuse"><value>true</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Security/Scripting"><prop oor:name="ExecutePlugins" oor:op="fuse"><value>false</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Security/Scripting"><prop oor:name="CheckDocumentEvents" oor:op="fuse"><value>false</value></prop></item>
</oor:items>
XCU

chown -R oai:oai /home/oai
rm -f /tmp/target_app_ready /tmp/target_app_wids /tmp/target_app_top_wid

/usr/sbin/runuser -u oai -- env HOME=/home/oai DISPLAY=:1 bash -s > /var/log/task_gui_start.log 2>&1 <<'EOS' &
source /usr/local/bin/desktop_session.sh
prepare_desktop_session
setsid nohup /usr/local/libexec/desktop_guard.py mousepad \
  /home/oai/Documents/Incident_Review/raw_notes.txt \
  /home/oai/Documents/Incident_Review/policy_excerpt.txt > /tmp/mousepad.log 2>&1 < /dev/null &
mwid=""
for _ in $(seq 1 240); do
  mwid=$(wmctrl -l 2>/dev/null | grep -i 'mousepad' | head -1 | cut -d' ' -f1)
  [ -n "$mwid" ] && break
  sleep 0.25
done
sleep 1
if [ -n "$mwid" ]; then
  wmctrl -i -r "$mwid" -b add,maximized_vert,maximized_horz 2>/dev/null || true
fi
setsid nohup /usr/local/libexec/desktop_guard.py libreoffice \
  --writer --norestore --nologo --nofirststartwizard \
  /home/oai/Documents/Incident_Review/template.docx > /tmp/libreoffice.log 2>&1 < /dev/null &
wwid=""
for _ in $(seq 1 240); do
  wwid=$(wmctrl -l 2>/dev/null | grep -i 'template.docx' | head -1 | cut -d' ' -f1)
  [ -n "$wwid" ] && break
  sleep 0.25
done
sleep 1
if [ -n "$wwid" ]; then
  wmctrl -i -r "$wwid" -b add,maximized_vert,maximized_horz 2>/dev/null || true
  wmctrl -i -a "$wwid" 2>/dev/null || true
fi
printf '%s\n%s\n' "$mwid" "$wwid" > /tmp/target_app_wids
echo "$wwid" > /tmp/target_app_top_wid
touch /tmp/target_app_ready
EOS

exec sleep infinity
