#!/usr/bin/env bash
# Frontend-only repair. Keep the previous release intact for rollback.
set -euo pipefail
release=/home/ubuntu/currentzero-loading-states-20261024
test -f "$release/web.tar.gz"
test -d /srv/currentzero/web
test ! -e /srv/currentzero/web-before-loading-states-20261024
test ! -e /srv/currentzero/web-loading-states-20261024
mkdir /srv/currentzero/web-loading-states-20261024
tar -xzf "$release/web.tar.gz" -C /srv/currentzero/web-loading-states-20261024
test -f /srv/currentzero/web-loading-states-20261024/index.html
test -f /srv/currentzero/web-loading-states-20261024/main.dart.js
chown -R root:root /srv/currentzero/web-loading-states-20261024
mv /srv/currentzero/web /srv/currentzero/web-before-loading-states-20261024
mv /srv/currentzero/web-loading-states-20261024 /srv/currentzero/web
systemctl is-active currentzero-api caddy
sha256sum /srv/currentzero/web/main.dart.js
# No backend restart, configuration/credential changes, or deletions.
