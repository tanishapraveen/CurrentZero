import 'dart:typed_data';
import 'dart:ui';

import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_scanner/mobile_scanner.dart';

import 'live_qr_gate.dart';
import 'mobile_scanner_probe.dart';

void main() {
  test('controller is QR-only, manual-start, and returns an image', () async {
    final controller = buildAndroidProbeController();
    expect(controller.autoStart, isFalse);
    expect(controller.cameraResolution, const Size(1280, 720));
    expect(controller.detectionSpeed, DetectionSpeed.noDuplicates);
    expect(controller.formats, const <BarcodeFormat>[BarcodeFormat.qrCode]);
    expect(controller.returnImage, isTrue);
    expect(controller.facing, CameraFacing.back);
    expect(controller.torchEnabled, isFalse);
    expect(controller.autoZoom, isFalse);
    await controller.dispose();
  });

  test(
    'capture yields a backend-compatible image, not trusted decoded input',
    () {
      final capture = BarcodeCapture(
        barcodes: const <Barcode>[
          Barcode(
            format: BarcodeFormat.qrCode,
            rawValue: 'https://example.com/help',
          ),
        ],
        image: Uint8List.fromList(<int>[0xff, 0xd8, 0xff, 0xd9]),
        size: const Size(1280, 720),
      );

      final candidate = candidateFromCapture(capture);
      expect(candidate.frame.bytes, capture.image);
      expect(candidate.frame.bytes, isNot(same(capture.image)));
      expect(candidate.frame.width, 1280);
      expect(candidate.frame.height, 720);
      expect(BoundedJpegFrame.mediaType, 'image/jpeg');
      expect(candidate.candidateFingerprint, isNot(0));
    },
  );

  test('missing image and non-QR detections fail closed', () {
    expect(
      () => candidateFromCapture(
        const BarcodeCapture(
          barcodes: <Barcode>[
            Barcode(format: BarcodeFormat.qrCode, rawValue: 'example.com'),
          ],
          size: Size(640, 480),
        ),
      ),
      throwsFormatException,
    );
    expect(
      () => candidateFromCapture(
        BarcodeCapture(
          barcodes: const <Barcode>[
            Barcode(format: BarcodeFormat.code128, rawValue: 'example'),
          ],
          image: Uint8List.fromList(<int>[0xff, 0xd8, 0xff, 0xd9]),
          size: const Size(640, 480),
        ),
      ),
      throwsFormatException,
    );
  });
}
