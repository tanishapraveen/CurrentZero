import '../../../core/network/analysis_api_client.dart';
import '../domain/result_experience_models.dart';

abstract interface class ResultExperienceGateway {
  Future<ResultExperience> loadResultExperience(String analysisId);
}

final class HttpResultExperienceGateway implements ResultExperienceGateway {
  const HttpResultExperienceGateway(this._client);

  final AnalysisApiClient _client;

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) async {
    final encoded = Uri.encodeComponent(analysisId);
    final response = await _client.postWithoutBody(
      '/api/v2/analyses/$encoded/result-experience',
    );
    return ResultExperience.fromJson(response);
  }
}
