import '../../../core/network/analysis_api_client.dart';
import '../domain/screenshot_models.dart';

abstract interface class ScreenshotAnalysisGateway {
  Future<ScreenshotAnalysisResult> analyzeScreenshot(
    SelectedScreenshot image, {
    ScreenshotExpected? wasExpected,
  });
}

final class HttpScreenshotAnalysisGateway implements ScreenshotAnalysisGateway {
  const HttpScreenshotAnalysisGateway(this._client);

  final AnalysisApiClient _client;

  @override
  Future<ScreenshotAnalysisResult> analyzeScreenshot(
    SelectedScreenshot image, {
    ScreenshotExpected? wasExpected,
  }) async {
    final query = wasExpected == null
        ? ''
        : '?was_expected=${wasExpected.wireValue}';
    final response = await _client.postBytes(
      '/api/v2/analyses/screenshot$query',
      image.bytes,
      contentType: image.mediaType,
    );
    return ScreenshotAnalysisResult.fromJson(response);
  }
}
