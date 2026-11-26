# V2 Sprint 4A-D2 Tesseract OCR Feasibility and Supply-Chain Spike

Date: 2026-08-16

Starting commit: `b4412cbc25db68aa55867b1af03999d927d5d6e3`

Final classification: **OCR_CANDIDATE_FAIL**

Tesseract was materially faster and smaller than the rejected RapidOCR stack
on the same safe authored corpus. Its English model, direct subprocess
boundary, structured TSV output, memory behavior, and timeout cleanup are all
technically viable. It is not approved for permanent adoption, however,
because the available Windows release asset fails Windows Authenticode
validity, its binary dependency build is not exactly reproducible, its
installer performs mandatory model downloads, and privileged OS-level outbound
denial could not be proven. Those failures prevent the required governable-
executable and offline-operation gates from passing.

This spike adds no Tesseract binary, language model, route, backend dependency,
or product behavior. The executable and model existed only in a controlled
temporary research directory. The application and Sprint 3 research boundary
were not touched.

## 1. Exact Tesseract version and source

- Upstream repository: `tesseract-ocr/tesseract`.
- release: `5.5.3`, published 2026-07-24.
- annotated tag object: `6951ffe10ce031374bcd04fe400811da1e7e04ad`.
- source commit: `db0ec62f81b0737fbbe184d8fea40af5738f8eef`.
- GitHub marks the release tag signature verified, GPG key
  `E08C21D5677450AD`.
- project license: Apache-2.0.
- locally downloaded GitHub tag archive: 1,916,037 bytes, SHA-256
  `9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884`.
- measured runtime banner: `tesseract v5.5.3.20260724`, Leptonica 1.87.0.

The tag archive hash is a locally measured identity of GitHub's generated
archive, not a publisher-signed checksum.

## 2. Windows executable provenance

The measured binary came from the upstream Tesseract 5.5.3 release asset
`tesseract-ocr-w64-setup-5.5.3.20260724.exe`, produced by the UB Mannheim
maintainer workflow and uploaded to `tesseract-ocr/tesseract` by maintainer
`stweil`.

- installer bytes: 26,573,224;
- installer SHA-256:
  `bee9e3434bd94fd65387d9be28cd467a41f61b1275383b55b0f59a1331270ae4`;
- GitHub release API published digest: the same SHA-256, exact match;
- extracted/installed `tesseract.exe` bytes: 1,867,784;
- `tesseract.exe` SHA-256:
  `c66f0f12ed76f6aa455dac97684bbc86756d6a732380bee09122454cfda3f420`.

The installer is Authenticode-signed as Universität Mannheim, certificate
thumbprint `2F92CB990D57719BDCCA2D72134378614A040D9B`, and has a 2026 DFN-CERT
timestamp. Windows returns `UnknownError`, not `Valid`: the signer certificate
expired on 2023-12-09 and was not valid at the 2026 timestamp. The official
GitHub digest and verified release tag make the file sufficiently attributable
for this isolated measurement, but the invalid Windows signature blocks
permanent distribution.

The release contains an upstream installer workflow and `nsis/build.sh`, but
that build fetches moving Ubuntu and MSYS2 package repositories without exact
package versions or a locked snapshot. Therefore the exact Windows binary
cannot currently be independently reproduced from immutable inputs.

## 3. English trained-data identity

- repository: official `tesseract-ocr/tessdata_fast`;
- repository revision:
  `87416418657359cb625c412a48b6e1d6d41c29bd`;
- path: `eng.traineddata`;
- bytes: 4,113,088;
- SHA-256:
  `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`;
- license: Apache-2.0.

The downloaded file was copied over the installer's copy before every runtime
measurement. Runtime received the fixed local tessdata path and performed no
model discovery or download.

## 4. Dependencies and footprint

The integration boundary uses Python's standard-library `subprocess` directly;
no OCR Python wrapper or new application package was added. Pillow is used only
to generate the already-approved authored corpus and to measure optional
deterministic preprocessing.

The Windows distribution is not a small standalone executable. Its version
banner and bundled DLL set include Leptonica, GIF/JPEG/PNG/TIFF/WebP/OpenJPEG,
libarchive, zlib/lzma/bzip2/lz4/zstd, ICU, Pango/Cairo/font libraries, GCC C++
runtime, libcurl, libssh2, Schannel, WinLDAP, IDN2, and related native
dependencies. The default install contained 133 files and 116,376,959 bytes:

| Class | Files | Bytes |
|---|---:|---:|
| executables | 18 | 4,833,522 |
| DLLs | 55 | 95,765,105 |
| trained data | 2 | 14,675,815 |
| Java archives | 4 | 429,257 |
| HTML documentation | 18 | 648,850 |

This full default-install measurement includes training tools, ScrollView,
OSD data, and documentation; it is not a proposed production package. It is
still substantially below RapidOCR's 294,465,693-byte isolated environment.
The upstream installer does not include a component-level locked SBOM and
license-notice bundle for every redistributed native DLL, so a complete
transitive license/vulnerability attestation remains unresolved.

## 5. Offline and network result

The runtime command is fixed to `tesseract stdin stdout`; no submitted value can
become a path, URL, option, language, model, or output destination. It ran from
a four-key environment containing only `PATH`, `SYSTEMROOT`,
`TESSDATA_PREFIX`, and `WINDIR`. Database, authentication/session, SMTP, LLM,
API-key, and unrelated variables were absent.

The runtime model was already local and no runtime model download occurred.
Nevertheless:

- the official installer makes English and OSD downloads mandatory through
  its `inetc` plugin rather than bundling them;
- the installed distribution contains libcurl/libssh2 and advertises URL
  input capability;
- creating a temporary outbound-blocking Windows Firewall rule for only the
  controlled executable failed with `Access is denied` because the current
  process lacks the required privilege;
- no firewall rule was created or left behind;
- the native process cannot be covered by the earlier Python socket monkeypatch
  used for RapidOCR.

Source/argument review found no telemetry path used by the fixed command, but
that is not equivalent to the approved OS-level blocked-outbound proof. The
offline gate therefore fails.

## 6. OCR quality versus RapidOCR

The exact same 14 in-memory authored cases were reused. Original input
extraction succeeded on 13/14 cases. The JPEG case failed because the Windows
Leptonica build needs a temporary-file facility when reading JPEG from stdin;
the intentionally minimal environment provides none. Bounded in-memory
grayscale/contrast normalization with PNG output made that case succeed,
raising extraction to 14/14 without granting Tesseract a temp directory.

- original completed-case mean character accuracy: `0.958732`;
- mean after replacing the failed JPEG result with its preprocessed result:
  `0.961679`;
- RapidOCR mean: `0.962482`;
- 12 Tesseract cases were exact after the JPEG normalization; the URL-query
  case scored `0.988764`, and the multi-column order case scored `0.474747`.

This authored set is an engineering comparison, not an empirical OCR-quality
claim and not tuning against private screenshots.

## 7. URL/domain readability

With bounded JPEG-to-PNG normalization, expected URL/domain tokens remained
readable in 6/7 URL cases. Tesseract preserved the dark-mode domain, compressed
URL, 1440 x 3200 domain, QR-adjacent domain, multi-column domain, and near-bound
domain. It truncated the long query/fragment token in the dedicated URL case,
while still recognizing `example.com`; RapidOCR preserved all 7/7 expected
tokens on this corpus.

The finding reinforces a future evidence rule: OCR text is untrusted extracted
input, and partially read URLs must never be treated as exact destinations.

## 8. Multi-column behavior

Tesseract found all authored words but interleaved the left and right columns
in line order. Character accuracy against the intended column-first sequence
was `0.474747`, exactly the major reading-order weakness observed with
RapidOCR. TSV supplied block, paragraph, line, word, bounding-box, and
confidence fields, but downstream ordering would need a separately approved
deterministic policy.

## 9. Latency

Authoritative second-run wall-clock measurements include process startup,
model load, OCR, and bounded TSV emission:

| Measurement | Tesseract | RapidOCR comparison |
|---|---:|---:|
| executable startup/version | 0.067 s | 1.716 s worker start-to-ready |
| first normal OCR | 0.272 s | 6.558 s reported first normal |
| warm normal OCR | 0.267 s | materially variable/reported unreliable |
| corpus normal OCR | 0.264 s | 6.558 s reported normal |
| 1440 x 3200 | 0.605 s | 39.850 s |
| 4096 x 4800 near-bound | 1.412 s | 39.406 s |

All Tesseract cases that the decoder accepted finished inside the 8-second
deadline. Normal met the preferred 5 seconds, and 1440 x 3200 met the planned
8-second budget without changing the existing product limit.

## 10. Process memory

There is no persistent OCR engine, so an idle-worker working set is not
meaningful. Fresh `--version` startup peaked at 4,112,384 bytes in the second
run. Normal OCR peaked around 30.98 MB; 1440 x 3200 peaked at 69,926,912 bytes;
and the 4096 x 4800 near-bound case peaked at 232,091,648 bytes for the entire
Windows Job Object. RapidOCR's near-bound worker peak was approximately
676,126,720 bytes.

## 11. Structured output, isolation, and termination

Input is validated as one bounded PNG/JPEG before process creation. The child
receives compressed bytes over stdin and writes TSV to stdout. The parent
retains at most 2 MiB TSV, 16 KiB diagnostics, 2,000 words, and 20,000 text
characters, parsing only word text, order identifiers, bounding boxes, and
confidence. No image, TSV, or OCR transcript is written by the harness.

Every Tesseract invocation is assigned to a Windows Job Object configured with
kill-on-close. A deliberate 1 ms timeout against the near-bound image
terminated process `19196`; cleanup took 0.015204 seconds, the process was no
longer running, and the two-second hard cleanup bound was met. The Job Object
owns the whole child tree, so closing/termination cannot leave a descendant
running.

This proves the process mechanics, not the eventual restricted service
account, OS sandbox, or production worker.

## 12. Safe preprocessing finding

The bounded study used only EXIF orientation normalization, grayscale,
autocontrast, and—in the near-bound comparison—aspect-preserving reduction to
four million pixels. It added no model, reconstruction, service, or learned
enhancement.

- JPEG normalization changed a decoder failure into exact OCR in 0.365 s;
- dark mode and small text remained exact;
- reducing near-bound input from 4096 x 4800 to 1848 x 2165 preserved exact
  text, reduced latency from 1.412 s to 0.482 s, and reduced peak job memory
  from about 232.1 MB to 36.5 MB.

This is a feasibility finding only. No preprocessing policy or pixel-limit
change is approved or implemented.

## 13. Supply-chain and licensing result

Positive evidence:

- official upstream source, verified release tag, and Apache-2.0 license;
- release asset hosted on the upstream repository;
- locally measured installer hash exactly matches GitHub's published digest;
- official `tessdata_fast` repository, immutable commit, byte/hash pin, and
  Apache-2.0 license;
- no runtime model download and no added Python OCR dependency.

Blocking evidence:

- Authenticode is invalid because the signer certificate expired years before
  the timestamp;
- the Windows build procedure is not dependency-locked/reproducible;
- the default installer downloads language data and cannot produce an offline
  deployment by itself;
- the broad native DLL set has no release-level locked SBOM/complete notice
  bundle;
- OS-level outbound denial could not be installed or demonstrated.

## 14. Decision and blockers

**OCR_CANDIDATE_FAIL**

The candidate passes the measured quality, normal/large latency, memory,
structured-output, fixed-argument, environment-minimization, and process-tree
termination checks. It fails the authoritative pass minimum because the
Windows executable is not sufficiently governable for permanent distribution
and offline execution was not proven with outbound blocked.

Genuine blockers:

1. Obtain a current-valid signed Windows artifact or reproduce an equivalent
   binary from fully locked, independently verifiable dependencies.
2. Produce an offline package that contains only the approved executable,
   runtime libraries, and pinned English model—no install-time download.
3. Complete component SBOM, license-notice, and vulnerability review for the
   exact native runtime set.
4. Prove OS-enforced outbound denial for the actual worker executable.
5. Obtain separate approval before adopting any deterministic preprocessing
   or reading-order policy.

No Tesseract dependency is approved or permanently installed into the backend.
