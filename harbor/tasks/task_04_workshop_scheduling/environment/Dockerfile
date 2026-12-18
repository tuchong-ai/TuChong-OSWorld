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
 && for i in 1 2 3 4; do apt-get -o Acquire::Retries=8 -o Acquire::http::Timeout=120 install -y --no-install-recommends chromium >/tmp/apt.log 2>&1 && break; [ "$i" = 4 ] && { tail -80 /tmp/apt.log; exit 1; }; apt-get -o Acquire::Retries=8 update -qq || true; sleep 5; done \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /usr/bin/chromium

COPY chromium-wrapper.sh /usr/bin/chromium
COPY browser-policy.json /etc/chromium/policies/managed/harbor-v2.json
RUN chmod 755 /usr/bin/chromium
COPY app.py /opt/schedulehub/app.py
COPY init_state.py /opt/schedulehub/init_state.py
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod 700 /opt/schedulehub /opt/schedulehub/app.py /opt/schedulehub/init_state.py /usr/local/bin/entrypoint.sh

RUN sed -i -E 's#<standard_session_servicedirs[[:space:]]*/>#<servicedir>/usr/share/dbus-1/services</servicedir>#' /usr/share/dbus-1/session.conf \
 && rm -f /usr/share/dbus-1/services/org.xfce.FileManager.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.FileManager1.service \
          /usr/share/dbus-1/services/org.xfce.Thunar.service \
          /usr/share/dbus-1/services/org.gnome.FileRoller.service \
          /usr/share/dbus-1/services/org.gnome.ArchiveManager1.service \
 && rm -rf /home/oai/.local/share/dbus-1

WORKDIR /home/oai
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
