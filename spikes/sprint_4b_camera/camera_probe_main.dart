import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';

import 'camera_capture_gate.dart';
import 'core/network/analysis_api_client.dart';
import 'features/qr_analysis/data/qr_analysis_api.dart';
import 'features/qr_analysis/domain/qr_models.dart';

const _cameraFrameMaxPixels = 4 * 1024 * 1024;
const _cameraFrameMaxRawBytes = 12 * 1024 * 1024;
const _cameraFrameTimeout = Duration(seconds: 3);
const _apiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://10.0.2.2:8000',
);

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const CameraQrProbeApp());
}

final class CameraQrProbeApp extends StatelessWidget {
  const CameraQrProbeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFFFFCE3A),
          brightness: Brightness.dark,
        ),
      ),
      home: const CameraQrProbePage(),
    );
  }
}

final class CameraQrProbePage extends StatefulWidget {
  const CameraQrProbePage({super.key});

  @override
  State<CameraQrProbePage> createState() => _CameraQrProbePageState();
}

final class _CameraQrProbePageState extends State<CameraQrProbePage>
    with WidgetsBindingObserver {
  late final OfficialCameraStreamPort _camera;
  late final CameraCaptureGate _gate;
  late final http.Client _httpClient;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _httpClient = http.Client();
    _camera = OfficialCameraStreamPort();
    final apiClient = AnalysisApiClient(
      client: _httpClient,
      baseUri: Uri.parse(_apiBaseUrl),
    );
    _gate = CameraCaptureGate(
      _camera,
      ExistingQrBackendGateway(HttpQrAnalysisGateway(apiClient)),
    )..addListener(_refresh);
  }

  void _refresh() {
    if (mounted) {
      setState(() {});
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    unawaited(_gate.handleLifecycle(state));
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _gate
      ..removeListener(_refresh)
      ..dispose();
    _httpClient.close();
    super.dispose();
  }

  Future<void> _pickImage() async {
    final picked = await ImagePicker().pickImage(source: ImageSource.gallery);
    if (picked == null) {
      return;
    }
    final bytes = await picked.readAsBytes();
    if (bytes.isEmpty || bytes.length > cameraProbeMaxEncodedBytes) {
      bytes.fillRange(0, bytes.length, 0);
      return;
    }
    final extension = picked.name.split('.').last.toLowerCase();
    final mediaType = switch (extension) {
      'png' => 'image/png',
      'jpg' || 'jpeg' => 'image/jpeg',
      _ => null,
    };
    if (mediaType == null) {
      bytes.fillRange(0, bytes.length, 0);
      return;
    }
    final codec = await ui.instantiateImageCodec(bytes);
    final frameInfo = await codec.getNextFrame();
    final width = frameInfo.image.width;
    final height = frameInfo.image.height;
    frameInfo.image.dispose();
    codec.dispose();
    await _gate.submitUploadedFrame(
      CapturedQrFrame(
        bytes: bytes,
        width: width,
        height: height,
        mediaType: mediaType,
        orientationNormalized: true,
        usedTemporaryFile: false,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final state = _gate.state;
    final previewVisible =
        state == CameraProbeState.preview ||
        state == CameraProbeState.capturing ||
        state == CameraProbeState.uploading;
    return Scaffold(
      appBar: AppBar(title: const Text('Backend QR camera probe')),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: <Widget>[
              Expanded(
                child: previewVisible
                    ? Stack(
                        fit: StackFit.expand,
                        children: <Widget>[
                          ClipRRect(
                            borderRadius: BorderRadius.circular(20),
                            child: _gate.buildPreview(),
                          ),
                          const IgnorePointer(child: _ScanGuide()),
                        ],
                      )
                    : _StatePanel(state: state, message: _gate.message),
              ),
              const SizedBox(height: 16),
              if (state == CameraProbeState.permissionNotRequested ||
                  state == CameraProbeState.closed ||
                  state == CameraProbeState.resumeRequired ||
                  state == CameraProbeState.permissionDenied ||
                  state == CameraProbeState.permissionPermanentlyDenied ||
                  state == CameraProbeState.failure)
                FilledButton.icon(
                  onPressed: _gate.requestInFlight ? null : _gate.open,
                  icon: const Icon(Icons.camera_alt_outlined),
                  label: const Text('Open camera'),
                ),
              if (previewVisible)
                Row(
                  children: <Widget>[
                    Expanded(
                      child: FilledButton.icon(
                        onPressed: _gate.scanEnabled ? _gate.scan : null,
                        icon: const Icon(Icons.qr_code_scanner),
                        label: const Text('Scan QR'),
                      ),
                    ),
                    const SizedBox(width: 12),
                    OutlinedButton(
                      onPressed: _gate.requestInFlight ? null : _gate.close,
                      child: const Text('Close'),
                    ),
                  ],
                ),
              const SizedBox(height: 8),
              TextButton.icon(
                onPressed: _gate.requestInFlight ? null : _pickImage,
                icon: const Icon(Icons.image_outlined),
                label: const Text('Use image upload instead'),
              ),
              if (_gate.analysisId case final analysisId?)
                Text('Backend response: ${analysisId.substring(0, 8)}…'),
            ],
          ),
        ),
      ),
    );
  }
}

final class _ScanGuide extends StatelessWidget {
  const _ScanGuide();

  @override
  Widget build(BuildContext context) {
    return Center(
      child: AspectRatio(
        aspectRatio: 1,
        child: Container(
          margin: const EdgeInsets.all(44),
          decoration: BoxDecoration(
            border: Border.all(color: const Color(0xFFFFCE3A), width: 3),
            borderRadius: BorderRadius.circular(24),
          ),
          alignment: Alignment.bottomCenter,
          child: const Padding(
            padding: EdgeInsets.all(12),
            child: DecoratedBox(
              decoration: BoxDecoration(color: Color(0xB3000000)),
              child: Padding(
                padding: EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                child: Text('Center one QR code, then tap Scan QR'),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

final class _StatePanel extends StatelessWidget {
  const _StatePanel({required this.state, required this.message});

  final CameraProbeState state;
  final String? message;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Semantics(
        liveRegion: true,
        child: Text(
          message ??
              switch (state) {
                CameraProbeState.permissionNotRequested =>
                  'Camera permission is requested only after Open camera.',
                CameraProbeState.initializing => 'Starting the camera…',
                CameraProbeState.success => 'The backend accepted the image.',
                _ => 'Camera is not active.',
              },
          textAlign: TextAlign.center,
        ),
      ),
    );
  }
}

final class ExistingQrBackendGateway implements QrProbeGateway {
  const ExistingQrBackendGateway(this._gateway);

  final QrAnalysisGateway _gateway;

  @override
  Future<String> submit(CapturedQrFrame frame) async {
    final response = await _gateway.analyzeQr(
      QrSubmission(
        image: SelectedQrImage(
          filename: 'camera-capture.png',
          mediaType: frame.mediaType,
          bytes: frame.bytes,
        ),
      ),
    );
    return response.analysisId;
  }
}

final class OfficialCameraStreamPort implements CameraProbePort {
  CameraController? _controller;
  bool _acceptingFrame = false;

  @override
  Future<CameraProbePermission> requestPermissionAndInitialize() async {
    await disposeCamera();
    try {
      final cameras = await availableCameras();
      if (cameras.isEmpty) {
        throw StateError('No camera is available.');
      }
      final description = cameras.firstWhere(
        (camera) => camera.lensDirection == CameraLensDirection.back,
        orElse: () => cameras.first,
      );
      final controller = CameraController(
        description,
        ResolutionPreset.medium,
        enableAudio: false,
        imageFormatGroup: ImageFormatGroup.nv21,
      );
      _controller = controller;
      await controller.initialize();
      return CameraProbePermission.granted;
    } on CameraException catch (error) {
      await disposeCamera();
      return switch (error.code) {
        'CameraAccessDenied' => CameraProbePermission.denied,
        'CameraAccessDeniedWithoutPrompt' ||
        'CameraAccessRestricted' => CameraProbePermission.permanentlyDenied,
        _ => throw error,
      };
    }
  }

  @override
  Widget buildPreview() {
    final controller = _controller;
    if (controller == null || !controller.value.isInitialized) {
      return const SizedBox();
    }
    return CameraPreview(controller);
  }

  @override
  Future<CapturedQrFrame> captureOneFrame() async {
    final controller = _controller;
    if (controller == null || !controller.value.isInitialized) {
      throw StateError('Camera is not initialized.');
    }
    if (_acceptingFrame) {
      throw StateError('A frame is already being captured.');
    }
    _acceptingFrame = true;
    final completer = Completer<_OwnedRawFrame>();
    try {
      await controller.startImageStream((image) {
        if (!_acceptingFrame || completer.isCompleted) {
          return;
        }
        final rawBytes = image.planes.fold<int>(
          0,
          (total, plane) => total + plane.bytes.length,
        );
        if (image.width <= 0 ||
            image.height <= 0 ||
            image.width * image.height > _cameraFrameMaxPixels ||
            rawBytes > _cameraFrameMaxRawBytes) {
          completer.completeError(
            const FormatException('Raw camera frame exceeds the bound.'),
          );
          return;
        }
        completer.complete(
          _OwnedRawFrame(
            width: image.width,
            height: image.height,
            format: image.format.group,
            planes: image.planes
                .map(
                  (plane) => _OwnedPlane(
                    bytes: Uint8List.fromList(plane.bytes),
                    bytesPerRow: plane.bytesPerRow,
                    bytesPerPixel: plane.bytesPerPixel ?? 1,
                  ),
                )
                .toList(growable: false),
          ),
        );
      });
      final rawFrame = await completer.future.timeout(_cameraFrameTimeout);
      final rotation = _clockwiseRotation(
        controller.description.sensorOrientation,
        controller.value.deviceOrientation,
        controller.description.lensDirection,
      );
      try {
        return await _encodeNv21Png(rawFrame, rotation);
      } finally {
        rawFrame.clear();
      }
    } finally {
      _acceptingFrame = false;
      if (controller.value.isStreamingImages) {
        await controller.stopImageStream();
      }
    }
  }

  @override
  Future<void> disposeCamera() async {
    final controller = _controller;
    _controller = null;
    _acceptingFrame = false;
    if (controller == null) {
      return;
    }
    if (controller.value.isStreamingImages) {
      await controller.stopImageStream();
    }
    await controller.dispose();
  }
}

final class _OwnedPlane {
  const _OwnedPlane({
    required this.bytes,
    required this.bytesPerRow,
    required this.bytesPerPixel,
  });

  final Uint8List bytes;
  final int bytesPerRow;
  final int bytesPerPixel;

  void clear() => bytes.fillRange(0, bytes.length, 0);
}

final class _OwnedRawFrame {
  const _OwnedRawFrame({
    required this.width,
    required this.height,
    required this.format,
    required this.planes,
  });

  final int width;
  final int height;
  final ImageFormatGroup format;
  final List<_OwnedPlane> planes;

  void clear() {
    for (final plane in planes) {
      plane.clear();
    }
  }
}

int _clockwiseRotation(
  int sensorOrientation,
  DeviceOrientation orientation,
  CameraLensDirection lensDirection,
) {
  final deviceDegrees = switch (orientation) {
    DeviceOrientation.portraitUp => 0,
    DeviceOrientation.landscapeLeft => 90,
    DeviceOrientation.portraitDown => 180,
    DeviceOrientation.landscapeRight => 270,
  };
  if (lensDirection == CameraLensDirection.front) {
    return (sensorOrientation + deviceDegrees) % 360;
  }
  return (sensorOrientation - deviceDegrees + 360) % 360;
}

Future<CapturedQrFrame> _encodeNv21Png(
  _OwnedRawFrame frame,
  int rotation,
) async {
  if (frame.format != ImageFormatGroup.nv21 || frame.planes.length != 1) {
    throw const FormatException('The camera did not return bounded NV21 data.');
  }
  final source = frame.planes.single;
  final expectedBytes = frame.width * frame.height * 3 ~/ 2;
  if (source.bytesPerRow != frame.width ||
      source.bytes.length < expectedBytes) {
    throw const FormatException('The NV21 frame layout is unsupported.');
  }
  final rgba = Uint8List(frame.width * frame.height * 4);
  try {
    final frameSize = frame.width * frame.height;
    for (var y = 0; y < frame.height; y += 1) {
      for (var x = 0; x < frame.width; x += 1) {
        final yValue = source.bytes[y * frame.width + x] & 0xff;
        final uvIndex = frameSize + (y >> 1) * frame.width + (x & ~1);
        final v = (source.bytes[uvIndex] & 0xff) - 128;
        final u = (source.bytes[uvIndex + 1] & 0xff) - 128;
        final red = (yValue + 1.402 * v).round().clamp(0, 255);
        final green = (yValue - 0.344136 * u - 0.714136 * v).round().clamp(
          0,
          255,
        );
        final blue = (yValue + 1.772 * u).round().clamp(0, 255);
        final output = (y * frame.width + x) * 4;
        rgba[output] = red;
        rgba[output + 1] = green;
        rgba[output + 2] = blue;
        rgba[output + 3] = 255;
      }
    }
    final sourceImage = await _rgbaImage(rgba, frame.width, frame.height);
    try {
      final normalized = await _rotateImage(sourceImage, rotation);
      try {
        final data = await normalized.toByteData(
          format: ui.ImageByteFormat.png,
        );
        if (data == null) {
          throw StateError('PNG encoding failed.');
        }
        final bytes = data.buffer.asUint8List();
        return CapturedQrFrame(
          bytes: Uint8List.fromList(bytes),
          width: normalized.width,
          height: normalized.height,
          mediaType: 'image/png',
          orientationNormalized: true,
          usedTemporaryFile: false,
        );
      } finally {
        if (!identical(normalized, sourceImage)) {
          normalized.dispose();
        }
      }
    } finally {
      sourceImage.dispose();
    }
  } finally {
    rgba.fillRange(0, rgba.length, 0);
  }
}

Future<ui.Image> _rgbaImage(Uint8List rgba, int width, int height) async {
  final buffer = await ui.ImmutableBuffer.fromUint8List(rgba);
  final descriptor = ui.ImageDescriptor.raw(
    buffer,
    width: width,
    height: height,
    pixelFormat: ui.PixelFormat.rgba8888,
  );
  try {
    final codec = await descriptor.instantiateCodec();
    try {
      return (await codec.getNextFrame()).image;
    } finally {
      codec.dispose();
    }
  } finally {
    descriptor.dispose();
    buffer.dispose();
  }
}

Future<ui.Image> _rotateImage(ui.Image source, int degrees) async {
  if (degrees == 0) {
    return source;
  }
  if (degrees != 90 && degrees != 180 && degrees != 270) {
    throw const FormatException('Camera rotation must be a right angle.');
  }
  final swapAxes = degrees == 90 || degrees == 270;
  final outputWidth = swapAxes ? source.height : source.width;
  final outputHeight = swapAxes ? source.width : source.height;
  final recorder = ui.PictureRecorder();
  final canvas = ui.Canvas(recorder);
  canvas.translate(outputWidth / 2, outputHeight / 2);
  canvas.rotate(degrees * math.pi / 180);
  canvas.drawImage(
    source,
    ui.Offset(-source.width / 2, -source.height / 2),
    ui.Paint(),
  );
  final picture = recorder.endRecording();
  try {
    return await picture.toImage(outputWidth, outputHeight);
  } finally {
    picture.dispose();
  }
}
