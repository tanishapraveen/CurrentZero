import 'package:http/http.dart' as http;

import '../../../core/network/analysis_api_client.dart';
import '../domain/analysis_models.dart';

export '../../../core/network/analysis_api_client.dart'
    show ApiErrorDetail, ApiException;

abstract interface class UrlAnalysisGateway {
  Future<AnalysisResult> analyzeUrl(String url);
}

final class HttpUrlAnalysisGateway implements UrlAnalysisGateway {
  HttpUrlAnalysisGateway({required http.Client client, required Uri baseUri})
    : _apiClient = AnalysisApiClient(client: client, baseUri: baseUri);

  const HttpUrlAnalysisGateway.withClient(this._apiClient);

  final AnalysisApiClient _apiClient;

  @override
  Future<AnalysisResult> analyzeUrl(String url) async {
    final payload = await _apiClient.post(
      '/api/v1/analyses/url',
      <String, Object?>{'url': url},
    );
    return AnalysisResult.fromJson(payload);
  }
}
