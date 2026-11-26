# Sprint 4B-P — Physical Android Camera / Backend QR Proof

Date: 2026-08-16

Starting commit: `eb69970cbb741ab97b09d95c43224ea9054a412e`

Scope: physical-device acceptance gate only; no product integration

## Decision

**PHYSICAL_DEVICE_GATE_PENDING**

The Android Debug Bridge started successfully, but `adb devices -l` returned
no attached device. The approved checkpoint requires a physical Android 24+
device and explicitly prohibits substituting an emulator. Testing therefore
stopped at the entry gate.

The D2 camera architecture remains **TECHNICALLY_QUALIFIED** and is not
permanently rejected. No full Sprint 4B work is authorized by this result.

## Required completion fields

1. **Physical-device status:** no physical Android device available;
   `PHYSICAL_DEVICE_GATE_PENDING`.
2. **Device Android/API information:** unavailable because no device was
   attached. No serial number or other device identifier was collected.
3. **Permission result:** not run on-device. The D2 built-APK result remains
   Camera as the only newly required sensitive permission.
4. **Frame persistence/privacy result:** not run on-device. No physical frame
   was captured and no image was created by this checkpoint.
5. **Orientation result:** not measured.
6. **Capture sizes/bytes:** not measured.
7. **QR corpus results:** not run.
8. **Backend decode-success result:** not measured from a physical capture.
9. **Camera/upload equivalence:** not measured.
10. **Lifecycle result:** not run on-device; only the accepted D2 automated
    state-machine evidence remains available.
11. **Manual Scan UX result:** not measured.
12. **Physical latency:** not measured.
13. **Build/signature result:** no new build was necessary or permitted after
    the physical entry gate failed. The accepted D2 debug build and APK v2
    verification remain the current software evidence.
14. **Classification:** `PHYSICAL_DEVICE_GATE_PENDING`.
15. **Blocker:** at least one physical Android 24+ device is required.
16. **Recommendation for full 4B:** do not authorize full 4B yet. Resume only
    when a suitable physical device is available, then execute the frozen D2
    camera `0.12.0+2` / CameraX `0.7.4+5` protocol without dependency upgrades
    or local QR decoding.

## Boundaries preserved

- No emulator was started.
- No camera/scanner dependency was added to product locks.
- No alternative QR package was evaluated.
- No `takePicture()` path was used.
- No product source, detector behavior, API, or result contract changed.
- Sprint 3 B1, empirical artifacts, Role-B, private databases, and the
  September 10, 2026 retention deadline were untouched.
