# V2 Sprint 4A-D3 Governed Tesseract Packaging and Runtime Proof

Date: 2026-08-16

Starting commit: `d854e810522d7eb7abae21281736b3b771beb58c`

Scope: packaging feasibility only; no product integration

Final classification: **TESSERACT_PACKAGING_PASS**

The exact approved Tesseract 5.5.3 source and English `tessdata_fast`
artifact can be packaged through a locked Linux container build without using
the rejected Windows binary distribution. The resulting scratch runtime is
small, non-root, network-denied, reproducible at the shipped-filesystem level,
license-notice complete for its measured native closure, and materially
equivalent to the accepted D2 OCR behavior.

This is not permanent adoption. No backend route, dependency lock, product
configuration, OCR worker, result behavior, or Flutter source changed. Full
Sprint 4A still requires separate approval and must resolve the adoption gates
in section 13.

## 1. Path A — Windows source-build result

**Not practically governable on the current Windows host. No build was
performed.**

The host has no `cl`, Clang, CMake, or Ninja installation on `PATH`. A Windows
build would also need a pinned compiler/runtime, Leptonica, and the complete
image/compression dependency chain. No approved native dependency bundle or
source-build chain was already present. Downloading an arbitrary prebuilt
bundle would recreate the D2 supply-chain problem, so D3 did not do so.

The required Windows native inputs would include at least a C/C++ compiler and
runtime, CMake/Ninja, Leptonica, and the selected PNG/JPEG/compression
libraries. Their publishers, source revisions, hashes, licenses, and runtime
closure would all need to be independently frozen before Path A could be
reconsidered.

## 2. Path B — governed Linux/container result

**Pass.** The repository's existing Docker Desktop/WSL2 Linux-container
development architecture can support a separately restricted OCR process
without redesigning FastAPI or changing the database boundary.

The D3 recipe compiles frozen Tesseract source in a pinned Debian builder and
copies only the executable, its measured dynamic-library closure, the approved
English model, Tesseract configs, provenance, SBOM, and notices into a
`scratch` runtime. Tesseract's library is linked statically; native image and
C/C++ runtime libraries remain the explicitly inventoried dynamic closure.

Runtime exclusions were verified: no shell, package manager, compiler,
browser, office tool, downloader, `curl`, `libcurl`, `libarchive`, training
tool, or test binary. Tesseract was built with archive, curl, OpenMP, native
CPU optimization, training tools, tests, graphics, ccache, and precompiled
headers disabled.

## 3. Exact build and runtime dependencies

Build environment:

| Input | Frozen identity |
|---|---|
| Docker Desktop | 4.84.0 |
| Docker Engine / CLI | 29.6.2 |
| Docker Compose | 5.3.1 |
| Docker Buildx | 0.35.0-desktop.2 (`b554ce1d…3d094`) |
| Dockerfile frontend | `docker/dockerfile:1.7@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e` |
| Builder base | `debian:bookworm-slim@sha256:abd67ffcfa541b485a3dff59865ab629aa048a6c613e639d36e7456b0b229241`, Linux/amd64, created 2026-08-03 |
| Debian repositories | immutable main/security snapshots `20260803T000000Z` |
| GCC/G++ | 12.2.0-14+deb12u1 |
| build-essential | 12.9 |
| CMake | 3.25.1-1 |
| Ninja | 1.11.1-2~deb12u1 |
| pkg-config | 1.8.1-1 |
| libleptonica-dev | 1.82.0-3+b3 |
| GNU time, probe stage only | 1.9-0.2 |

The proposed runtime has 120 filesystem entries and 81 regular files totalling
19,880,082 uncompressed bytes; its deterministic exported tar is 19,966,976
bytes including archive metadata/padding. The 2,947,080-byte Tesseract
executable and 4,113,088-byte English model are the largest intended
components. The measurement-only probe stage is not the proposed runtime.

## 4. Exact source/package identities and digests

- Tesseract: 5.5.3, commit
  `db0ec62f81b0737fbbe184d8fea40af5738f8eef`, Apache-2.0.
- source archive: 1,916,037 bytes, SHA-256
  `9218e62793116d42a9f6d14cd9348518b27f382096eea3d0f2d1a24616bb5884`.
- compiled executable: 2,947,080 bytes, SHA-256
  `60fc0e2b442205bb7403737a06185b9338cd75d38d49d42d5fe919202f7d8474`.
- `tessdata_fast`: commit
  `87416418657359cb625c412a48b6e1d6d41c29bd`, Apache-2.0.
- `eng.traineddata`: 4,113,088 bytes, SHA-256
  `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2`.
- generated runtime SBOM SHA-256:
  `415b6dbfd727f0ab15503be78a422e231cedb5c9905ff4db28b6bba6cf8cc43b`.

Every shipped native file is hashed in the generated SBOM:

| Debian binary package / file | Version | Packaged file SHA-256 |
|---|---|---|
| liblerc4 / `libLerc.so.4` | 4.0.0+ds-2 | `6b465f547b06f1b3ac7aef08d4f2233f1417417c3e4e5a5f80f8dec806b0e2c7` |
| libc6 / `libc.so.6` | 2.36-9+deb12u14 | `6b4a45352fd0c540a9c7c718f35ce8c8e46a4e482f9d3885a910c32d1a0e1421` |
| libdeflate0 / `libdeflate.so.0` | 1.14-1 | `7a20781883ba5f05bdf0a259b026109142b9d9af9169e489af608b51c4e233d5` |
| libgcc-s1 / `libgcc_s.so.1` | 12.2.0-14+deb12u1 | `2bd1552c47799ef67e701e81d4383061fd76059868e446e63560f0dd0d5ec14e` |
| libgif7 / `libgif.so.7` | 5.2.1-2.5+deb12u1 | `0df633fac4ababc59518fb41c476e296af70abd4b3bee4883a5980075c296492` |
| libjbig0 / `libjbig.so.0` | 2.1-6.1 | `92f86d0ba0b9c6e342d61abe8edec5810d0d9cedad41e28a61fa1ecdbc040710` |
| libjpeg62-turbo / `libjpeg.so.62` | 1:2.1.5-2 | `dad87949ccad2be7e40a02986306087fdcfb35ccaadd59aea923a3f96d290eec` |
| liblept5 / `liblept.so.5` | 1.82.0-3+b3 | `8bc9d7fc7246b0d38de2fd99ff0273bfce35158f83279bbd03464c40736d3501` |
| liblzma5 / `liblzma.so.5` | 5.4.1-1+deb12u1 | `983464a4e0e840f85b519cb7b6153b60c75d6473f4d4c32a5a37b3f9894c52c3` |
| libc6 / `libm.so.6` | 2.36-9+deb12u14 | `7f2ca87f652f56b094462474b076749e90e689d0ecb9cb63c7679820b271b4e7` |
| libopenjp2-7 / `libopenjp2.so.7` | 2.5.0-2+deb12u3 | `a666217fc2c9835acff70422584d9947e8c43c97c23f2a95dc581e64e3f2ca5f` |
| libpng16-16 / `libpng16.so.16` | 1.6.39-2+deb12u5 | `5518ea5152046061f30bc1b49598e393acc7c0799dcb216b6703a6d27597deab` |
| libstdc++6 / `libstdc++.so.6` | 12.2.0-14+deb12u1 | `e7848e32af4932840ba775169041759a2a8dd5a008af360e5c55bce506eebcf4` |
| libtiff6 / `libtiff.so.6` | 4.5.0-6+deb12u4 | `4cadf3729e353ef2eb5a2bb3bac9c5d1acdba859cb50c28036d79b0e878966c5` |
| libwebp7 / `libwebp.so.7` | 1.2.4-0.2+deb12u1 | `4fedb320592cad963eab7f598d3acf3fa9054a2ccffac95bc97085b134ffdc3e` |
| libwebpmux3 / `libwebpmux.so.3` | 1.2.4-0.2+deb12u1 | `0ef03d06bdb13d3f5be6140e87365ff381bb60aed9a11c6bca201594b43dd875` |
| zlib1g / `libz.so.1` | 1:1.2.13.dfsg-1 | `7e2a72b4c4b38c61e6962de6e3f4a5e9ae692e732c68deead10a7ce2135a7f68` |
| libzstd1 / `libzstd.so.1` | 1.5.4+dfsg2-5 | `37412b7ac11063c25a375bdff6f4fdb340362f926cd9c3a55962e8a9c9bc702e` |
| libc6 / `ld-linux-x86-64.so.2` | 2.36-9+deb12u14 | `02bcda52c1a5dfc236f94d9e5255b4a0e26347d8a372a5223b650e31f291ce3c` |

The corresponding Debian source packages are `lerc`, `glibc`, `libdeflate`,
`gcc-12`, `giflib`, `jbigkit`, `libjpeg-turbo`, `leptonlib`, `xz-utils`,
`openjpeg2`, `libpng1.6`, `tiff`, `libwebp`, `zlib`, and `libzstd` from the
frozen snapshot.

## 5. Reproducibility result

Two independent `--no-cache` builds used the same frozen inputs.

| Comparison | Build A | Build B | Result |
|---|---|---|---|
| OCI index | `ccf0f39c…0d462b` | `1724da23…bd238` | different |
| platform manifest | `3517094c…dafb1c` | `178c5b3c…d0e99e` | different |
| config | `01128d74…ccbcf5` | `7c64a16d…2ebf1d` | different |
| runtime rootfs diff ID | `5aafbac9…d53314` | `5aafbac9…d53314` | exact |
| executable SHA-256 | `60fc0e2b…d8474` | `60fc0e2b…d8474` | exact |
| runtime SBOM SHA-256 | `415b6dbf…c43b` | `415b6dbf…c43b` | exact |
| native dependency set | 19 files | 19 files | exact |

The OCI envelope is not byte-identical. BuildKit records different image
creation times (`21:21:38Z` and `21:27:28Z`) and emits a separate attestation
manifest, so config, manifest, and index hashes differ. `docker export` also
serializes different tar metadata. These differences do not affect the
runtime layer: Docker reports the same uncompressed rootfs diff ID, and direct
file/SBOM comparisons are exact. This is a defensible normalized
reproducibility result, not a claim of byte-identical OCI envelopes.

The final Dockerfile additionally pins the already-used Dockerfile frontend by
digest. A final cached resolution of that committed recipe reproduced Build
B's exact platform manifest, config, and runtime layer.

## 6. SBOM, license, notice, and vulnerability result

**Notice inventory passes for this feasibility package.** The runtime contains
the generated file-level SBOM, builder-package manifest, Tesseract and
`tessdata_fast` Apache-2.0 licenses, and the exact Debian copyright file for
each of the 17 unique native binary packages. There are 22 governance files
totalling 329,396 bytes.

The notices cover Apache-2.0, BSD, MIT/Expat, ISC, libpng, libtiff/Hylafax,
zlib, LGPL/GPL with runtime exceptions where applicable, public-domain, and
other component-specific terms. In particular, `libjbig0` is GPL-2+ and must
not be redistributed without satisfying its source/license obligations.
Packaging notices is necessary evidence, not legal advice; any publicly
distributed image still requires a human license review and corresponding
source/notice delivery.

An OSV check on 2026-08-16 used Debian source-package names and exact versions.
It returned 61 unique Debian records: 44 `unimportant`, one `low`, and 16 `not
yet assigned`. Debian's tracker describes representative remaining records as
minor/no-DSA or postponed resource-exhaustion issues; one high-vector zlib
record applies to MiniZip code Debian did not build in this version. No record
was hidden or treated as a zero-finding scan.

These findings do not invalidate the isolated D3 packaging proof: the harness
accepts only bounded PNG/JPEG input, runs one disposable process, and enforces
memory, CPU, PID, time, filesystem, and network limits. They do remain a
mandatory re-scan, reachability, and acceptance gate before permanent
adoption. Full 4A should evaluate a reduced-codec Leptonica build if removing
unused TIFF/JBIG/JPEG-2000 paths materially improves the dependency and
license surface.

## 7. Offline/network proof

OCR initialization, `--version`, and all 14 inferences ran with Docker's
OS-enforced `NetworkMode=none`. The proof container reported no attached
network and an empty `/etc/resolv.conf`; DNS resolution and outbound routing
were therefore unavailable. No update, telemetry, lookup, or trained-data
download behavior appeared.

Additional runtime controls:

- `scratch` root filesystem, read-only;
- UID/GID `65532:65532`;
- all Linux capabilities dropped;
- `no-new-privileges`;
- two CPUs, 384 MiB memory, 32 PIDs;
- 1 MiB `noexec,nosuid,nodev` temporary filesystem;
- fixed Tesseract stdin/stdout command;
- environment limited to `PATH`, `TESSDATA_PREFIX`, and `LC_ALL`;
- no database, authentication, SMTP, LLM, API-key, or application secret;
- no runtime shell, downloader, package manager, or model-fetch code.

The container engine enforces denial rather than merely monkeypatching socket
calls. D3 did not add syscall tracing, so it can prove that connections could
not leave the network namespace, not enumerate hypothetical failed socket
syscalls inside Tesseract.

## 8. Trained-data verification

The local build context contained only the previously approved
`eng.traineddata`. Both the Dockerfile and build step verify its exact 4,113,088
bytes and SHA-256 before compilation. The model is copied into the runtime and
`TESSDATA_PREFIX` is fixed locally. No OSD or alternate language model and no
runtime download path exists.

## 9. D2 OCR regression comparison

The exact safe authored 14-case D2 corpus was regenerated in memory. Linux
Leptonica accepted the original bounded JPEG case directly, so D3 needed no
new preprocessing policy.

| Metric | D2 accepted result | D3 governed container | Result |
|---|---:|---:|---|
| extracted cases | 14/14 after JPEG normalization | 14/14 original inputs | pass |
| mean character accuracy | 0.961679 | 0.9616793942636639 | equivalent |
| URL/domain readable | 6/7 | 6/7 | equivalent |
| multi-column accuracy | 0.474747 | 0.474747 | same known weakness |

The dedicated long URL/query case remained the one 6/7 miss while preserving
the registered domain. There was no unexplained OCR-semantic divergence.

## 10. Latency, memory, and footprint

D3 timings include Docker container creation in addition to process startup,
model load, OCR, and bounded TSV emission.

| Case | D2 Windows | D3 container | D3 peak RSS |
|---|---:|---:|---:|
| normal | ~0.264 s | 1.094 s | 35,364 KiB |
| 1440x3200 | ~0.605 s | 1.205 s | 72,952 KiB |
| 4096x4800 near-bound | ~1.412 s | 2.009 s | 230,912 KiB |

Normal remains comfortably within the preferred five-second target and the
large/near-bound cases remain within the eight-second deadline. Peak memory is
within the 384 MiB container limit and materially comparable to D2. The
largest observed structured output was 1,739 bytes; the largest diagnostics
output was 851 bytes.

## 11. Bounded-worker result

**Pass for D3 feasibility.** Each invocation is a new container with the
controls in section 7. Input is validated against the existing D2 single-image
PNG/JPEG, dimension, pixel, and encoded-byte boundaries before Docker starts.
The command never accepts an input-derived path, language, model, option, or
output destination. Retained output remains capped at 2 MiB TSV and 16 KiB
diagnostics and passes through the existing bounded TSV parser.

A deliberate one-millisecond timeout against the near-bound case force-removed
the named container in 0.309497 seconds. A subsequent engine inspection
confirmed that the container was absent. No D3 container remained running.

This proves an isolated container process, not the final worker service,
concurrency policy, queue, or production deployment.

## 12. Decision

**TESSERACT_PACKAGING_PASS**

The exact engine, native runtime, English model, licenses/notices, build
recipe, runtime bytes, offline isolation, D2 behavior, and bounded termination
are governable through Path B. Path A remains unavailable on this Windows host
without a newly approved native source toolchain.

## 13. Blockers and limitations before full 4A adoption

1. Full Sprint 4A is not yet authorized; this spike adds no product worker.
2. Re-run the Debian/OSV audit and human-triage all then-current non-
   unimportant records immediately before adoption.
3. Preserve strict PNG/JPEG validation before Tesseract and determine whether
   a reduced-codec Leptonica build should remove unused TIFF/JBIG/JPEG-2000
   dependencies.
4. Complete human redistribution/license review, especially GPL source/notice
   obligations, before distributing a runtime image.
5. Define the final worker lifecycle, concurrency, request ownership, retry,
   cleanup, log-redaction, and deployment isolation in the approved Sprint 4A
   implementation plan.
6. Keep multi-column ordering conservative and do not interpret OCR text as an
   exact destination.
7. Container startup adds roughly 0.8 seconds locally; full 4A must decide
   whether per-request isolation or a restricted worker process best meets the
   latency and containment requirements.
8. No ARM64 build or second Linux host was tested. The accepted package is
   Linux/amd64 only.

## 14. Recommendation for full 4A

Return for approval with a full Sprint 4A plan using this exact governed Path B
as the only OCR candidate. The plan should keep screenshot analysis disabled
until the isolated worker, PNG/JPEG validation, evidence aggregation, privacy
controls, vulnerability/license gates, tests, and product feature flag are all
implemented and accepted. Do not adopt the D3 image itself as a production
artifact, do not enable screenshot analysis, and do not search for another OCR
engine from this result.

## Verification summary

- Packaging/harness tests: 8 passed.
- Ruff format/lint: clean.
- strict mypy: clean.
- two clean source builds: completed.
- build hashes: all source/model/license checks passed.
- normalized runtime reproducibility: exact.
- safe authored OCR regression: 14/14, 0.9616793942636639, 6/7.
- OS/container offline proof: passed.
- forced timeout cleanup: passed; container absent.
- runtime SBOM/notices: complete for measured closure.
- dependency locks/product locks: unchanged.
- Sprint 3 private data/B1/Role-B: untouched.
