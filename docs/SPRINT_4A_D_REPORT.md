# V2 Sprint 4A-D OCR Dependency and Isolation Spike

Date: 2026-08-15

Starting commit: `7abe09fd48f1d7adcd3a3b983eb883ad36f480d9`

Final decision: **STOP / DO NOT ADOPT RapidOCR permanently for Sprint 4A in
this configuration.**

RapidOCR 3.9.2 with ONNX Runtime 1.28.0 ran successfully on Windows and
provided strong text extraction on the small authored set. It was also usable
behind a bounded, replaceable, environment-minimized process boundary.
However, its measured latency and near-bound memory usage are clearly outside
the approved provisional targets. Model-weight redistribution documentation
also needs a more explicit license/notice determination before bundling.

This spike is isolated research infrastructure. It is not imported by the
application, exposes no API route, persists no submitted image or transcript,
and changes no detector or result behavior.

## Environment and exact dependency graph

- OS: Windows 11 x86-64, build `10.0.26200.9168`.
- Python: CPython `3.12.13`, MSC v.1944, 64-bit AMD64.
- OCR: `rapidocr==3.9.2`.
- inference runtime: `onnxruntime==1.28.0`.
- exact hashed lock: [`requirements.lock`](../spikes/sprint_4a_ocr/requirements.lock).

The resolved graph was:

| Package | Version |
|---|---:|
| antlr4-python3-runtime | 4.9.3 |
| certifi | 2026.7.22 |
| charset-normalizer | 3.5.1 |
| colorama | 0.4.6 |
| colorlog | 6.12.0 |
| flatbuffers | 25.12.19 |
| idna | 3.18 |
| numpy | 2.5.2 |
| omegaconf | 2.3.1 |
| onnxruntime | 1.28.0 |
| opencv-python | 5.0.0.93 |
| packaging | 26.3 |
| pillow | 12.3.0 |
| protobuf | 7.35.1 |
| pyclipper | 1.4.0 |
| PyYAML | 6.0.3 |
| rapidocr | 3.9.2 |
| requests | 2.34.2 |
| shapely | 2.1.2 |
| six | 1.17.0 |
| tqdm | 4.70.0 |
| urllib3 | 2.7.0 |

`pip==26.2.1` was present as environment tooling and is not a RapidOCR
runtime dependency. `pip check` reported no broken requirements. The isolated
environment occupied 294,465,693 bytes; its `site-packages` directory occupied
292,849,811 bytes. Major installed footprints included OpenCV/cv2 117,861,380
bytes, ONNX Runtime 44,573,870 bytes, RapidOCR 33,072,223 bytes, NumPy
32,367,253 bytes, and Pillow 16,025,027 bytes. This is an isolated-environment
measurement, not a production image-size forecast.

Native-code exposure includes ONNX Runtime, OpenCV, NumPy, Pillow, Shapely/GEOS,
pyclipper, protobuf's native extension, and PyYAML's native extension.

## Governed OCR artifacts

RapidOCR's wheel contained all three required ONNX files. Installation fetched
the Python wheel; it did not fetch a separate model artifact. The configured
engine discovered no other ONNX file.

| Filename | Purpose | Bytes | SHA-256 |
|---|---|---:|---|
| `ch_ppocr_mobile_v2.0_cls_mobile.onnx` | text-orientation classifier | 585,532 | `e47acedf663230f8863ff1ab0e64dd2d82b838fceb5957146dab185a89d6215c` |
| `PP-OCRv6_det_small.onnx` | PP-OCRv6 small text detector | 9,929,594 | `090f04abcd9d9a7498bc4ebf677e4cb9bdce1fe4197ddb7e529f1ef44e1ff94f` |
| `PP-OCRv6_rec_small.onnx` | PP-OCRv6 small Latin-capable recognizer and embedded character metadata | 21,234,383 | `6f327246b50388f3c176ae304bd95767ea6dc0c9ae92153ef8cbe210b3c14884` |

Combined model bytes: **31,749,509**.

The ONNX metadata identifies PaddlePaddle/PIR producers. RapidOCR's packaged
`default_models.yaml` maps the files to RapidAI's ModelScope `v3.9.2` release;
the publisher lineage is Baidu/PaddlePaddle PP-OCR, repackaged by RapidAI.
RapidOCR and the PaddleOCR upstream project declare Apache-2.0. The RapidOCR
wheel metadata declares Apache-2.0, but the installed wheel does not provide a
model-specific license/NOTICE file that unambiguously documents redistribution
of each weight. Permanent packaging therefore needs that notice/provenance gap
resolved; this spike does not redistribute the weights.

## Installation, offline, and network behavior

- The approved wheels installed on CPython 3.12/Windows x86-64.
- First import, first engine initialization, first inference, repeated
  inference, and replacement-worker inference made **zero observed DNS, socket,
  HTTP, HTTPS, telemetry, update-check, or asset-download attempts**.
- Every worker installed a socket/DNS deny guard before importing RapidOCR and
  completed OCR successfully with that guard active.
- A host-level Windows Firewall rule could not be created because the current
  process lacked administrator rights. No rule was created or left behind.
  Consequently, the evidence proves Python socket-level offline behavior, not
  a privileged OS-firewall denial test.
- The model files remained byte-identical to their governed hashes throughout
  initialization and inference.

No CDN, analytics, telemetry, external OCR service, or runtime model source was
added.

## Authored quality findings

The in-memory set contained 14 inert, generated cases covering clear message,
email-like, login-style, small/large text, dark/light mode, moderate JPEG
compression, 1440 x 3200 mobile layout, URLs/domains, numbers/punctuation,
QR-adjacent text, columns, and a 4096 x 4800 near-bound image.

- extraction succeeded on 14/14 cases;
- mean character accuracy was 0.962482;
- 13/14 cases had character accuracy 1.0;
- all 7 cases containing an expected URL/domain token retained that token in a
  readable form;
- confidence values were supplied per line and were generally high;
- the two-column case recognized the content but interleaved reading order,
  producing 0.474747 character accuracy against the expected sequence;
- no private screenshot, malicious destination, or active destination contact
  was used.

This is an engineering feasibility set, not a scientific OCR evaluation. It
supports Latin-script extraction feasibility only; downstream interpretation
would remain English-only and would need typed unsupported/low-confidence
outcomes.

## Resource measurements

Fresh-process setup measured approximately 1.007 seconds for import, 0.708
seconds for engine construction, and 1.716 seconds from process start to ready.
Idle working set was 138,424,320 bytes and ready-state peak was 151,044,096
bytes.

Measurements were highly variable:

- a normal screenshot measured 6.558 seconds on its first isolated inference;
- reuse of that worker for the same input measured 23.651 seconds;
- the complete authored run measured a 17.967-second median and 44.263-second
  maximum;
- the 1440 x 3200 case measured 39.850 seconds;
- the 4096 x 4800 near-bound case measured 39.406 seconds;
- the near-bound process reached 267,780,096 bytes working set and 676,126,720
  bytes peak working set.

The normal case sometimes completed within the eight-second hard deadline, but
it did not reliably meet that deadline and missed the preferred five-second
target. The large and near-bound cases missed it substantially. Near-bound peak
memory exceeded the preferred 512 MiB concurrency-one target.

## Isolation and failure behavior

The prototype uses one persistent worker and a length-prefixed in-memory image
body over anonymous process pipes. It validates encoded bytes, image signature,
decoded PNG/JPEG format, single-frame status, dimensions, and pixel count before
submission. It bounds returned text to 20,000 characters and 500 lines.

Only a small OS allowlist plus Python I/O configuration reaches the child
process. Tests proved that database, authentication/session, SMTP, LLM/API-key,
and unrelated variables are excluded. Observed workers reported no forbidden
environment keys.

A deliberate 30-second hang was terminated after 8.020 seconds. Cleanup stayed
inside the approved ten-second hard-cleanup bound, and a new worker subsequently
initialized and returned OCR output. Third-party failures are converted to a
bounded error code rather than a traceback.

This is boundary proof only. It is not a restricted service account, OS job
object, container, production worker, or API integration.

## Supply-chain findings

- SHA-256-pinned dependency lock: created.
- model byte/hash allowlist: enforced by the spike.
- package integrity: `pip check` passed.
- vulnerability audit: `pip-audit` found zero known vulnerabilities in the
  final isolated environment on 2026-08-15.
- CycloneDX SBOM: generated successfully for the isolated environment; it is a
  disposable evidence artifact outside the repository because the dependency
  is not approved.
- license review found no prohibited package license in the resolved graph.
  Principal licenses are Apache-2.0 (RapidOCR, ONNX Runtime dependencies,
  OpenCV, flatbuffers), MIT/BSD-family licenses, Pillow's HPND-style license,
  MPL-2.0 components (certifi and part of tqdm), and Shapely/GEOS notices.
- unresolved supply-chain item: explicit model-weight redistribution notices,
  as described above.

## Limits and decision

The spike did not increase any approved limit. It evaluated:

- PNG/JPEG only;
- 8 MiB encoded;
- 8,192 px maximum axis;
- 20,000,000 total pixels;
- exactly one frame;
- 20,000 retained characters;
- 500 retained lines;
- eight-second worker deadline and ten-second total hard cleanup.

QR and URL count limits remain planning requirements for a future composite
pipeline and were not exercised by the OCR-only harness. No endpoint or custom
header was added.

No limit change is proposed for adoption because the candidate is rejected at
this gate. If a separately approved remediation spike is requested, the first
safe option is to test a lower pixel ceiling and bounded pre-OCR reduction—not
to relax deadlines, integrity checks, hashes, isolation, or memory controls.

### Genuine blockers

1. Runtime latency is unreliable and clearly excessive for large inputs.
2. The near-bound case exceeds the preferred 512 MiB worker peak.
3. Model-weight redistribution documentation is not explicit enough for
   permanent packaging.
4. Privileged OS-level outbound-network denial was unavailable; only an
   effective pre-import Python socket/DNS guard was proven.

Per the approved stop conditions, RapidOCR is not being permanently added and
Tesseract or another OCR stack is not being installed automatically.
