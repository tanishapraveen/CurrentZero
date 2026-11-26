# Sprint 4A governed OCR adoption gate

Date: 2026-08-16

Status: **PASS — governed private/development adoption only**

This gate covers the final PGM-only OCR runtime required before Screenshot
Analysis integration. It does not enable the feature, authorize public
redistribution, or implement the screenshot API.

## Frozen inputs

- Tesseract 5.5.3, commit
  `db0ec62f81b0737fbbe184d8fea40af5738f8eef`.
- Tesseract archive SHA-256
  `9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884`.
- `tessdata_fast` English model revision
  `87416418657359cb625c412a48b6e1d6d41c29bd`.
- `eng.traineddata` SHA-256
  `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`.
- Leptonica Debian source 1.82.0-3 from the frozen 2026-08-03 snapshot,
  with its `.dsc`, upstream archive, and Debian patch hashes pinned in the
  recipe.
- Debian base digest
  `sha256:abd67ffcfa541b485a3dff59865ab629aa048a6c613e639d36e7456b0b229241`.

The Debian snapshot indexes are archive-signed and every downloaded source
file is checked against a committed SHA-256. `dpkg-source` also reports that
the source package's maintainer signature cannot be verified by the minimal
builder keyring; this does not replace or weaken the signed-index and explicit
hash checks and is recorded rather than hidden.

## PGM-only minimization

The API-side process must validate and decode PNG/JPEG with the pinned Pillow
dependency. The worker accepts only exact binary PGM P5 bytes, with no
arguments and no request-selected runtime parameters.

The final runtime links only:

- `libstdc++.so.6`;
- `libm.so.6`;
- `libgcc_s.so.1`;
- `libc.so.6` and the glibc loader.

Worker-side PNG, JPEG, TIFF, GIF, WebP, OpenJPEG/JPEG-2000, JBIG, zlib,
libdeflate, Lerc, XZ, and Zstandard dependency closures are absent. The
runtime contains only the English model and the fixed TSV output config; 34
unused Tesseract configs were removed. The resulting image is 6,693,406
bytes.

The scratch runtime has no shell, downloader, package manager, compiler,
browser, training tool, database client, application configuration, or host
mount. It runs as `65532:65532` with a fixed entrypoint.

## Two-build reproducibility

Two independent `--no-cache` builds used the same frozen inputs:

| Item | Build A | Build B | Result |
|---|---|---|---|
| OCI image/index ID | `9784ad6867c8…447ca9` | `7bddd0d9f417…ee49a` | expected envelope difference |
| normalized rootfs diff ID | `bea4aa4fde95…fb773` | `bea4aa4fde95…fb773` | exact |
| governed extracted files | 13 | 13 | exact, zero differences |
| runtime SBOM SHA-256 | `a3e41236586f…66245f` | `a3e41236586f…66245f` | exact |

BuildKit creation and attestation metadata cause the OCI envelopes to differ.
The normalized runtime filesystem, binaries, model, packaged identities,
notices, provenance, and SBOM are identical. Runtime integration must select
one locally present image by exact digest; it must not accept a mutable tag
from a request.

Final important file identities:

- Tesseract engine:
  `70e4f608b3f43a4124db7e21ee0ab8ce49fb632b774516054095e9142ed529e6`.
- fixed entrypoint:
  `32808f01407ca7a994bdc5eddaade10f08172ba7b18dbe6d57f50acfe11038e3`.
- TSV config:
  `59d079bb75d8b3d7c839a3564580cb559e362c93a9d70f234e421c0c3e767e04`.
- runtime SBOM:
  `a3e41236586f8e27859c0b3151c984b4216d2243235dddef1cdb94771566245f`.

## Vulnerability disposition

The exact-version OSV scan is committed as
`backend/ocr_runtime/vulnerability_inventory.json`. It contains every one of
the 61 D3 records rather than reporting a zero-finding scan:

- 44 Debian `unimportant`, one Debian `low`, and 16 not-yet-assigned records;
- 48 project `NOT_APPLICABLE` dispositions after the affected codec or
  tooling code was proven absent;
- 13 project `ACCEPTED_LOW_RISK` glibc dispositions after individual path
  review;
- zero `REQUIRES_MITIGATION`;
- zero `BLOCKING`.

OpenJPEG, TIFF, JBIG, and zlib are absent. This includes the MiniZip path for
CVE-2023-45853. For glibc CVE-2026-5450, the engine imports
`__isoc99_sscanf`, but exact-source inspection found no `%mc` format in the
pinned Tesseract or Leptonica source and no request-controlled format string
exists. The other reviewed affected glibc entry points are absent, fixed to an
unaffected locale/path, or unavailable at the fixed worker boundary. These are
application-specific findings, not automatic adoption of Debian urgency.

## OCR, isolation, and resource regression

The original 14 safe authored D2/D3 cases were converted to canonical bounded
PGM and processed with Docker-enforced network denial, a read-only root, no
capabilities, no-new-privileges, 2 CPUs, 384 MiB memory, 32 PIDs, and a 1 MiB
`noexec,nosuid,nodev` temporary filesystem.

- completed: 14/14;
- mean character accuracy: `0.9616793942636639`, exactly the accepted D3
  baseline;
- readable URL/domain cases: 6/7, exactly the accepted D3 baseline;
- quiescent normal invocation: 1.373 seconds;
- bounded-large invocation: 1.896 seconds;
- near-bound invocation: 1.614 seconds;
- measured peak resident memory: 42,216 KiB;
- forced timeout cleanup: 0.497 seconds, container absent afterward.

Negative probes rejected an unexpected argument, non-PGM bytes, a truncated
PGM payload, and an over-limit pixel declaration with exit 64, no stdout, and
bounded diagnostics. The final image environment contains only `PATH`,
`TESSDATA_PREFIX`, and `LC_ALL`; it receives no application secret. Network
mode is `none` for every invocation.

## License boundary

The safe machine-readable inventory is
`backend/ocr_runtime/license_inventory.json`. Every retained component maps to
its packaged notice/copyright file and the final SBOM. Removed codec notices
were removed only with the corresponding component.

- engineering result: `ENGINEERING_LICENSE_INVENTORY_PASS`;
- redistribution result: `HUMAN_LICENSE_REVIEW_REQUIRED`;
- public distribution: prohibited until that human review is completed.

This is engineering evidence, not legal advice.

## Adoption decision

The PGM-only Tesseract worker passes the Sprint 4A prerequisite gate for
private, local, disabled-by-default implementation. The API and executor must
still enforce the separately approved admission, deadline, ownership, privacy,
and resource controls. Screenshot Analysis remains disabled for normal and
public use.
