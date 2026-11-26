#!/usr/bin/env bash
# Frontend-only lesson interaction and rapid-round timer repair.
set -euo pipefail
release=/home/ubuntu/currentzero-lesson-game-20261024
test -f "$release/web.tar.gz"
test -d /srv/currentzero/web
test ! -e /srv/currentzero/web-before-lesson-game-20261024
test ! -e /srv/currentzero/web-lesson-game-20261024
mkdir /srv/currentzero/web-lesson-game-20261024
tar -xzf "$release/web.tar.gz" -C /srv/currentzero/web-lesson-game-20261024
test -f /srv/currentzero/web-lesson-game-20261024/index.html
test -f /srv/currentzero/web-lesson-game-20261024/main.dart.js
chown -R root:root /srv/currentzero/web-lesson-game-20261024
mv /srv/currentzero/web /srv/currentzero/web-before-lesson-game-20261024
mv /srv/currentzero/web-lesson-game-20261024 /srv/currentzero/web
systemctl is-active currentzero-api caddy
sha256sum /srv/currentzero/web/main.dart.js
# Previous release retained. No backend, privacy, or account settings changed.
