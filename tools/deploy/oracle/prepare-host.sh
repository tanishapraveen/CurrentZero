#!/bin/sh
# Fresh Ubuntu host preparation. Does not publish the application or any database.
set -eu
test "$(id -u)" = 0
test "$(uname -m)" = aarch64
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get -o DPkg::Lock::Timeout=60 install -y --no-install-recommends \
  ca-certificates curl gnupg debian-keyring debian-archive-keyring \
  apt-transport-https python3-venv python3-dev build-essential \
  docker.io docker-buildx iptables-persistent
if [ ! -f /usr/share/keyrings/caddy-stable-archive-keyring.gpg ]; then
  curl --fail --silent --show-error --location \
    https://dl.cloudsmith.io/public/caddy/stable/gpg.key \
    -o /tmp/currentzero-caddy-signing-key.asc
  gpg --dearmor --output /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
    /tmp/currentzero-caddy-signing-key.asc
fi
curl --fail --silent --show-error --location \
  https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt \
  -o /etc/apt/sources.list.d/caddy-stable.list
chmod 0644 /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
  /etc/apt/sources.list.d/caddy-stable.list
apt-get update
apt-get -o DPkg::Lock::Timeout=60 install -y --no-install-recommends caddy
systemctl stop caddy
systemctl enable docker
systemctl start docker
if ! id currentzero >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/currentzero --create-home \
    --shell /usr/sbin/nologin currentzero
fi
install -d -o root -g root -m 0755 /opt/currentzero /srv/currentzero
install -d -o root -g currentzero -m 0750 /etc/currentzero
install -d -o currentzero -g currentzero -m 0700 /var/lib/currentzero
python3 --version
docker --version
caddy version
printf 'Host preparation complete; application not published.\n'
