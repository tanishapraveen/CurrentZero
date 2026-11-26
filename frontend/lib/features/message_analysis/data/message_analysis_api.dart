import '../../../core/network/analysis_api_client.dart';
import '../domain/message_models.dart';

abstract interface class MessageAnalysisGateway {
  Future<MessageAnalysisResult> analyzeMessage(MessageSubmission submission);
}

final class HttpMessageAnalysisGateway implements MessageAnalysisGateway {
  const HttpMessageAnalysisGateway(this._apiClient);

  final AnalysisApiClient _apiClient;

  @override
  Future<MessageAnalysisResult> analyzeMessage(
    MessageSubmission submission,
  ) async {
    final payload = await _apiClient.post(
      '/api/v1/analyses/message',
      submission.toJson(),
    );
    return MessageAnalysisResult.fromJson(payload);
  }
}
