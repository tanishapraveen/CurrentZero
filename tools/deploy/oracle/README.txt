CurrentZero Oracle competition guest deployment
==============================================

Approved scope: public guest detectors, lessons, games and the approved ILOVEYOU
History Lab. Accounts and account-backed saved history/progress stay disabled.
No real email adapter is configured. External AI, empirical prediction and active
destination inspection remain disabled. The historical V1 production gate is
unchanged; APP_ENVIRONMENT=competition is a separately validated guest profile.

The free hostname selected for this instance is:
currentzero.144-24-18-73.sslip.io
It uses third-party wildcard DNS, not a user-owned registered domain.

Host preparation
- Ubuntu 24.04 ARM64; existing user-authorized SSH authentication remains local.
- Run prepare-host.sh as root on a fresh approved host.
- Install the backend wheel using backend/requirements.lock constraints and
  backend/pyproject.toml's pinned build requirement in /opt/currentzero/venv.
- Build backend/ocr_runtime/Dockerfile for linux/arm64 with its unchanged pinned
  source inputs. Record the actual immutable image ID; never use an unpinned tag
  in the API's configuration. Historical private-review image labels are not
  evidence of public qualification; the competition smoke tests are separate.
- Copy the deployment files to /opt/currentzero/deployment, root owned.
- Run configure-host.py with --host and --ocr-digest. It generates only a new
  purpose-specific rate-limit key on the server. It does not print the key.
- API listens only on 127.0.0.1:8000 as the unprivileged currentzero account.
- API cannot use the Docker socket. A root-owned systemd Unix socket accepts
  only the existing bounded PGM protocol and runs the fixed, no-network,
  non-root, read-only, resource-capped OCR image. No user-controlled command,
  image, mount, network option, or executable path is accepted.

Frontend
Build with API_BASE_URL=https://<approved host>, ENABLE_ACCOUNT_SYSTEM=false,
ENABLE_V2_LEARNING_STUDIO=true, ENABLE_INVESTIGATOR_V2=true and
ENABLE_SCREENSHOT_ANALYSIS=false. Include --no-web-resources-cdn.
Screenshots are temporarily hidden at the owner's request (2026-10-19).
Keep the implementation intact. Old screenshot links show the detector menu;
the existing backend configuration is unchanged by this UI-only pause.
Use a separate build/web-competition output; do not overwrite local review.
Deploy only the compiled static build into /srv/currentzero/web, root owned.

Verification and publication
- Run smoke_guest.py against 127.0.0.1:8000. It uses synthetic inputs only and
  checks actual OCR plus detector/education/game routes and ownership denial.
- Keep database/API/Docker ports closed to the internet. This guest release
  installs no database and transfers no local accounts or private research data.
- Add ONLY TCP 80 and TCP 443 ingress to the attached OCI public-subnet security
  list: source 0.0.0.0/0, source port All, stateful (Stateless unchecked).
- Preserve existing Oracle host firewall rules; allow TCP 80/443 before REJECT
  and save with netfilter-persistent. Do not flush the rules.
- Start Caddy only after OCI networking is ready. Caddy handles HTTPS and
  automatic renewal. API access logs and Caddy access logs remain off; the API's
  structured logs omit request bodies, query strings and raw submitted inputs.
- Verify externally: HTTP redirects to HTTPS, trusted certificate, all five
  detector browser flows, Investigator/quiz interactions, lessons/games, and
  History Lab video/captions. Verify private ports remain unreachable.
- Stop at the first broken boundary. Local API PASS is not public launch PASS.

Current checkpoint (2026-10-18)
PUBLIC_GUEST_READY_FOR_OWNER_REVIEW. The owner confirmed the OCI ingress rules.
Caddy is running, HTTP redirects to HTTPS, the certificate validates, and the
public health endpoint returns 200. All 21 synthetic API smoke checks pass
through the public hostname. External-browser checks passed all five detectors,
Investigator, knowledge check, recommended lesson navigation, representative
interaction in each of the three games, and film playback with matching captions.
This is a scoped launch smoke, not a new full-content or cross-device acceptance.
API/Docker/database/admin ports were not reachable externally. The approved
CORS origin is accepted, an unrelated origin is not, and the bounded health-only
rate-limit probe returned 429 with Retry-After and no-store. The film serves MP4
with byte-range support. No test OCR containers remain running.

Public URL: https://currentzero.144-24-18-73.sslip.io/
Next: owner tests this link on an independent device/network and accepts launch.
Keep the Oracle instance running; the owner's PC and local Docker are not needed.
Caddy, API and OCR socket intentionally remain running. Accounts remain disabled.
The earlier TCP/ACME timeout checkpoint is preserved in the deployment JSON.

Privacy and cleanup
Do not copy .env, SSH private keys, local account databases, development SMTP
mailboxes, research artifacts, or user uploads into deployment archives.
Temporary release archives are ignored local build artifacts. No uploaded
screenshots, decoded QR payloads, or submitted messages are written by the
smoke script. Rate-limit identifiers are HMAC-derived and kept only in bounded
memory. The server-generated admission key stays in /etc/currentzero/app.env
with root:currentzero 0640 permissions. Never cat that file into tool output.

Future accounts require a separate, verified real email integration and activation.
