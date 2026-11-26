# V2 Sprint 4B-D Live QR Dependency and Frame-Capture Spike

Date: 2026-08-15

Starting commit: `7abe09fd48f1d7adcd3a3b983eb883ad36f480d9`

Final decision: **STOP / DO NOT ADOPT mobile_scanner permanently for Sprint
4B in this configuration.**

`mobile_scanner` 7.4.0 compiles with QR-only detection and exposes an in-memory,
orientation-corrected JPEG frame that can be bounded for the existing backend
contract. Its bundled model is present in the APK and requires no model
download. However, the bundled Google ML Kit graph adds Google Data Transport,
`ACCESS_NETWORK_STATE`, and documented diagnostics/usage-metrics transmission.
That conflicts with the approved “only CAMERA added” and “no telemetry” gates.
No physical Android device was available to resolve the remaining capture,
offline-runtime, lifecycle, and equivalence gates.

Status: **PHYSICAL_DEVICE_GATE_PENDING**.

This spike did not add `mobile_scanner` to `frontend/pubspec.yaml`, did not add a
camera route or UI, did not enable the Web scanner, and did not change backend
or detector semantics. All dependency/build work occurred in a disposable copy.

## Exact dependency result

The disposable Flutter project resolved:

- `mobile_scanner==7.4.0` from pub.dev;
- hosted archive SHA-256
  `ce3f059ebd6dbfab7292bba0e893e354b46730636820d3c9ef69005ce2d55bce`;
- declared Dart dependencies: `collection`, Flutter, `flutter_web_plugins`,
  `meta`, `plugin_platform_interface`, and `web`;
- no newly resolved hosted Dart package other than `mobile_scanner`, because
  those declared transitives were already present in the application graph.

The Android runtime graph introduced these principal exact artifacts:

| Component | Resolved version |
|---|---:|
| `com.google.mlkit:barcode-scanning` | 17.3.0 |
| `com.google.android.gms:play-services-mlkit-barcode-scanning` | 18.3.1 |
| `com.google.mlkit:barcode-scanning-common` | 17.0.0 |
| `com.google.mlkit:vision-common` | 17.3.0 |
| `com.google.mlkit:vision-interfaces` | 16.3.0 |
| `com.google.mlkit:common` | 18.11.0 |
| `com.google.android.gms:play-services-basement` | 18.4.0 |
| `com.google.android.gms:play-services-base` | 18.5.0 |
| `com.google.android.gms:play-services-tasks` | 18.2.0 |
| `com.google.android.datatransport:transport-api` | 2.2.1 |
| `com.google.android.datatransport:transport-backend-cct` | 2.3.3 |
| `com.google.android.datatransport:transport-runtime` | 2.2.6 |
| `com.google.firebase:firebase-components` | 16.1.0 |
| `com.google.firebase:firebase-annotations` | 16.0.0 |
| `com.google.firebase:firebase-encoders` | 16.1.0 |
| `com.google.firebase:firebase-encoders-json` | 17.1.0 |
| `androidx.camera:camera-core` | 1.6.1 |
| `androidx.camera:camera-lifecycle` | 1.6.1 |
| `androidx.camera:camera-camera2` | 1.6.1 |
| `androidx.camera:camera-camera2-pipe` | 1.6.1 |
| `androidx.camera.featurecombinationquery:featurecombinationquery` | 1.6.1 |
| `com.google.dagger:dagger` | 2.59 |
| `org.jetbrains.kotlinx:kotlinx-coroutines-android` | 1.11.0 |
| `org.jetbrains.kotlinx:kotlinx-coroutines-core` / `core-jvm` / BOM | 1.11.0 |
| `com.google.guava:guava` | 28.1-android |
| `com.google.guava:failureaccess` | 1.0.1 |
| `com.google.guava:listenablefuture` conflict placeholder | 9999.0-empty-to-avoid-conflict-with-guava |

The package itself is BSD-3-Clause. CameraX, Kotlin coroutines, Dagger, and the
relevant Android open-source components use permissive Apache/BSD-family terms.
Google ML Kit is additionally governed by Google's ML Kit/API terms. Those
terms state that submitted images and results remain on-device but that ML Kit
sends performance/utilization metrics and may contact Google. That is a privacy
and policy blocker for this approved gate, independent of open-source-license
compatibility.

No dedicated Dart/Gradle CycloneDX generator was installed in the approved
toolchain. A standalone SBOM was therefore not generated; the locked Pub record,
Gradle runtime graph, APK inventory, hashes, and license review form the spike
inventory. The candidate is not being adopted or shipped.

## Bundled model and runtime-download result

The package's Gradle default leaves
`dev.steenbakker.mobile_scanner.useUnbundled` false and selects
`com.google.mlkit:barcode-scanning:17.3.0`. Google documents this exact artifact
as the model-bundled option. The built APK contained all three model files:

| APK asset | Bytes | SHA-256 |
|---|---:|---|
| `barcode_ssd_mobilenet_v1_dmp25_quant.tflite` | 390,456 | `6c7b209f4256ca4521d86f83d00904ada1a6a443010698463b750d757fae15a4` |
| `oned_feature_extractor_mobile.tflite` | 276,552 | `981c89dcca6aac10c7ff7304933747f6936292b6395d02ee944e6fbc73b3c92b` |
| `oned_auto_regressor_mobile.tflite` | 213,880 | `8e07cd3b38da1ded3c07d6c81d06990cbdfa284c214557b94e106372e0497442` |

Combined bundled-model assets: **880,888 bytes**. The APK had no
`com.google.mlkit.vision.DEPENDENCIES=barcode` install/download declaration.
An offline Gradle reassembly succeeded, confirming that the build is
self-contained after dependency resolution.

This proves no barcode-model download is required. It does **not** prove a
network-silent runtime: official ML Kit documentation says the SDK sends usage
and diagnostic metrics, and the APK includes Google Data Transport. A physical
offline scan was unavailable. The broader no-runtime-network gate therefore
fails even though the model itself is bundled.

## Permission and privacy result

Controlled baseline permissions:

- application dynamic-receiver signature permission;
- `android.permission.INTERNET` (already required for the existing API).

After adding the scanner:

- the two baseline permissions remained;
- `android.permission.CAMERA` was added by `mobile_scanner`;
- `android.permission.ACCESS_NETWORK_STATE` was added by
  `com.google.android.datatransport:transport-backend-cct:2.3.3`.

No microphone, storage, media, or location permission was added. Nevertheless,
`ACCESS_NETWORK_STATE`, Google Data Transport services, and documented ML Kit
metrics are unrelated to the core camera permission and conflict with this
spike's privacy gate. Merely removing the manifest permission would not prove
that metrics are disabled, especially because the app legitimately already has
Internet permission for its own backend.

Source inspection found no file/gallery write in the Android return-image path.
The image stays in memory, and the isolated adapter logs neither frame nor QR
candidate. Google states that image and decoded result processing are on-device;
the privacy blocker concerns SDK metrics/device/application information, not QR
image upload to Google.

## Returned-frame proof and limits

Android source for 7.4.0 shows that `returnImage: true`:

1. converts the CameraX `ImageProxy` to a bitmap;
2. rotates it by the camera sensor rotation;
3. JPEG-encodes the complete rotated input at quality 80 in a
   `ByteArrayOutputStream`;
4. reports the rotated bitmap width and height;
5. sends the byte array over the platform channel as
   `BarcodeCapture.image`;
6. recycles temporary bitmaps and closes the `ImageProxy`.

The compile-tested probe configures manual start, back camera, requested
1280 x 720 resolution, QR-only formats, `DetectionSpeed.noDuplicates`, and
`returnImage: true`. The actual device may choose a nearby resolution.

The isolated frame gate makes a defensive byte copy and accepts only a JPEG
signature satisfying the unchanged backend QR limits:

- at most 5 MiB encoded bytes;
- at most 4,096 px on either axis;
- at most 16,000,000 pixels;
- filename `live-qr-capture.jpg`;
- media type `image/jpeg`.

It never submits the client-decoded value. The value is used transiently only
to create a process-local duplicate fingerprint. The backend would receive the
JPEG and remain the authoritative decoder/classifier.

Known copies are: CameraX image to bitmap, optional rotated bitmap, bitmap to
native JPEG byte array, platform-channel `Uint8List`, the probe's defensive
copy, and the existing gateway's Base64 representation. The package does not
keep a frame history; user code and the event stream can retain a capture while
references remain. Actual peak memory, encoded size, orientation on varied
devices, repeated-scan reliability, and post-disposal native retention require
physical-device instrumentation.

## Backend compatibility and equivalence

A safe source-side check re-encoded the committed `example.com` QR fixture as
JPEG quality 80, then ran both the original PNG and JPEG through the unchanged
backend QR service. After excluding request-specific UUIDs/timestamps, both
produced identical:

- QR content classification;
- evidence and recommended action;
- detector/analyzer versions;
- URL subanalysis;
- Risk and Confidence.

This proves format/contract compatibility, not capture equivalence. No actual
phone frame exists, so the required file-versus-captured-frame and derived
Results 2.0 comparisons are still **PHYSICAL_DEVICE_GATE_PENDING**.

## Duplicate, lifecycle, and disposal proof

Nine isolated Flutter tests passed. They cover:

- permission not requested, granted, denied, and modeled permanent denial;
- camera unavailable and busy states;
- manual activation only;
- one accepted frame/backend submission at a time;
- immediate duplicate suppression without persistence;
- rejection and zeroing of ignored frames;
- clearing candidate fingerprint and frame bytes on pause, background,
  navigation, result, cancellation, and disposal;
- no silent camera restart after resume;
- QR-only/manual-start/return-image controller configuration;
- missing-frame and non-QR failure behavior.

`MobileScannerController` exposes asynchronous `start`, `stop`, `pause`, and
`dispose` operations, so the required lifecycle is implementable. The package
authorization enum has only undetermined/authorized/denied; a final Android UI
would need a separately tested way to distinguish a permanently denied state.
Camera-busy behavior, repeated open/close, background cleanup, and actual native
resource release were not physically exercised.

## APK impact and build/signing result

Controlled clean builds from the same disposable source copy measured:

- no-scanner debug APK: **156,879,140 bytes**, SHA-256
  `538a3198e90d08cd2dc9e222d77f6ec7a6879b6d7022fb8006108ccf6e7070c3`;
- bundled-scanner debug APK: **175,522,621 bytes**, SHA-256
  `1218c9b56ed5f6d009adb4c39187bc09a0f2f5543523ecce2f1a6b0b3191956f`;
- exact delta: **+18,643,481 bytes** (+11.88%).

The native-library portion grew by 14,220,100 uncompressed bytes. New libraries
for each packaged ABI were `libbarhopper_v3.so`,
`libimage_processing_util_jni.so`, and `libsurface_util_jni.so`; the model assets
added 880,888 bytes, with remaining impact in DEX/resources/packaging.

The application minimum SDK remained Android 24 and target SDK remained 36;
the package's own minimum is Android 23. The first clean scanner build passed in
619.1 seconds, and an offline reassembly passed in 78 seconds. Flutter 3.44.8
warned that `mobile_scanner` still applies the Kotlin Gradle plugin compatibility
path and will require future built-in-Kotlin migration.

Android build-tools 36.0.0 verified the after APK with APK Signature Scheme v2,
one RSA-2048 Android Debug signer. No release-signing claim is made.

## Integrity, advisories, and Web boundary

- Pub archive digest was locked and recorded.
- Gradle resolved the approved bundled artifact and exact native graph.
- An OSV query on 2026-08-15 reported zero known advisories for
  `mobile_scanner` 7.4.0 and the exact principal ML Kit, CameraX, coroutines, and
  Data Transport artifacts listed above.
- The package is BSD-3-Clause; dependency notices appeared in the APK.
- The disposable Android build contained no ZXing WASM, jsDelivr, or unpkg
  scanner asset.
- The application Web build and existing upload flow were not changed.
- No analytics or telemetry was intentionally added by project code; the
  dependency's own documented metrics behavior is why adoption is rejected.

## Decision and genuine blockers

`mobile_scanner` 7.4.0 is **not recommended or approved for permanent Sprint 4B
adoption** under the frozen gate.

Genuine blockers:

1. bundled ML Kit documents diagnostics/usage-metrics transmission and may
   contact Google;
2. Google Data Transport adds `ACCESS_NETWORK_STATE` and background transport
   components, so CAMERA is not the only added platform permission;
3. no physical Android 24+ device was available for network-blocked scanning,
   returned-frame reliability/size/memory, orientation, lifecycle, disposal,
   repeated open/close, or true backend capture equivalence;
4. permanent denial and camera-busy behavior were modeled but not proven on a
   device;
5. the package emits a forward-compatibility warning for Kotlin/AGP migration;
6. the controlled APK increase is 18,643,481 bytes and requires explicit
   product acceptance if a privacy-compliant candidate is later found.

Per the approved stop conditions, no replacement camera/scanner package was
installed, and no final Live QR feature work began.
