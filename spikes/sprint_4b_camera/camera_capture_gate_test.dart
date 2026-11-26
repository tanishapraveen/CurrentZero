import 'dart:async';
import 'dart:typed_data';

import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';

import 'camera_capture_gate.dart';

void main() {
  test('permission is not requested before explicit open', () {
    final camera = _FakeCamera();
    final gate = CameraCaptureGate(camera, _FakeGateway());

    expect(gate.state, CameraProbeState.permissionNotRequested);
    expect(camera.initializeCalls, 0);
  });

  test(
    'granted, denied, permanently denied, and init failure are typed',
    () async {
      for (final permission in CameraProbePermission.values) {
        final camera = _FakeCamera(permission: permission);
        final gate = CameraCaptureGate(camera, _FakeGateway());
        await gate.open();
        expect(gate.state, switch (permission) {
          CameraProbePermission.granted => CameraProbeState.preview,
          CameraProbePermission.denied => CameraProbeState.permissionDenied,
          CameraProbePermission.permanentlyDenied =>
            CameraProbeState.permissionPermanentlyDenied,
        });
      }

      final failingCamera = _FakeCamera(
        initializationError: StateError('camera'),
      );
      final gate = CameraCaptureGate(failingCamera, _FakeGateway());
      await gate.open();
      expect(gate.state, CameraProbeState.failure);
      expect(failingCamera.disposeCalls, 1);
    },
  );

  test('only one capture and upload can be in flight', () async {
    final camera = _FakeCamera();
    final gateway = _FakeGateway(waitForRelease: true);
    final gate = CameraCaptureGate(camera, gateway);
    await gate.open();

    final first = gate.scan();
    await gateway.started.future;
    final second = await gate.scan();

    expect(second, isFalse);
    expect(camera.captureCalls, 1);
    expect(gateway.submitCalls, 1);
    gateway.release.complete();
    expect(await first, isTrue);
    expect(gate.state, CameraProbeState.success);
    expect(camera.lastFrame!.bytes, everyElement(0));
  });

  test('bytes are cleared after upload failure', () async {
    final camera = _FakeCamera();
    final gate = CameraCaptureGate(
      camera,
      _FakeGateway(error: StateError('offline')),
    );
    await gate.open();

    await gate.scan();

    expect(gate.state, CameraProbeState.failure);
    expect(camera.lastFrame!.bytes, everyElement(0));
    expect(gate.requestInFlight, isFalse);
  });

  test(
    'close clears bytes immediately and ignores an in-flight result',
    () async {
      final camera = _FakeCamera();
      final gateway = _FakeGateway(waitForRelease: true);
      final gate = CameraCaptureGate(camera, gateway);
      await gate.open();
      final scan = gate.scan();
      await gateway.started.future;

      await gate.close();

      expect(gate.state, CameraProbeState.closed);
      expect(camera.lastFrame!.bytes, everyElement(0));
      gateway.release.complete();
      await scan;
      expect(gate.state, CameraProbeState.closed);
      expect(gate.analysisId, isNull);
    },
  );

  test(
    'background disposes camera and resume requires explicit reopen',
    () async {
      final camera = _FakeCamera();
      final gate = CameraCaptureGate(camera, _FakeGateway());
      await gate.open();

      await gate.handleLifecycle(AppLifecycleState.paused);
      await gate.handleLifecycle(AppLifecycleState.resumed);

      expect(gate.state, CameraProbeState.resumeRequired);
      expect(camera.disposeCalls, 1);
      expect(camera.initializeCalls, 1);
      await gate.open();
      expect(gate.state, CameraProbeState.preview);
      expect(camera.initializeCalls, 2);
    },
  );

  test(
    'repeated open and close cycles dispose every initialized camera',
    () async {
      final camera = _FakeCamera();
      final gate = CameraCaptureGate(camera, _FakeGateway());

      for (var index = 0; index < 3; index += 1) {
        await gate.open();
        expect(gate.state, CameraProbeState.preview);
        await gate.close();
        expect(gate.state, CameraProbeState.closed);
      }

      expect(camera.initializeCalls, 3);
      expect(camera.disposeCalls, 3);
    },
  );

  test('invalid and temp-file frames are rejected and cleared', () async {
    final frames = <CapturedQrFrame>[
      _makeFrame(width: 9000),
      _makeFrame(mediaType: 'application/octet-stream'),
      _makeFrame(usedTemporaryFile: true),
    ];
    for (final frame in frames) {
      final camera = _FakeCamera(frame: frame);
      final gateway = _FakeGateway();
      final gate = CameraCaptureGate(camera, gateway);
      await gate.open();

      await gate.scan();

      expect(gate.state, CameraProbeState.failure);
      expect(frame.bytes, everyElement(0));
      expect(gateway.submitCalls, 0);
    }
  });
}

CapturedQrFrame _makeFrame({
  int width = 800,
  int height = 600,
  String mediaType = 'image/png',
  bool usedTemporaryFile = false,
}) => CapturedQrFrame(
  bytes: Uint8List.fromList(<int>[1, 2, 3, 4]),
  width: width,
  height: height,
  mediaType: mediaType,
  orientationNormalized: true,
  usedTemporaryFile: usedTemporaryFile,
);

final class _FakeCamera implements CameraProbePort {
  _FakeCamera({
    this.permission = CameraProbePermission.granted,
    this.initializationError,
    CapturedQrFrame? frame,
  }) : _configuredFrame = frame;

  final CameraProbePermission permission;
  final Object? initializationError;
  final CapturedQrFrame? _configuredFrame;
  int initializeCalls = 0;
  int captureCalls = 0;
  int disposeCalls = 0;
  CapturedQrFrame? lastFrame;

  @override
  Future<CameraProbePermission> requestPermissionAndInitialize() async {
    initializeCalls += 1;
    if (initializationError case final error?) {
      throw error;
    }
    return permission;
  }

  @override
  Widget buildPreview() => const SizedBox();

  @override
  Future<CapturedQrFrame> captureOneFrame() async {
    captureCalls += 1;
    lastFrame = _configuredFrame ?? _frameFactory();
    return lastFrame!;
  }

  CapturedQrFrame _frameFactory() => _makeFrame();

  @override
  Future<void> disposeCamera() async {
    disposeCalls += 1;
  }
}

final class _FakeGateway implements QrProbeGateway {
  _FakeGateway({this.waitForRelease = false, this.error});

  final bool waitForRelease;
  final Object? error;
  final Completer<void> started = Completer<void>();
  final Completer<void> release = Completer<void>();
  int submitCalls = 0;

  @override
  Future<String> submit(CapturedQrFrame frame) async {
    submitCalls += 1;
    if (!started.isCompleted) {
      started.complete();
    }
    if (waitForRelease) {
      await release.future;
    }
    if (error case final value?) {
      throw value;
    }
    return '00000000-0000-4000-8000-000000000001';
  }
}
