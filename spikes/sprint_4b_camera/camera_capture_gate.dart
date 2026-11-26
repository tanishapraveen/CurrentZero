import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

const cameraProbeMaxEncodedBytes = 8 * 1024 * 1024;
const cameraProbeMaxAxis = 8192;
const cameraProbeMaxPixels = 20000000;

enum CameraProbeState {
  permissionNotRequested,
  initializing,
  preview,
  capturing,
  uploading,
  success,
  permissionDenied,
  permissionPermanentlyDenied,
  resumeRequired,
  failure,
  closed,
}

enum CameraProbePermission { granted, denied, permanentlyDenied }

final class CapturedQrFrame {
  CapturedQrFrame({
    required this.bytes,
    required this.width,
    required this.height,
    required this.mediaType,
    required this.orientationNormalized,
    required this.usedTemporaryFile,
  });

  final Uint8List bytes;
  final int width;
  final int height;
  final String mediaType;
  final bool orientationNormalized;
  final bool usedTemporaryFile;

  void clear() => bytes.fillRange(0, bytes.length, 0);
}

abstract interface class CameraProbePort {
  Future<CameraProbePermission> requestPermissionAndInitialize();

  Widget buildPreview();

  Future<CapturedQrFrame> captureOneFrame();

  Future<void> disposeCamera();
}

abstract interface class QrProbeGateway {
  Future<String> submit(CapturedQrFrame frame);
}

final class CameraCaptureGate extends ChangeNotifier {
  CameraCaptureGate(this._camera, this._gateway);

  final CameraProbePort _camera;
  final QrProbeGateway _gateway;

  CameraProbeState _state = CameraProbeState.permissionNotRequested;
  String? _message;
  String? _analysisId;
  CapturedQrFrame? _activeFrame;
  bool _requestInFlight = false;
  bool _disposed = false;
  int _generation = 0;

  CameraProbeState get state => _state;
  String? get message => _message;
  String? get analysisId => _analysisId;
  bool get requestInFlight => _requestInFlight;
  bool get scanEnabled =>
      _state == CameraProbeState.preview && !_requestInFlight;
  Widget buildPreview() => _camera.buildPreview();

  Future<void> open() async {
    if (_disposed ||
        _requestInFlight ||
        _state == CameraProbeState.initializing) {
      return;
    }
    final operation = ++_generation;
    _state = CameraProbeState.initializing;
    _message = null;
    _analysisId = null;
    notifyListeners();
    try {
      final permission = await _camera.requestPermissionAndInitialize();
      if (!_isCurrent(operation)) {
        await _camera.disposeCamera();
        return;
      }
      _state = switch (permission) {
        CameraProbePermission.granted => CameraProbeState.preview,
        CameraProbePermission.denied => CameraProbeState.permissionDenied,
        CameraProbePermission.permanentlyDenied =>
          CameraProbeState.permissionPermanentlyDenied,
      };
      _message = switch (permission) {
        CameraProbePermission.granted => null,
        CameraProbePermission.denied =>
          'Camera permission was denied. You can still upload a QR image.',
        CameraProbePermission.permanentlyDenied =>
          'Camera permission is blocked in system settings. You can still upload a QR image.',
      };
    } on Object {
      if (!_isCurrent(operation)) {
        return;
      }
      _state = CameraProbeState.failure;
      _message = 'The camera could not start. You can still upload a QR image.';
      await _camera.disposeCamera();
    }
    if (_isCurrent(operation)) {
      notifyListeners();
    }
  }

  Future<bool> scan() async {
    if (!scanEnabled) {
      return false;
    }
    final operation = _generation;
    _requestInFlight = true;
    _state = CameraProbeState.capturing;
    _message = null;
    notifyListeners();
    CapturedQrFrame? frame;
    try {
      frame = await _camera.captureOneFrame();
      _activeFrame = frame;
      _validate(frame);
      if (!_isCurrent(operation)) {
        return true;
      }
      _state = CameraProbeState.uploading;
      notifyListeners();
      final analysisId = await _gateway.submit(frame);
      if (!_isCurrent(operation)) {
        return true;
      }
      _analysisId = analysisId;
      _state = CameraProbeState.success;
      _message = 'The backend accepted the captured image.';
    } on Object {
      if (_isCurrent(operation)) {
        _state = CameraProbeState.failure;
        _message =
            'The capture could not be analyzed. Try again or upload an image.';
      }
    } finally {
      frame?.clear();
      if (identical(_activeFrame, frame)) {
        _activeFrame = null;
      }
      _requestInFlight = false;
      if (_isCurrent(operation)) {
        notifyListeners();
      }
    }
    return true;
  }

  Future<bool> submitUploadedFrame(CapturedQrFrame frame) async {
    if (_disposed || _requestInFlight) {
      frame.clear();
      return false;
    }
    final operation = _generation;
    _requestInFlight = true;
    _activeFrame = frame;
    _state = CameraProbeState.uploading;
    _message = null;
    notifyListeners();
    try {
      _validate(frame);
      final analysisId = await _gateway.submit(frame);
      if (_isCurrent(operation)) {
        _analysisId = analysisId;
        _state = CameraProbeState.success;
        _message = 'The backend accepted the uploaded image.';
      }
    } on Object {
      if (_isCurrent(operation)) {
        _state = CameraProbeState.failure;
        _message = 'The image could not be analyzed. Try another PNG or JPEG.';
      }
    } finally {
      frame.clear();
      if (identical(_activeFrame, frame)) {
        _activeFrame = null;
      }
      _requestInFlight = false;
      if (_isCurrent(operation)) {
        notifyListeners();
      }
    }
    return true;
  }

  Future<void> close() async {
    if (_disposed) {
      return;
    }
    ++_generation;
    _activeFrame?.clear();
    _activeFrame = null;
    _state = CameraProbeState.closed;
    _message = null;
    _analysisId = null;
    notifyListeners();
    await _camera.disposeCamera();
  }

  Future<void> handleLifecycle(AppLifecycleState lifecycleState) async {
    if (_disposed) {
      return;
    }
    if (lifecycleState == AppLifecycleState.resumed) {
      if (_state == CameraProbeState.resumeRequired) {
        notifyListeners();
      }
      return;
    }
    if (lifecycleState == AppLifecycleState.inactive ||
        lifecycleState == AppLifecycleState.paused ||
        lifecycleState == AppLifecycleState.detached ||
        lifecycleState == AppLifecycleState.hidden) {
      ++_generation;
      _activeFrame?.clear();
      _activeFrame = null;
      _state = CameraProbeState.resumeRequired;
      _message =
          'Camera stopped in the background. Reopen it when you are ready.';
      notifyListeners();
      await _camera.disposeCamera();
    }
  }

  bool _isCurrent(int operation) => !_disposed && operation == _generation;

  void _validate(CapturedQrFrame frame) {
    if (frame.bytes.isEmpty ||
        frame.bytes.length > cameraProbeMaxEncodedBytes) {
      throw const FormatException(
        'encoded image is outside the allowed boundary',
      );
    }
    if (frame.width <= 0 ||
        frame.height <= 0 ||
        frame.width > cameraProbeMaxAxis ||
        frame.height > cameraProbeMaxAxis ||
        frame.width * frame.height > cameraProbeMaxPixels) {
      throw const FormatException(
        'image dimensions are outside the allowed boundary',
      );
    }
    if (frame.mediaType != 'image/png' && frame.mediaType != 'image/jpeg') {
      throw const FormatException('only PNG and JPEG are accepted');
    }
    if (frame.usedTemporaryFile) {
      throw const FormatException(
        'camera capture must not use a temporary file',
      );
    }
  }

  @override
  void dispose() {
    if (_disposed) {
      return;
    }
    _disposed = true;
    ++_generation;
    _activeFrame?.clear();
    _activeFrame = null;
    unawaited(_camera.disposeCamera());
    super.dispose();
  }
}
