#!/usr/bin/env bash
# UI-only pause. Preserve the previous web build and leave all API settings alone.
set -euo pipefail
release=/home/ubuntu/currentzero-hide-screenshot-20261019
test -f "$release/web.tar.gz"
test -d /srv/currentzero/web
test ! -e /srv/currentzero/web-before-hide-screenshot-20261019
test ! -e /srv/currentzero/web-hide-screenshot-20261019
mkdir /srv/currentzero/web-hide-screenshot-20261019
tar -xzf "$release/web.tar.gz" -C /srv/currentzero/web-hide-screenshot-20261019
test -f /srv/currentzero/web-hide-screenshot-20261019/index.html
test -f /srv/currentzero/web-hide-screenshot-20261019/main.dart.js
chown -R root:root /srv/currentzero/web-hide-screenshot-20261019
mv /srv/currentzero/web /srv/currentzero/web-before-hide-screenshot-20261019
mv /srv/currentzero/web-hide-screenshot-20261019 /srv/currentzero/web
systemctl is-active currentzero-api caddy
# No backend restart, configuration changes, credential access, or deletions.
