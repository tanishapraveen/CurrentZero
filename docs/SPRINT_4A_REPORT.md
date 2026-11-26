# Sprint 4A automated checkpoint — Screenshot Analysis

Date: 2026-08-17

Status: **AUTOMATED AND HUMAN ACCEPTANCE PASS — CLOSED**

Classification: private/local V2 development capability, disabled by default.

## 1. OCR governance and dependency minimization

The adopted runtime is the approved PGM-only Tesseract 5.5.3 source build at
commit `db0ec62f81b0737fbbe184d8fea40af5738f8eef`, with the D3-pinned English
model. PNG/JPEG decoding remains in hardened backend Pillow; the worker accepts
only canonical binary PGM. Worker-side PNG, JPEG, TIFF, OpenJPEG, JBIG, WebP,
GIF, zlib, training, archive, download, compiler, shell, browser, and package-
manager paths are absent.

The exact vulnerability inventory contains 61 records: 48
`NOT_APPLICABLE`, 13 `ACCEPTED_LOW_RISK`, zero `REQUIRES_MITIGATION`, and zero
`BLOCKING`. OpenJPEG, TIFF, JBIG, and MiniZip CVE-2023-45853 paths are absent;
glibc findings retain individual reachability rationales.

## 2. Runtime identities and reproducibility

- clean Build A image: `sha256:9784ad6867c8bc8d4f7ea31ec5f6439d6b5381dec6e1c9c4e8d96f9d9e447ca9`;
- selected clean Build B image: `sha256:7bddd0d9f417f6de4ee8066235de27bd6ee51d334a4c8d0628b7284ac7aee49a`;
- normalized rootfs: `sha256:bea4aa4fde951171172de99bd003556cda8f181a4473fc125a4c7c94ec0fb773`;
- runtime SBOM: `a3e41236586f8e27859c0b3151c984b4216d2243235dddef1cdb94771566245f`;
- Tesseract engine: `70e4f608b3f43a4124db7e21ee0ab8ce49fb632b774516054095e9142ed529e6`;
- entrypoint: `32808f01407ca7a994bdc5eddaade10f08172ba7b18dbe6d57f50acfe11038e3`;
- English model: `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`.

Two no-cache builds have exact normalized filesystem, binaries, model,
dependencies, notices, and SBOM identities. OCI envelopes differ only through
understood BuildKit creation/attestation metadata.

## 3. License and executor boundary

Engineering license result is `ENGINEERING_LICENSE_INVENTORY_PASS`.
Redistribution remains `HUMAN_LICENSE_REVIEW_REQUIRED`; public distribution is
not allowed. The broker is local/no-listener and accepts only protocol version,
PGM count/bytes, and opaque request token. The caller cannot select any runtime
control. Each worker is one-shot, network-none, read-only, non-root, no-new-
privileges, capability-free, and limited to 384 MiB, 2 CPUs, and 32 PIDs.

## 4. OCR and performance results

The safe authored regression completed 14/14 with mean character accuracy
0.9616793942636639 and URL/domain readability 6/7. All four malformed probes
were rejected. Forced timeout cleanup took 0.520 seconds and left no container.
Accepted peak worker RSS evidence is 42,216 KiB.

Two warmups and ten measured one-shot requests per class produced:

| Class | Preprocess p95 | QR p95 | worker + OCR p95 | residual p95 | full p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normal | 33.576 ms | 12.369 ms | 1,392.708 ms | 2.712 ms | 1,437.719 ms |
| Bounded large | 255.222 ms | 55.767 ms | 1,671.696 ms | 7.633 ms | 1,974.259 ms |

Every request stayed below eight seconds and no worker remained.

## 5. API, evidence, persistence, and Flutter

The additive route is `POST /api/v2/analyses/screenshot`, schema
`screenshot-analysis-2.0.0`. Deterministic precedence combines existing QR,
passive URL, and shared visible-text findings. Moderate OCR cannot independently
raise the result above Caution; OCR-derived High Risk confidence cannot exceed
Moderate. Partial stages retain valid evidence; insufficient evidence has null
Risk and Confidence.

The minimized snapshot is `trusted-screenshot-snapshot-2.0.0`; Results schema
is 2.2.0 and composition policy is 2.2.1. V2 education consumes only
allowlisted evidence.
Authenticated explicit Save/history works without raw screenshot/OCR storage.
The status migration passed real upgrade, downgrade, historical-row
preservation, re-upgrade, and drift checks.

Flutter adds `/analyze/screenshot` behind compile-time false-by-default
enablement, with disclosure, system picker, preview, Replace, Remove, optional
expectation context, Results 2.2, education, and explicit Save/history. Byte
buffers are overwritten after Remove, analysis, navigation, and disposal.

## 6. Automated gates

- Backend/PostgreSQL: 722 passed, 3 approved skips; exact branch coverage
  95.10%. Mailpit: 1 passed separately.
- ML: 319 passed; exact branch coverage 95.34%.
- Flutter: 129 passed; 84 files format-clean; analysis clean.
- Chrome E2E: passed all existing flows plus real screenshot OCR and education.
- Web release: passed. Android debug APK: passed; APK v2 verified; SHA-256
  `E6C5067EC1AEFA5A4F6C849DBD692AEC3D2CB7602759D9E1223C0D762ACC5818`.
- OpenAPI/fixtures: reproducible; V1 unchanged; V2 additive.
- Python lock audits and 77-package Dart OSV audit: zero known advisories.
- Ruff, strict mypy, Bandit, `pip check`, repository/history secret/privacy/
  artifact scans, version checks, and Gradle integrity: pass for changed and
  product source scopes.

The E2E gate found and corrected one real compatibility issue: a V2 screenshot
in an anonymous session caused the frozen V1 transfer preview to reject its
unknown input type. V1 transfer now safely omits screenshots and rejects direct
V1 screenshot transfer without changing V1 OpenAPI.

## 7. Commits

- `2e3be80` governed PGM runtime;
- `e09a4f1` executor boundary;
- `092d07a` shared visible-text engine;
- `ac7fbdb` screenshot API;
- `6671489` minimized persistence and V2 history;
- `cbfb737` gated Flutter flow;
- `8d81229` grounded education;
- `b4b6d8c` output/gap hardening;
- `d9253f0` coverage/security closure;
- `c5ef82c` V1 transfer compatibility;
- `0aa8c70` browser/migration acceptance;
- `45f7b99` runtime benchmark;
- `9c18cbf` Dart advisory audit.

## 8. Holds and readiness

`ENABLE_SCREENSHOT_ANALYSIS` remains false for normal/public builds. The
project owner completed and approved every Sprint 4A human-review row on
2026-08-19; the detailed record is in `MANUAL_ACCEPTANCE.md`. Sprint 4B remains
`TECHNICALLY_QUALIFIED / PHYSICAL_DEVICE_GATE_PENDING`; camera code was not
touched. Sprint 3 private data/B1/Role-B was not accessed, deleted, or extended;
retention remains September 10, 2026.

## 9. Human-review regression correction

The local human review exposed a narrow-layout defect on routes without a
selected primary destination, including the signed-out Account route. Its
custom unselected bottom navigation expanded to the available screen height,
covering the account form even though navigation reached `/account`. The bar is
now explicitly bounded to 80 pixels. A widget regression asserts both that
height and that the Sign In control remains inside the viewport. The focused
29-test account/navigation set, the complete 129-test Flutter suite, formatting,
analysis, a release Web build, and the fresh-origin browser account-page check
all pass. The project owner later reviewed and approved the corrected behavior
as part of the complete Sprint 4A human gate on 2026-08-19.

## 10. Cross-input runtime-review correction

Manual regression review of the safe reserved-domain URL
`https://paypal.example.com.security-check.invalid/login` found that the
detector produced High Risk brand/domain-mismatch evidence while Attack
Anatomy remained empty. The cause was an older composition rule that generated
psychology only from message requested-actions.

Composition policy 2.2.1 now recognizes two specific structural deception
patterns—brand/domain mismatch and `@`-userinfo host deception—for Caution or
High Risk URL and QR-URL results. It generates conditional, evidence-citing
Opening Move, Possible Goal, and If It Worked content, uses link-specific UI
wording, and states that the destination was not opened. It does not change
classification, contact the destination, infer page contents, or alter the
approved Low Risk/QR empty state. Focused backend and Flutter regressions cover
the observed URL and the alternate `@` pattern. The project owner later
approved the complete cross-input behavior during Sprint 4A human acceptance.

## 11. Human closure

On 2026-08-19 the project owner authoritatively completed and approved every
Sprint 4A Screenshot Analysis human-review row, including instructions,
privacy, preview lifecycle, partial and insufficient-evidence states, evidence
and identity limitations, education, visual consistency, keyboard, focus,
screen reader, narrow layout, 200% zoom, Android picker behavior, and sensitive
preview cleanup. No private screenshot or transcript was retained as review
evidence. Sprint 4A is closed without changing its private/local, disabled-by-
default classification or the separate Sprint 4B physical-device hold.
