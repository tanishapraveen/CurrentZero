import 'package:flutter/foundation.dart';

import '../data/url_analysis_api.dart';
import '../domain/analysis_models.dart';

enum UrlAnalysisViewState { idle, loading, success, failure }

final class UrlAnalysisController extends ChangeNotifier {
  UrlAnalysisController(this._gateway);

  final UrlAnalysisGateway _gateway;

  UrlAnalysisViewState _state = UrlAnalysisViewState.idle;
  AnalysisResult? _result;
  String? _errorMessage;
  String? _submittedUrl;
  bool _disposed = false;

  UrlAnalysisViewState get state => _state;
  AnalysisResult? get result => _result;
  String? get errorMessage => _errorMessage;
  String? get submittedUrl => _submittedUrl;

  Future<void> analyze(String url) async {
    if (_disposed || _state == UrlAnalysisViewState.loading) return;
    _state = UrlAnalysisViewState.loading;
    _result = null;
    _errorMessage = null;
    _submittedUrl = url;
    notifyListeners();

    try {
      final result = await _gateway.analyzeUrl(url);
      if (_disposed) return;
      _result = result;
      _state = UrlAnalysisViewState.success;
    } on ApiException catch (error) {
      if (_disposed) return;
      _errorMessage = error.details.isEmpty
          ? error.message
          : error.details.first.message.replaceFirst('Value error, ', '');
      _state = UrlAnalysisViewState.failure;
    } on FormatException {
      if (_disposed) return;
      _errorMessage =
          'The analyzer response did not match the expected contract. Try again.';
      _state = UrlAnalysisViewState.failure;
    } on Object {
      if (_disposed) return;
      _errorMessage =
          'The local analyzer is unavailable. Check it and try again.';
      _state = UrlAnalysisViewState.failure;
    }
    notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    _submittedUrl = null;
    _result = null;
    super.dispose();
  }
}
