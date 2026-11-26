#!/usr/bin/env bash
# Small game-content/UI release; keep both replaced artifacts recoverable.
set -euo pipefail
release=/home/ubuntu/currentzero-url-puzzles-20261024
package=/opt/currentzero/venv/lib/python3.12/site-packages/security_analyzer_v1
snapshot="$package/education/studio/games.v1.snapshot.json"
backup=/opt/currentzero/games-before-url-puzzles-20261024.json
test -f "$release/web.tar.gz"
test -f "$release/games.v1.snapshot.json"
test -f "$snapshot"
test ! -e "$backup"
test -d /srv/currentzero/web
test ! -e /srv/currentzero/web-before-url-puzzles-20261024
test ! -e /srv/currentzero/web-url-puzzles-20261024
/opt/currentzero/venv/bin/python -c 'import json; from pathlib import Path; from security_analyzer_v1.education.studio.game_catalog import load_learning_game_catalog; s=load_learning_game_catalog(json.loads(Path("/home/ubuntu/currentzero-url-puzzles-20261024/games.v1.snapshot.json").read_text())).snapshot; assert s.catalog_digest == "b84f7daa3a179ee91ce7c84371bc1cab73dca8a0f78599f64b99ff3b4917db40"; print("Catalog validation PASS")'
mkdir /srv/currentzero/web-url-puzzles-20261024
tar -xzf "$release/web.tar.gz" -C /srv/currentzero/web-url-puzzles-20261024
test -f /srv/currentzero/web-url-puzzles-20261024/index.html
test -f /srv/currentzero/web-url-puzzles-20261024/main.dart.js
cmp "$release/games.v1.snapshot.json" /srv/currentzero/web-url-puzzles-20261024/assets/assets/learning/v2/games.v1.snapshot.json
chown -R root:root /srv/currentzero/web-url-puzzles-20261024
cp -p "$snapshot" "$backup"
install -o root -g root -m 644 "$release/games.v1.snapshot.json" "$snapshot"
systemctl restart currentzero-api
healthy=false
for attempt in 1 2 3 4 5; do
  if curl --fail --silent http://127.0.0.1:8000/api/v1/health; then healthy=true; break; fi
  sleep 1
done
if [ "$healthy" != true ]; then
  cp -p "$backup" "$snapshot"
  systemctl restart currentzero-api
  echo 'API check failed; previous catalog restored, website unchanged.'
  exit 1
fi
mv /srv/currentzero/web /srv/currentzero/web-before-url-puzzles-20261024
mv /srv/currentzero/web-url-puzzles-20261024 /srv/currentzero/web
systemctl is-active currentzero-api caddy
sha256sum /srv/currentzero/web/main.dart.js "$snapshot"
# No detector logic, credentials, accounts, or privacy settings changed.
