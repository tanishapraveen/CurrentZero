#!/usr/bin/env bash
# Fixed, rollback-preserving update of the existing guest deployment.
set -euo pipefail
release=/home/ubuntu/currentzero-lookalikes-20261019
test -f "$release/security_analyzer_v1_backend-2.0.0.dev0-py3-none-any.whl"
test -f "$release/web.tar.gz"
test -d /srv/currentzero/web
test ! -e /srv/currentzero/web-before-lookalikes-20261019
test ! -e /srv/currentzero/web-lookalikes-20261019
test ! -e /opt/currentzero/backend-before-lookalikes-20261019.tar.gz
mkdir /srv/currentzero/web-lookalikes-20261019
tar -xzf "$release/web.tar.gz" -C /srv/currentzero/web-lookalikes-20261019
test -f /srv/currentzero/web-lookalikes-20261019/index.html
test -f /srv/currentzero/web-lookalikes-20261019/main.dart.js
chown -R root:root /srv/currentzero/web-lookalikes-20261019
tar -czf /opt/currentzero/backend-before-lookalikes-20261019.tar.gz \
  -C /opt/currentzero/venv/lib/python3.12/site-packages \
  security_analyzer_v1 security_analyzer_v1_backend-2.0.0.dev0.dist-info
/opt/currentzero/venv/bin/python -m pip install --no-index --no-deps --force-reinstall \
  "$release/security_analyzer_v1_backend-2.0.0.dev0-py3-none-any.whl"
systemctl restart currentzero-api
for attempt in 1 2 3 4 5; do
  if curl --fail --silent http://127.0.0.1:8000/api/v1/health; then break; fi
  sleep 1
done
curl --fail --silent http://127.0.0.1:8000/api/v1/health
mv /srv/currentzero/web /srv/currentzero/web-before-lookalikes-20261019
mv /srv/currentzero/web-lookalikes-20261019 /srv/currentzero/web
systemctl is-active currentzero-api caddy currentzero-ocr.socket
# No credentials, environment, firewall, accounts, or OCR configuration changed.
