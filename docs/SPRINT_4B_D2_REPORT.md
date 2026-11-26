# Sprint 4B-D2 — Official Camera / Backend-Authoritative QR Capture Spike

Date: 2026-08-16

Starting commit: `d643a1c43433f58ac6c528986993cbeac746f784`

Scope: isolated feasibility work only; no product dependency or Analyze-page integration

## Decision

**CAMERA_BACKEND_QR_CANDIDATE_FAIL**

Physical-device status: **PHYSICAL_DEVICE_GATE_PENDING**

This is a strict acceptance-gate failure, not a finding that the architecture is
impossible. The in-memory image-stream design compiles, its state/privacy gates
are tested, the unchanged backend contract is compatible, and its dependency
cost is modest. However, the mandatory physical Android checks could not run.
The ordinary `takePicture()` path also fails the required frame lifecycle because
the Android implementation creates a cache JPEG without guaranteed cleanup.
The candidate is therefore not approved for permanent adoption.

No full Sprint 4B implementation may proceed from this report without a new
approval and a physical-device closure plan.

## 1. Exact camera package/version

- Flutter: `3.44.8`; Dart: `3.12.2`.
- `camera`: `0.12.0+2`, published by verified publisher `flutter.dev` on
  [pub.dev](https://pub.dev/packages/camera), BSD-3-Clause.
- Pub package SHA-256 from the resolved lock:
  `558230d6ce6ccea856b32d390db7e7b557adf4d9320aa614481bd3f2f608953f`.
- Android implementation: `camera_android_camerax 0.7.4+5`, Pub package
  SHA-256
  `6d8dd23f8ad52c36ae3da7417a59b3c3faa3d1e1b83c983a04ca8383f001233c`,
  BSD-3-Clause.
- Flutter SDK constraint: `>=3.38.0`; Dart SDK constraint: `^3.10.0`.
- The repository's product `pubspec.yaml` and `pubspec.lock` are unchanged.
  The dependency exists only in a controlled temporary candidate copy.

## 2. Permission and native dependency graph

Declared Android runtime graph in the exact implementation package:

```text
camera 0.12.0+2
└─ camera_android_camerax 0.7.4+5
   ├─ androidx.camera:camera-core:1.6.1
   ├─ androidx.camera:camera-camera2:1.6.1
   ├─ androidx.camera:camera-lifecycle:1.6.1
   ├─ androidx.camera:camera-video:1.6.1
   └─ com.google.guava:guava:33.5.0-android
```

The plugin declares `CAMERA`, `RECORD_AUDIO`, and legacy
`WRITE_EXTERNAL_STORAGE` by default. The still-image-only candidate explicitly
removes audio, storage/media, and location permissions at manifest merge time.
Direct inspection of the built candidate APK found:

- `android.permission.CAMERA`;
- existing `android.permission.INTERNET`, required for backend submission;
- non-sensitive `android.permission.ACCESS_NETWORK_STATE`;
- the app's dynamic receiver permission.

It did **not** contain microphone, storage/media, or location permissions.
Minimum SDK remains 24; target/compile SDK is 36. CameraX itself declares a
library minimum of 23, so it does not raise the existing app minimum.

The only added native library names were, for arm64-v8a, armeabi-v7a, and
x86_64:

- `libimage_processing_util_jni.so`;
- `libsurface_util_jni.so`.

## 3. Capture representation and lifecycle

The isolated prototype uses this boundary:

```text
rear CameraX preview
→ explicit Scan QR
→ first bounded NV21 image-stream frame
→ owned in-memory byte copy
→ deterministic NV21-to-RGBA conversion
→ right-angle orientation normalization
→ in-memory PNG encoding
→ local byte/dimension checks
→ existing JSON/base64 QR gateway
→ unchanged /api/v1/analyses/qr
→ backend-authoritative ZXing-C++ decode
```

It does not decode QR content locally and does not trust a client QR string.
The stream is started only for an explicit scan and stopped after the first
accepted frame. Raw input is bounded to 4,194,304 pixels and 12 MiB. Encoded
PNG/JPEG input is bounded to 8 MiB, 8,192 pixels per axis, and 20,000,000
pixels before submission.

Captured raw buffers, RGBA buffers, and encoded submission bytes are overwritten
after use where Dart provides mutable ownership. No frame or payload logging call
exists in the spike.

Physical Android execution of the NV21 layout, orientation formula, encoding
latency, and backend decode remains unverified.

## 4. Temporary-file findings

The official Android `takePicture()` implementation is not acceptable under the
approved privacy lifecycle:

- location: the app's Android `context.getCacheDir()`;
- representation: `File.createTempFile("CAP", ".jpg", cacheDir)`;
- duration: unbounded by the plugin after success or error;
- cleanup guarantee: none in `ImageCaptureProxyApi`; the success callback returns
  the path and the error callback does not remove the created file;
- byte-only still API: none in `takePicture()`.

The candidate therefore never calls `takePicture()`. `startImageStream()` is the
available byte-only route and returns raw planes without creating a plugin capture
file. That alternative is statically feasible and compiles, but its real Android
privacy lifecycle has not been observed on a physical device.

The existing gallery-upload fallback remains separate from camera capture and is
not changed by this spike. The camera image is not inserted into the gallery.

## 5. Network and telemetry result

- The dependency/build inspection found no ML Kit, QR SDK, model artifact,
  runtime model downloader, analytics SDK, or telemetry SDK.
- Static searches of the exact camera Android runtime source found no HTTP,
  socket, Firebase, analytics, telemetry, or model-download API references.
- Package resolution and APK builds were completed from local caches; no runtime
  model is needed.
- OSV batch queries on 2026-08-16 reported zero known vulnerabilities for the
  exact `camera`, `camera_android_camerax`, CameraX 1.6.1 modules, and Guava
  33.5.0-android versions.
- A physical-device capture with outbound network blocked could not run. The
  candidate uses network only after capture through the existing backend gateway,
  so runtime no-network behavior is **pending**, not passed.

## 6. Backend QR compatibility

The prototype calls the existing `HttpQrAnalysisGateway` and unchanged
`/api/v1/analyses/qr` JSON/base64 contract. No detector, result schema, QR
decoder, URL subanalysis, or evidence semantics changed.

Focused existing tests passed:

- 34 backend QR decoder/service/safe-frame-equivalence tests;
- 2 Flutter QR/message gateway contract tests;
- 8 isolated permission/lifecycle/one-in-flight/privacy-boundary tests.

The existing safe authored PNG/JPEG equivalence test confirms that alternate
image encodings preserve the authoritative result. It is source-side evidence
only and does not substitute for camera-captured evidence.

## 7. Camera/upload equivalence

Not measurable without a physical camera. Existing upload and safe transformed
fixture equivalence remains green, but no camera-captured artifact was produced.
Classification, Risk, Confidence, evidence, analyzer versions, URL subanalysis,
and Results 2.0 equivalence therefore remain **pending**.

## 8. Lifecycle behavior

Automated isolated tests passed for:

- permission not requested before an explicit Open camera action;
- granted, denied, permanently denied/restricted, and initialization-failure
  state handling;
- close while idle and close while a request is in flight;
- background disposal and explicit reopen after resume;
- repeated open/close cycles;
- capture/upload failure;
- rejection and clearing of invalid or temp-file-backed frames.

Android's implementation exposes ordinary denial but may not distinguish
"permanently denied" with the same error code on every OS/device. That UI state
requires physical confirmation.

## 9. One request in flight

Passed in automated tests. Scan is disabled during capture/upload, repeated
activation returns without a second camera capture or backend request, stale
results are ignored after close/background, and owned encoded bytes are cleared
after success, failure, close, or cancellation.

## 10. APK size delta

| Build | Bytes | SHA-256 |
|---|---:|---|
| Baseline debug APK | 156,879,148 | `8926ca2500339f55fac79275a60a26a743806e7b31a23d1b41590f614e908e50` |
| Camera candidate debug APK | 159,581,218 | `70234dcb4d6f2277ccf96c1bfa9aaa451124608272d9d57ea40b5c5e4bd29b40` |

Delta: 2,702,070 bytes (2.576895 MiB, 1.722390%).

## 11. Build and signing result

- Baseline and candidate clean debug APK builds completed.
- Both APKs verify with APK Signature Scheme v2.
- Both are debug-signed by the same local Android Debug certificate.
- Neither uses v1, v3, v3.1, v4, or SourceStamp signing; that is expected for
  this debug-only feasibility artifact.
- Candidate static analysis: no issues.
- Candidate isolated tests: 8/8 pass.

## 12. Physical-device status

**PHYSICAL_DEVICE_GATE_PENDING**

`adb devices -l` returned no Android device. Flutter listed only Windows,
Chrome, and Edge. No emulator was started because the gate requires a physical
device. No physical result was simulated or inferred.

## 13. Manual Scan UX assessment

The minimal candidate UI contains a rear-camera preview, visible square scan
guide, explicit **Scan QR**, **Close**, and **Use image upload instead** controls.
It compiles and its state behavior is automated-testable.

Usability and backend decode reliability for a QR occupying a large, medium, or
small practical portion of the frame, perspective, rotation, and indoor lighting
are all **pending**. Orientation correctness and processing latency are also
pending. It is therefore unknown whether automatic local candidate detection is
necessary.

## 14. Final classification

**CAMERA_BACKEND_QR_CANDIDATE_FAIL**

The classification cannot be `CAMERA_BACKEND_QR_CANDIDATE_PASS` without the
mandatory physical Android capture/decode/lifecycle/equivalence checks. It also
cannot be `CAMERA_CAPTURE_PASS_AUTO_DETECTION_NEEDED`, because capture and Scan
usability have not been physically demonstrated.

## 15. Blockers

1. No physical Android device was available.
2. Physical NV21 representation, orientation normalization, latency, and memory
   behavior are unverified.
3. Physical backend decode success and upload/result equivalence are unverified.
4. Real permission denial/permanent-denial behavior is unverified.
5. Scan-guide usability across size, perspective, rotation, and lighting is
   unverified.
6. Runtime outbound-network-disabled observation is unverified.
7. The official `takePicture()` path has an unacceptable cache-file lifecycle;
   only the image-stream alternative may be considered in a future approved
   closure spike.

## Verification commands and outcomes

- `flutter test test/camera_capture_gate_test.dart`: 8 passed.
- `flutter analyze --no-pub ...`: no issues.
- focused backend QR pytest run with `--no-cov`: 34 passed, one existing
  Starlette/httpx deprecation warning.
- focused Flutter QR API test with `--no-pub`: 2 passed.
- The first focused pytest invocation executed all 34 tests successfully but
  exited nonzero because repository-wide `--cov-fail-under=95` was applied to a
  deliberately partial suite (56.38% of the whole backend). It was rerun with
  `--no-cov`; this was not a test failure or threshold change.
- clean baseline and candidate `flutter build apk --debug --no-pub`: passed.
- `aapt dump permissions`/`badging`: permission and SDK findings above.
- `apksigner verify --verbose --print-certs`: v2 verification passed for both.
- OSV query batch: zero known findings for all exact queried runtime packages.
- `adb devices -l`/`flutter devices --device-timeout 5`: no physical Android
  device.

## Scope and retention

- No package was added to the product.
- No product source, API, detector, QR decoder, policy, or result behavior was
  changed.
- Sprint 3 B1, empirical artifacts, Role-B, private databases, and research code
  were not accessed or modified.
- APKs and dependency copies existed only in controlled temporary spike
  directories and were deleted after the recorded measurements.
