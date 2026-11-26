#!/usr/bin/env bash
# Backend-only explanation update. Keep the previous installed package recoverable.
set -euo pipefail
release=/home/ubuntu/currentzero-anatomy-20261019
test -f "$release/security_analyzer_v1_backend-2.0.0.dev0-py3-none-any.whl"
test -d /opt/currentzero/venv/lib/python3.12/site-packages/security_analyzer_v1
test ! -e /opt/currentzero/backend-before-anatomy-20261019.tar.gz
tar -czf /opt/currentzero/backend-before-anatomy-20261019.tar.gz \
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
systemctl is-active currentzero-api caddy
# No web build, credentials, environment, firewall, or OCR settings changed.
