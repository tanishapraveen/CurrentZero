/// Isolated Sprint 4B-D frame and one-in-flight state prototype.
///
/// This file is not imported by the application. It intentionally knows
/// nothing about detector results and never accepts a decoded QR value as the
/// authoritative submission.
library;

import 'dart:typed_data';

enum ProbePermission { notRequested, granted, denied, permanentlyDenied }

enum ProbeCameraState {
  inactive,
  active,
  paused,
  backgrounded,
  unavailable,
  busy,
  disposed,
}

enum ProbeDetectionDisposition {
  accepted,
  duplicate,
  submissionInFlight,
  scannerInactive,
}

/// A defensive in-memory copy matching the existing backend QR image limits.
final class BoundedJpegFrame {
  BoundedJpegFrame._(this.bytes, this.width, this.height);

  static const int maxBytes = 5 * 1024 * 1024;
  static const int maxAxis = 4096;
  static const int maxPixels = 16000000;
  static const String mediaType = 'image/jpeg';
  static const String backendFilename = 'live-qr-capture.jpg';

  factory BoundedJpegFrame.copyFrom(
    Uint8List source, {
    required int width,
    required int height,
  }) {
    if (source.length < 3 ||
        source.length > maxBytes ||
        source[0] != 0xff ||
        source[1] != 0xd8 ||
        source[2] != 0xff) {
      throw const FormatException('frame must be a bounded JPEG');
    }
    if (width <= 0 ||
        height <= 0 ||
        width > maxAxis ||
        height > maxAxis ||
        width * height > maxPixels) {
      throw const FormatException('frame dimensions exceed backend limits');
    }
    return BoundedJpegFrame._(Uint8List.fromList(source), width, height);
  }

  final Uint8List bytes;
  final int width;
  final int height;

  void clear() => bytes.fillRange(0, bytes.length, 0);
}

/// Stores only an opaque, process-local candidate fingerprint for deduping.
/// The frame, not the decoded value, is the eventual backend submission.
final class LiveQrSubmissionGate {
  ProbePermission permission = ProbePermission.notRequested;
  ProbeCameraState cameraState = ProbeCameraState.inactive;

  bool get hasSubmissionInFlight => _submissionInFlight;
  bool get hasCandidateMemory => _candidateFingerprint != null;
  BoundedJpegFrame? get acceptedFrame => _acceptedFrame;

  bool _submissionInFlight = false;
  int? _candidateFingerprint;
  BoundedJpegFrame? _acceptedFrame;

  void updatePermission(ProbePermission value) {
    _ensureNotDisposed();
    permission = value;
    if (value != ProbePermission.granted) {
      _clearTransientState();
      cameraState = ProbeCameraState.inactive;
    }
  }

  bool activate() {
    _ensureNotDisposed();
    if (permission != ProbePermission.granted ||
        cameraState == ProbeCameraState.unavailable ||
        cameraState == ProbeCameraState.busy) {
      return false;
    }
    cameraState = ProbeCameraState.active;
    return true;
  }

  void markUnavailable() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.unavailable;
  }

  void markBusy() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.busy;
  }

  ProbeDetectionDisposition detect({
    required int candidateFingerprint,
    required BoundedJpegFrame frame,
  }) {
    _ensureNotDisposed();
    if (_candidateFingerprint == candidateFingerprint) {
      frame.clear();
      return ProbeDetectionDisposition.duplicate;
    }
    if (_submissionInFlight) {
      frame.clear();
      return ProbeDetectionDisposition.submissionInFlight;
    }
    if (cameraState != ProbeCameraState.active) {
      frame.clear();
      return ProbeDetectionDisposition.scannerInactive;
    }

    _candidateFingerprint = candidateFingerprint;
    _acceptedFrame = frame;
    _submissionInFlight = true;
    cameraState = ProbeCameraState.paused;
    return ProbeDetectionDisposition.accepted;
  }

  /// Creates the final short-lived copy that an eventual gateway may encode.
  Uint8List copyAcceptedFrameForSubmission() {
    _ensureNotDisposed();
    final frame = _acceptedFrame;
    if (!_submissionInFlight || frame == null) {
      throw StateError('there is no accepted frame');
    }
    return Uint8List.fromList(frame.bytes);
  }

  void completeSubmission() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.paused;
  }

  void cancelSubmission() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.paused;
  }

  void pause() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.paused;
  }

  void background() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.backgrounded;
  }

  /// Resume never silently reactivates the camera; a new user-visible start is
  /// required through [activate].
  void resume() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.paused;
  }

  void navigationAway() {
    _ensureNotDisposed();
    _clearTransientState();
    cameraState = ProbeCameraState.inactive;
  }

  void dispose() {
    if (cameraState == ProbeCameraState.disposed) {
      return;
    }
    _clearTransientState();
    cameraState = ProbeCameraState.disposed;
  }

  void _clearTransientState() {
    _acceptedFrame?.clear();
    _acceptedFrame = null;
    _candidateFingerprint = null;
    _submissionInFlight = false;
  }

  void _ensureNotDisposed() {
    if (cameraState == ProbeCameraState.disposed) {
      throw StateError('live QR gate is disposed');
    }
  }
}
