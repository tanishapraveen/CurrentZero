/// Compile-only Sprint 4B-D adapter for mobile_scanner 7.4.0.
///
/// This source is tested only inside the disposable Android dependency copy.
/// It is not imported by the application and does not enable Web scanning.
library;

import 'dart:ui';

import 'package:mobile_scanner/mobile_scanner.dart';

import 'live_qr_gate.dart';

final class CapturedFrameCandidate {
  const CapturedFrameCandidate({
    required this.frame,
    required this.candidateFingerprint,
  });

  final BoundedJpegFrame frame;
  final int candidateFingerprint;
}

MobileScannerController buildAndroidProbeController() {
  return MobileScannerController(
    autoStart: false,
    cameraResolution: const Size(1280, 720),
    detectionSpeed: DetectionSpeed.noDuplicates,
    facing: CameraFacing.back,
    formats: const <BarcodeFormat>[BarcodeFormat.qrCode],
    returnImage: true,
    torchEnabled: false,
    invertImage: false,
    autoZoom: false,
  );
}

CapturedFrameCandidate candidateFromCapture(BarcodeCapture capture) {
  final image = capture.image;
  if (image == null) {
    throw const FormatException('scanner did not return a frame');
  }
  final value = capture.barcodes
      .where((barcode) => barcode.format == BarcodeFormat.qrCode)
      .map((barcode) => barcode.rawValue)
      .whereType<String>()
      .firstOrNull;
  if (value == null || value.isEmpty) {
    throw const FormatException('scanner did not return a QR candidate');
  }

  final width = capture.size.width.round();
  final height = capture.size.height.round();
  return CapturedFrameCandidate(
    frame: BoundedJpegFrame.copyFrom(image, width: width, height: height),
    candidateFingerprint: _fingerprint(value),
  );
}

/// Non-cryptographic, process-local duplicate key. It is not a detector input,
/// is never logged or persisted, and is cleared by [LiveQrSubmissionGate].
int _fingerprint(String value) {
  var hash = 0xcbf29ce484222325;
  for (final unit in value.codeUnits) {
    hash ^= unit;
    hash = (hash * 0x100000001b3) & 0x7fffffffffffffff;
  }
  return hash;
}
