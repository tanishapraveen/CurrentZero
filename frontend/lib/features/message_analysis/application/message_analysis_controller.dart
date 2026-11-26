import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/message_analysis_api.dart';
import '../domain/message_models.dart';

enum MessageAnalysisViewState { idle, loading, success, failure }

final class MessageAnalysisController extends ChangeNotifier {
  MessageAnalysisController(this._gateway);

  final MessageAnalysisGateway _gateway;

  MessageAnalysisViewState _state = MessageAnalysisViewState.idle;
  MessageAnalysisResult? _result;
  String? _errorMessage;
  bool _disposed = false;

  MessageAnalysisViewState get state => _state;
  MessageAnalysisResult? get result => _result;
  String? get errorMessage => _errorMessage;

  Future<bool> analyze(MessageSubmission submission) async {
    if (_disposed || _state == MessageAnalysisViewState.loading) return false;
    _state = MessageAnalysisViewState.loading;
    _result = null;
    _errorMessage = null;
    notifyListeners();
    try {
      final result = await _gateway.analyzeMessage(submission);
      if (_disposed) return false;
      _result = result;
      _state = MessageAnalysisViewState.success;
      notifyListeners();
      return true;
    } on ApiException catch (error) {
      if (_disposed) return false;
      _errorMessage = error.details.isEmpty
          ? error.message
          : error.details.first.message.replaceFirst('Value error, ', '');
    } on FormatException {
      if (_disposed) return false;
      _errorMessage =
          'The analyzer response did not match the expected contract. Try again.';
    } on Object {
      if (_disposed) return false;
      _errorMessage =
          'The local analyzer is unavailable. Check it and try again.';
    }
    _state = MessageAnalysisViewState.failure;
    notifyListeners();
    return false;
  }

  @override
  void dispose() {
    _disposed = true;
    _result = null;
    super.dispose();
  }
}
