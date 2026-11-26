# Flutter Frontend

The Sprint 1 frontend supports Flutter Web and Android source. It calls the real
local FastAPI endpoint and renders an explicitly labeled development fixture
result.

The temporary display identity is centralized in
`lib/core/config/product_identity.dart`. Platform manifest titles mirror that
value and are included in the rename checklist in `docs/SETUP.md`.

Run from this directory:

```powershell
flutter pub get
flutter analyze
flutter test
flutter run -d chrome --web-hostname=127.0.0.1 --web-port=7357 `
  --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

Use the same hostname for the Web page and API. Mixing `localhost` with
`127.0.0.1` prevents the browser from sending the host-only session cookie.

Android emulator development uses
`--dart-define=API_BASE_URL=http://10.0.2.2:8000`. Cleartext HTTP is allowed only
in the generated debug Android manifest; production must use HTTPS.
