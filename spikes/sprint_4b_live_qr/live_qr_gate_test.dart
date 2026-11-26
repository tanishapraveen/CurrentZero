import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';

import 'live_qr_gate.dart';

Uint8List _jpeg([int marker = 4]) =>
    Uint8List.fromList(<int>[0xff, 0xd8, 0xff, marker]);

BoundedJpegFrame _frame([int marker = 4]) =>
    BoundedJpegFrame.copyFrom(_jpeg(marker), width: 1280, height: 720);

void main() {
  test(
    'frame matches the existing backend bounds and is defensively copied',
    () {
      final source = _jpeg();
      final frame = BoundedJpegFrame.copyFrom(source, width: 1280, height: 720);
      source[0] = 0;

      expect(frame.bytes.sublist(0, 3), <int>[0xff, 0xd8, 0xff]);
      expect(BoundedJpegFrame.mediaType, 'image/jpeg');
      expect(BoundedJpegFrame.backendFilename, endsWith('.jpg'));
      expect(BoundedJpegFrame.maxBytes, 5 * 1024 * 1024);
      expect(BoundedJpegFrame.maxAxis, 4096);
      expect(BoundedJpegFrame.maxPixels, 16000000);
    },
  );

  test('invalid signature, size, and dimensions are rejected', () {
    expect(
      () => BoundedJpegFrame.copyFrom(
        Uint8List.fromList(<int>[0x89, 0x50, 0x4e, 0x47]),
        width: 100,
        height: 100,
      ),
      throwsFormatException,
    );
    expect(
      () => BoundedJpegFrame.copyFrom(
        Uint8List(BoundedJpegFrame.maxBytes + 1)
          ..setRange(0, 3, <int>[0xff, 0xd8, 0xff]),
        width: 100,
        height: 100,
      ),
      throwsFormatException,
    );
    expect(
      () => BoundedJpegFrame.copyFrom(_jpeg(), width: 4096, height: 4096),
      throwsFormatException,
    );
  });

  test('permission and camera failure states cannot submit', () {
    final gate = LiveQrSubmissionGate();
    expect(gate.activate(), isFalse);
    gate.updatePermission(ProbePermission.denied);
    expect(gate.activate(), isFalse);
    gate.updatePermission(ProbePermission.permanentlyDenied);
    expect(gate.activate(), isFalse);

    gate.updatePermission(ProbePermission.granted);
    gate.markUnavailable();
    expect(gate.activate(), isFalse);
    gate.updatePermission(ProbePermission.granted);
    gate.markBusy();
    expect(gate.activate(), isFalse);
  });

  test('only one frame can be submitted and ignored frames are cleared', () {
    final gate = LiveQrSubmissionGate()
      ..updatePermission(ProbePermission.granted);
    expect(gate.activate(), isTrue);
    final accepted = _frame();
    expect(
      gate.detect(candidateFingerprint: 42, frame: accepted),
      ProbeDetectionDisposition.accepted,
    );
    expect(gate.hasSubmissionInFlight, isTrue);
    expect(gate.copyAcceptedFrameForSubmission(), accepted.bytes);

    final rapidRepeat = _frame(5);
    expect(
      gate.detect(candidateFingerprint: 42, frame: rapidRepeat),
      ProbeDetectionDisposition.duplicate,
    );
    expect(rapidRepeat.bytes, everyElement(0));

    final differentWhileBusy = _frame(6);
    expect(
      gate.detect(candidateFingerprint: 43, frame: differentWhileBusy),
      ProbeDetectionDisposition.submissionInFlight,
    );
    expect(differentWhileBusy.bytes, everyElement(0));

    gate.completeSubmission();
    expect(gate.hasSubmissionInFlight, isFalse);
    expect(gate.hasCandidateMemory, isFalse);
    expect(accepted.bytes, everyElement(0));
  });

  test(
    'pause, background, navigation, cancellation and disposal clear data',
    () {
      final gate = LiveQrSubmissionGate()
        ..updatePermission(ProbePermission.granted);
      for (final action in <void Function()>[
        gate.pause,
        gate.background,
        gate.resume,
        gate.navigationAway,
        gate.cancelSubmission,
        gate.completeSubmission,
      ]) {
        expect(gate.activate(), isTrue);
        final frame = _frame();
        gate.detect(candidateFingerprint: 9, frame: frame);
        action();
        expect(gate.hasSubmissionInFlight, isFalse);
        expect(gate.hasCandidateMemory, isFalse);
        expect(frame.bytes, everyElement(0));
        expect(gate.cameraState, isNot(ProbeCameraState.active));
      }

      expect(gate.activate(), isTrue);
      final frame = _frame();
      gate.detect(candidateFingerprint: 10, frame: frame);
      gate.dispose();
      expect(gate.cameraState, ProbeCameraState.disposed);
      expect(frame.bytes, everyElement(0));
      expect(gate.activate, throwsStateError);
    },
  );

  test('resume requires explicit activation', () {
    final gate = LiveQrSubmissionGate()
      ..updatePermission(ProbePermission.granted)
      ..activate()
      ..background()
      ..resume();

    expect(gate.cameraState, ProbeCameraState.paused);
    final ignored = _frame();
    expect(
      gate.detect(candidateFingerprint: 11, frame: ignored),
      ProbeDetectionDisposition.scannerInactive,
    );
    expect(ignored.bytes, everyElement(0));
  });
}
