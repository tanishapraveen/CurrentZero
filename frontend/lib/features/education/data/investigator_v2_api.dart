import '../../../core/network/analysis_api_client.dart';
import '../domain/investigator_v2_models.dart';

abstract interface class InvestigatorV2Gateway {
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(String analysisId);

  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  });
}

final class HttpInvestigatorV2Gateway implements InvestigatorV2Gateway {
  const HttpInvestigatorV2Gateway(this._client);

  final AnalysisApiClient _client;

  String _path(String analysisId, String suffix) =>
      '/api/v2/analyses/${Uri.encodeComponent(analysisId)}/investigator/$suffix';

  @override
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(
    String analysisId,
  ) async {
    final response = await _client.get(_path(analysisId, 'session'));
    return InvestigatorSessionV2.fromJson(response);
  }

  @override
  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  }) async {
    final payload = <String, Object?>{
      'question_intent': intent.wireValue,
      'depth': depth.wireValue,
      'custom_question': ?customQuestion,
      'evidence_id': ?evidenceId,
    };
    final response = await _client.post(_path(analysisId, 'respond'), payload);
    return InvestigatorResponseV2.fromJson(response);
  }
}
