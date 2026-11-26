import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/screenshot_analysis_api.dart';
import '../domain/screenshot_models.dart';

enum ScreenshotViewState { idle, selecting, ready, loading, success, failure }

abstract interface class ScreenshotImagePicker {
  Future<SelectedScreenshot?> pickImage();
}

final class ScreenshotAnalysisController extends ChangeNotifier {
  ScreenshotAnalysisController(this._gateway, this._picker);

  final ScreenshotAnalysisGateway _gateway;
  final ScreenshotImagePicker _picker;
  ScreenshotViewState _state = ScreenshotViewState.idle;
  SelectedScreenshot? _selected;
  ScreenshotAnalysisResult? _result;
  String? _error;
  String? _submittedFilename;
  bool _disposed = false;

  bool get _busy =>
      _state == ScreenshotViewState.selecting ||
      _state == ScreenshotViewState.loading;

  ScreenshotViewState get state => _state;
  Uint8List? get previewBytes => _selected?.bytes;
  String? get filename => _selected?.filename;
  ScreenshotAnalysisResult? get result => _result;
  String? get errorMessage => _error;
  String? get submittedFilename => _submittedFilename;

  Future<void> selectImage() async {
    if (_disposed || _busy) return;
    final previousState = _state;
    final previousError = _error;
    _state = ScreenshotViewState.selecting;
    _error = null;
    notifyListeners();
    try {
      final replacement = await _picker.pickImage();
      if (_disposed) {
        replacement?.bytes.fillRange(0, replacement.bytes.length, 0);
        return;
      }
      if (replacement == null) {
        _state = previousState;
        _error = previousError;
        notifyListeners();
        return;
      }
      _clearSelected();
      _selected = replacement;
      _result = null;
      _submittedFilename = null;
      _state = ScreenshotViewState.ready;
    } on ScreenshotSelectionException catch (error) {
      if (_disposed) return;
      _error = error.message;
      _state = ScreenshotViewState.failure;
    } on Object {
      if (_disposed) return;
      _error = 'The screenshot could not be selected. Try another PNG or JPEG.';
      _state = ScreenshotViewState.failure;
    }
    notifyListeners();
  }

  void removeImage() {
    if (_disposed || _busy) return;
    _submittedFilename = null;
    _clearSelected();
    _result = null;
    _error = null;
    _state = ScreenshotViewState.idle;
    notifyListeners();
  }

  Future<void> analyze({ScreenshotExpected? wasExpected}) async {
    if (_disposed || _busy) return;
    final selected = _selected;
    if (selected == null) {
      _error = 'Choose a screenshot before analyzing.';
      _state = ScreenshotViewState.failure;
      notifyListeners();
      return;
    }
    _state = ScreenshotViewState.loading;
    _submittedFilename = null;
    _result = null;
    _error = null;
    notifyListeners();
    try {
      final result = await _gateway.analyzeScreenshot(
        selected,
        wasExpected: wasExpected,
      );
      if (_disposed) return;
      _result = result;
      _submittedFilename = selected.filename;
      _state = ScreenshotViewState.success;
    } on ApiException catch (error) {
      if (_disposed) return;
      _error = error.message;
      _state = ScreenshotViewState.failure;
    } on FormatException {
      if (_disposed) return;
      _error = 'The screenshot result did not match the expected contract.';
      _state = ScreenshotViewState.failure;
    } on Object {
      if (_disposed) return;
      _error = 'The local screenshot analyzer is unavailable. Try again.';
      _state = ScreenshotViewState.failure;
    } finally {
      _clearSelected();
    }
    if (!_disposed) notifyListeners();
  }

  void _clearSelected() {
    final selected = _selected;
    if (selected != null) {
      selected.bytes.fillRange(0, selected.bytes.length, 0);
      _selected = null;
    }
  }

  @override
  void dispose() {
    _disposed = true;
    _submittedFilename = null;
    _result = null;
    _clearSelected();
    super.dispose();
  }
}

final class ScreenshotSelectionException implements Exception {
  const ScreenshotSelectionException(this.message);

  final String message;
}
