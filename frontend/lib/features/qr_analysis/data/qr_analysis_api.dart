import 'dart:convert';

import '../../../core/network/analysis_api_client.dart';
import '../domain/qr_models.dart';

abstract interface class QrAnalysisGateway {
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission);
}

final class HttpQrAnalysisGateway implements QrAnalysisGateway {
  const HttpQrAnalysisGateway(this._apiClient);

  final AnalysisApiClient _apiClient;

  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission) async {
    final image = submission.image;
    final payload = await _apiClient
        .post('/api/v1/analyses/qr', <String, Object?>{
          'filename': image.filename,
          'declared_media_type': image.mediaType,
          'image_base64': base64Encode(image.bytes),
          if (submission.userContext != null)
            'user_context': submission.userContext!.toJson(),
        });
    return QrAnalysisResponse.fromJson(payload);
  }
}
