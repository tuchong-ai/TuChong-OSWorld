# syntax=docker/dockerfile:1
# Shared desktop runtime for the Tuchong-OSWorld v3 task images.
# Build: docker build -f common/Dockerfile -t osworld-v3-base:1.0.0 common/
FROM debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e AS tapbuild
ENV DEBIAN_FRONTEND=noninteractive
RUN rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list \
 && printf '%s\n' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian/20261215T000000Z bookworm main' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian-security/20261215T000000Z bookworm-security main' \
 > /etc/apt/sources.list \
 && for i in 1 2 3; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 update -qq && break; [ "$i" = 3 ] && exit 1; sleep 5; done \
 && for i in 1 2 3; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 install -y --no-install-recommends gcc libc6-dev >/tmp/apt-tap.log 2>&1 && break; [ "$i" = 3 ] && { tail -80 /tmp/apt-tap.log; exit 1; }; apt-get -o Acquire::Retries=8 update -qq || true; sleep 5; done \
 && rm -rf /var/lib/apt/lists/*
COPY tap-file-roller.c /tmp/tap-file-roller.c
RUN cc -D_GNU_SOURCE -O2 -Wall -Wextra -o /tmp/file-roller.tap /tmp/tap-file-roller.c

FROM debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME=/home/oai
RUN rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list \
 && printf '%s\n' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian/20261215T000000Z bookworm main' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian-security/20261215T000000Z bookworm-security main' \
 > /etc/apt/sources.list \
 && for i in 1 2 3; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 update -qq && break; [ "$i" = 3 ] && exit 1; sleep 5; done \
 && for i in 1 2 3; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 install -y --no-install-recommends \
      xvfb xfce4-session xfwm4 xfdesktop4 xfce4-panel xfce4-settings xfconf xfce4-helpers \
      dbus-x11 x11-utils x11-xserver-utils xdotool wmctrl scrot fonts-dejavu-core \
      python3 python3-pil xauth >/tmp/apt-base.log 2>&1 && break; [ "$i" = 3 ] && { tail -80 /tmp/apt-base.log; exit 1; }; apt-get -o Acquire::Retries=8 update -qq || true; sleep 5; done \
 && rm -rf /var/lib/apt/lists/*

RUN rm -f /usr/bin/xfce4-appfinder /usr/bin/xfce4-terminal /usr/bin/xterm /usr/bin/uxterm \
 && rm -f /usr/share/applications/xfce4-terminal*.desktop \
 /usr/share/applications/xfce4-appfinder*.desktop \
 /usr/share/applications/python3*.desktop \
 /usr/share/applications/debian-uxterm.desktop \
 /usr/share/applications/debian-xterm.desktop \
 /etc/xdg/Thunar/uca.xml \
 /etc/xdg/autostart/xfsettingsd.desktop \
 /etc/xdg/autostart/xscreensaver.desktop \
 && rm -rf /usr/share/xfce4/appfinder /usr/share/xfce4/helpers/xfce4-terminal.desktop \
 && mkdir -p /etc/xdg/xfce4/xfconf/xfce-perchannel-xml \
 && printf '%s\n' \
 '<?xml version="1.0" encoding="UTF-8"?>' \
 '<channel name="xfce4-session" version="1.0">' \
 '  <property name="general" type="empty">' \
 '    <property name="FailsafeSessionName" type="string" value="Failsafe"/>' \
 '    <property name="LockCommand" type="string" value=""/>' \
 '  </property>' \
 '  <property name="sessions" type="empty">' \
 '    <property name="Failsafe" type="empty">' \
 '      <property name="IsFailsafe" type="bool" value="true"/>' \
 '      <property name="Count" type="int" value="1"/>' \
 '      <property name="Client0_Command" type="array">' \
 '        <value type="string" value="xfwm4"/>' \
 '      </property>' \
 '      <property name="Client0_Priority" type="int" value="15"/>' \
 '      <property name="Client0_PerScreen" type="bool" value="false"/>' \
 '    </property>' \
 '  </property>' \
 '</channel>' \
 > /etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml \
 && useradd -m -u 1000 -s /bin/bash oai \
 && mkdir -p /home/oai/Documents /home/oai/Desktop /home/oai/share /home/oai/.config \
              /tmp/.X11-unix /usr/local/libexec /etc/desktop-guard \
 && chmod 1777 /tmp/.X11-unix \
 && chown -R oai:oai /home/oai

COPY desktop_guard.py /usr/local/libexec/desktop_guard.py
COPY profiles.json /etc/desktop-guard/profiles.json
COPY desktop_session.sh /usr/local/bin/desktop_session.sh
COPY chromium-stub-wrapper.sh /usr/local/bin/chromium-stub-wrapper.sh
COPY pyautogui.py /opt/osworld_shim/pyautogui.py
COPY t05_archive_dispatcher.py /usr/local/libexec/t05_archive_dispatcher.py
COPY --from=tapbuild /tmp/file-roller.tap /usr/local/libexec/file-roller.tap
RUN ln -sf /usr/bin/python3 /usr/local/bin/python \
 && chmod 755 /usr/local/libexec/desktop_guard.py /usr/local/bin/desktop_session.sh \
              /usr/local/bin/chromium-stub-wrapper.sh /usr/local/libexec/t05_archive_dispatcher.py \
              /usr/local/libexec/file-roller.tap \
 && chmod 644 /etc/desktop-guard/profiles.json /opt/osworld_shim/pyautogui.py

RUN sed -i -E 's#<standard_session_servicedirs[[:space:]]*/>#<servicedir>/usr/share/dbus-1/services</servicedir>#' /usr/share/dbus-1/session.conf \
 && rm -f /usr/share/dbus-1/services/org.xfce.FileManager.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.FileManager1.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.service \
          /usr/share/dbus-1/services/org.gnome.FileRoller.service \
          /usr/share/dbus-1/services/org.gnome.ArchiveManager1.service \
 && rm -rf /home/oai/.local/share/dbus-1

WORKDIR /home/oai
