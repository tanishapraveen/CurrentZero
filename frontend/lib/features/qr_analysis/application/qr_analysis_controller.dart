import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../../shared_analysis/domain/user_context_input.dart';
import '../data/qr_analysis_api.dart';
import '../domain/qr_models.dart';

enum QrAnalysisViewState { idle, selecting, ready, loading, success, failure }

abstract interface class QrImagePicker {
  Future<SelectedQrImage?> pickImage();
}

final class QrAnalysisController extends ChangeNotifier {
  QrAnalysisController(this._gateway, this._imagePicker);

  final QrAnalysisGateway _gateway;
  final QrImagePicker _imagePicker;

  QrAnalysisViewState _state = QrAnalysisViewState.idle;
  SelectedQrImage? _selectedImage;
  QrAnalysisResponse? _result;
  String? _errorMessage;
  String? _submittedFilename;
  bool _disposed = false;

  bool get _busy =>
      _state == QrAnalysisViewState.selecting ||
      _state == QrAnalysisViewState.loading;

  QrAnalysisViewState get state => _state;
  Uint8List? get previewBytes => _selectedImage?.bytes;
  String? get filename => _selectedImage?.filename;
  QrAnalysisResponse? get result => _result;
  String? get errorMessage => _errorMessage;
  String? get submittedFilename => _submittedFilename;

  Future<void> selectImage() async {
    if (_disposed || _busy) return;
    final previousState = _state;
    final previousError = _errorMessage;
    _state = QrAnalysisViewState.selecting;
    _errorMessage = null;
    notifyListeners();
    try {
      final picked = await _imagePicker.pickImage();
      if (_disposed) {
        picked?.bytes.fillRange(0, picked.bytes.length, 0);
        return;
      }
      if (picked == null) {
        _state = previousState;
        _errorMessage = previousError;
        notifyListeners();
        return;
      }
      _clearSelected();
      _selectedImage = picked;
      _result = null;
      _submittedFilename = null;
      _state = QrAnalysisViewState.ready;
    } on QrSelectionException catch (error) {
      if (_disposed) return;
      _errorMessage = error.message;
      _state = QrAnalysisViewState.failure;
    } on Object {
      if (_disposed) return;
      _errorMessage =
          'The image could not be selected. Try another PNG or JPEG.';
      _state = QrAnalysisViewState.failure;
    }
    notifyListeners();
  }

  Future<void> analyze({UserContextInput? userContext}) async {
    if (_disposed || _busy) return;
    final selected = _selectedImage;
    if (selected == null) {
      _errorMessage = 'Choose a QR image before analyzing.';
      _state = QrAnalysisViewState.failure;
      notifyListeners();
      return;
    }

    _state = QrAnalysisViewState.loading;
    _submittedFilename = null;
    _result = null;
    _errorMessage = null;
    notifyListeners();
    try {
      final result = await _gateway.analyzeQr(
        QrSubmission(image: selected, userContext: userContext),
      );
      if (_disposed) return;
      _result = result;
      _submittedFilename = selected.filename;
      _state = QrAnalysisViewState.success;
    } on ApiException catch (error) {
      if (_disposed) return;
      _errorMessage = error.details.isEmpty
          ? error.message
          : error.details.first.message.replaceFirst('Value error, ', '');
      _state = QrAnalysisViewState.failure;
    } on FormatException {
      if (_disposed) return;
      _errorMessage =
          'The analyzer response did not match the expected contract. Try again.';
      _state = QrAnalysisViewState.failure;
    } on Object {
      if (_disposed) return;
      _errorMessage =
          'The local analyzer is unavailable. Check it and try again.';
      _state = QrAnalysisViewState.failure;
    } finally {
      selected.bytes.fillRange(0, selected.bytes.length, 0);
      _selectedImage = null;
    }
    if (!_disposed) notifyListeners();
  }

  void _clearSelected() {
    final selected = _selectedImage;
    if (selected != null) {
      selected.bytes.fillRange(0, selected.bytes.length, 0);
      _selectedImage = null;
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

final class QrSelectionException implements Exception {
  const QrSelectionException(this.message);

  final String message;
}
