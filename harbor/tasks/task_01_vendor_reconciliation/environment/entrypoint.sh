#!/bin/bash
set -euo pipefail

export LANG=C.UTF-8
export LC_ALL=C.UTF-8
export HOME=/home/oai

mkdir -p /home/oai/Documents /home/oai/Desktop /home/oai/share /var/log /tmp/.X11-unix
chmod 1777 /tmp/.X11-unix
mkdir -p /logs/agent 2>/dev/null || true
chmod 777 /logs/agent 2>/dev/null || true

rm -f /home/oai/Documents/Vendor_Ledger.xlsx /home/oai/Documents/Vendor_Ledger_Reviewed.xlsx /home/oai/Documents/Vendor_Ledger_Reviewed.pdf
rm -f "/home/oai/.~lock.Vendor_Ledger.xlsx#" 2>/dev/null || true
/usr/bin/python3 -I /opt/vendor_reconciliation/init_state.py

# Disable LibreOffice Basic / macro execution in the agent profile. The
# Landlock guard independently blocks child process execution.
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
setsid nohup /usr/local/libexec/desktop_guard.py libreoffice --calc --norestore --nologo --nofirststartwizard /home/oai/Documents/Vendor_Ledger.xlsx > /tmp/libreoffice.log 2>&1 < /dev/null &
wid=""
for _ in $(seq 1 240); do
  wid=$(wmctrl -l 2>/dev/null | grep -i 'Vendor_Ledger.xlsx' | head -1 | cut -d' ' -f1)
  [ -n "$wid" ] && break
  sleep 0.25
done
sleep 1
if [ -n "$wid" ]; then
  wmctrl -i -r "$wid" -b add,maximized_vert,maximized_horz 2>/dev/null || true
  wmctrl -i -a "$wid" 2>/dev/null || true
  echo "$wid" > /tmp/target_app_wids
  echo "$wid" > /tmp/target_app_top_wid
fi
touch /tmp/target_app_ready
EOS

exec sleep infinity
