# syntax=docker/dockerfile:1
ARG BASE_IMAGE=osworld-v3-base:1.0.0
FROM ${BASE_IMAGE}
ENV DEBIAN_FRONTEND=noninteractive
RUN rm -f /etc/apt/sources.list.d/*.sources /etc/apt/sources.list \
 && printf '%s\n' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian/20261215T000000Z bookworm main' \
 'deb [trusted=yes] http://snapshot.debian.org/archive/debian-security/20261215T000000Z bookworm-security main' \
 > /etc/apt/sources.list \
 && for i in 1 2 3 4; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 update -qq && break; [ "$i" = 4 ] && exit 1; sleep 5; done \
 && for i in 1 2 3 4; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 install -y --no-install-recommends \
      thunar mousepad ristretto xpdf file-roller thunar-archive-plugin \
      p7zip-full zip unzip python3-reportlab python3-pil >/tmp/apt.log 2>&1 && break; \
      [ "$i" = 4 ] && { tail -80 /tmp/apt.log; exit 1; }; apt-get -o Acquire::Retries=8 update -qq || true; sleep 5; done \
 && rm -rf /var/lib/apt/lists/* \
 && ln -sf /usr/local/bin/chromium-stub-wrapper.sh /usr/bin/chromium \
 && ln -sf /usr/bin/xpdf.real /usr/bin/xpdf \
 && install -m 755 /usr/local/libexec/file-roller.tap /usr/libexec/thunar-archive-plugin/file-roller.tap \
 && rm -f /usr/libexec/thunar-archive-plugin/ark.tap /usr/libexec/thunar-archive-plugin/engrampa.tap \
 && rm -f /usr/bin/xfce4-appfinder /usr/bin/xfce4-terminal /usr/bin/xterm /usr/bin/uxterm \
 && rm -f /usr/share/applications/xfce4-terminal*.desktop \
          /usr/share/applications/xfce4-appfinder*.desktop \
          /usr/share/applications/python3*.desktop \
          /usr/share/applications/libreoffice*.desktop \
          /usr/share/applications/chromium.desktop \
          /etc/xdg/Thunar/uca.xml

RUN rm -f /usr/bin/7z /usr/bin/7za /usr/bin/7zr

COPY init_state.py /opt/inbox_triage/init_state.py
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod 700 /opt/inbox_triage /opt/inbox_triage/init_state.py /usr/local/bin/entrypoint.sh

RUN sed -i -E 's#<standard_session_servicedirs[[:space:]]*/>#<servicedir>/usr/share/dbus-1/services</servicedir>#' /usr/share/dbus-1/session.conf \
 && rm -f /usr/share/dbus-1/services/org.xfce.FileManager.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.FileManager1.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.service \
          /usr/share/dbus-1/services/org.gnome.FileRoller.service \
          /usr/share/dbus-1/services/org.gnome.ArchiveManager1.service \
 && rm -rf /home/oai/.local/share/dbus-1

WORKDIR /home/oai
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
