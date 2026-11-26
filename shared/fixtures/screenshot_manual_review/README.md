# Screenshot analyzer manual-review pack

These synthetic PNG files contain no real personal data and do not point to a
live suspicious destination. Upload them one at a time through **Analyze a
screenshot**.

| File | What it exercises | What to check |
| --- | --- | --- |
| `01_benign_message.png` | Clear, calm message with no requested login, code, or payment | The result should explain the observed reassuring context without calling the screenshot simply “Safe.” |
| `02_credential_pressure.png` | Urgency, secrecy, password and verification-code requests, plus an `@`-deception URL using reserved test addresses | Suspicious evidence should be specific and the URL must remain non-clickable. |
| `03_qr_plus_calm_text.png` | A readable QR code surrounded by calm text | The QR should decode through the shared URL analyzer; the QR resolves only to `example.com`. |
| `04_blurry_insufficient_evidence.png` | Intentionally unreadable, low-evidence image | The app should explain that evidence is insufficient and must not fabricate risk or confidence. |
| `05_non_english_with_safe_domain.png` | French text with an independently detectable `example.com` domain | Language uncertainty should be disclosed while independently observed domain evidence is preserved. |
| `06_qr_with_unusable_text.png` | Readable `example.com` QR with deliberately blurred surrounding text | QR evidence should survive even when OCR is unavailable or only partial. |

Also check that the selected image preview disappears after **Remove**, after
analysis completes, and after navigating away and back. Exact risk labels may
depend on the configured development predictor; judge the evidence and
limitations as well as the label.
