import 'dart:typed_data';

import '../../shared_analysis/domain/user_context_input.dart';
import '../../url_analysis/domain/analysis_models.dart';

enum QrContentType {
  url,
  plainText,
  emailAction,
  telephoneAction,
  smsAction,
  wifiConfiguration,
  unsupported;

  factory QrContentType.parse(String value) => switch (value) {
    'url' => QrContentType.url,
    'plain_text' => QrContentType.plainText,
    'email_action' => QrContentType.emailAction,
    'telephone_action' => QrContentType.telephoneAction,
    'sms_action' => QrContentType.smsAction,
    'wifi_configuration' => QrContentType.wifiConfiguration,
    'unsupported' => QrContentType.unsupported,
    _ => throw FormatException('Unknown QR content type: $value'),
  };

  String get label => switch (this) {
    QrContentType.url => 'URL',
    QrContentType.plainText => 'Plain text',
    QrContentType.emailAction => 'Email action',
    QrContentType.telephoneAction => 'Telephone action',
    QrContentType.smsAction => 'SMS action',
    QrContentType.wifiConfiguration => 'Wi-Fi configuration',
    QrContentType.unsupported => 'Unsupported content',
  };
}

final class SelectedQrImage {
  const SelectedQrImage({
    required this.filename,
    required this.mediaType,
    required this.bytes,
  });

  final String filename;
  final String mediaType;
  final Uint8List bytes;
}

final class QrSubmission {
  const QrSubmission({required this.image, this.userContext});

  final SelectedQrImage image;
  final UserContextInput? userContext;
}

final class QrContentSummary {
  const QrContentSummary({
    required this.contentType,
    required this.summary,
    required this.payloadLength,
    required this.schemeAssumed,
    this.websiteAddress,
  });

  factory QrContentSummary.fromJson(Map<String, Object?> json) {
    return QrContentSummary(
      contentType: QrContentType.parse(_string(json, 'content_type')),
      summary: _string(json, 'summary'),
      payloadLength: _int(json, 'payload_length'),
      schemeAssumed: _bool(json, 'scheme_assumed'),
      websiteAddress: json['website_address'] == null
          ? null
          : _websiteAddress(json['website_address']),
    );
  }

  final QrContentType contentType;
  final String summary;
  final int payloadLength;
  final bool schemeAssumed;
  final String? websiteAddress;

  static String _websiteAddress(Object? value) {
    final preview = _map(value, 'website_address');
    if (_string(preview, 'schema_version') != 'qr-website-address-1.0.0') {
      throw const FormatException('Unsupported QR website preview');
    }
    final address = _string(preview, 'address');
    final uri = Uri.tryParse(address);
    if (uri == null ||
        !['http', 'https'].contains(uri.scheme) ||
        uri.host.isEmpty ||
        uri.userInfo.isNotEmpty ||
        (uri.path.isNotEmpty && uri.path != '/') ||
        uri.hasQuery ||
        uri.hasFragment) {
      throw const FormatException('Invalid QR website preview');
    }
    return address;
  }
}

final class QrAnalysisResponse {
  const QrAnalysisResponse({
    required this.schemaVersion,
    required this.analysisId,
    required this.inputType,
    required this.status,
    required this.stage,
    required this.preliminary,
    required this.content,
    required this.urlAnalysis,
    required this.unavailableChecks,
    required this.uncertainty,
    required this.recommendedAction,
    required this.userContextSummary,
    required this.decoderVersion,
    required this.policyVersion,
    required this.createdAt,
    required this.updatedAt,
  });

  factory QrAnalysisResponse.fromJson(Map<String, Object?> json) {
    final urlValue = json['url_analysis'];
    return QrAnalysisResponse(
      schemaVersion: _string(json, 'schema_version'),
      analysisId: _string(json, 'analysis_id'),
      inputType: InputType.parse(_string(json, 'input_type')),
      status: AnalysisStatus.parse(_string(json, 'status')),
      stage: AnalysisStage.parse(_string(json, 'stage')),
      preliminary: _bool(json, 'preliminary'),
      content: QrContentSummary.fromJson(_map(json['content'], 'content')),
      urlAnalysis: urlValue == null
          ? null
          : AnalysisResult.fromJson(_map(urlValue, 'url_analysis')),
      unavailableChecks: _objectList(
        json,
        'unavailable_checks',
        UnavailableCheck.fromJson,
      ),
      uncertainty: Uncertainty.fromJson(
        _map(json['uncertainty'], 'uncertainty'),
      ),
      recommendedAction: RecommendedAction.fromJson(
        _map(json['recommended_action'], 'recommended_action'),
      ),
      userContextSummary: json['user_context_summary'] == null
          ? null
          : UserContextSummary.fromJson(
              _map(json['user_context_summary'], 'user_context_summary'),
            ),
      decoderVersion: _string(json, 'decoder_version'),
      policyVersion: _string(json, 'policy_version'),
      createdAt: DateTime.parse(_string(json, 'created_at')),
      updatedAt: DateTime.parse(_string(json, 'updated_at')),
    );
  }

  final String schemaVersion;
  final String analysisId;
  final InputType inputType;
  final AnalysisStatus status;
  final AnalysisStage stage;
  final bool preliminary;
  final QrContentSummary content;
  final AnalysisResult? urlAnalysis;
  final List<UnavailableCheck> unavailableChecks;
  final Uncertainty uncertainty;
  final RecommendedAction recommendedAction;
  final UserContextSummary? userContextSummary;
  final String decoderVersion;
  final String policyVersion;
  final DateTime createdAt;
  final DateTime updatedAt;
}

Map<String, Object?> _map(Object? value, String field) {
  if (value is Map<String, Object?>) {
    return value;
  }
  if (value is Map<String, dynamic>) {
    return value.cast<String, Object?>();
  }
  throw FormatException('$field must be an object');
}

String _string(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is String) {
    return value;
  }
  throw FormatException('$field must be a string');
}

bool _bool(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is bool) {
    return value;
  }
  throw FormatException('$field must be a boolean');
}

int _int(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is int) {
    return value;
  }
  throw FormatException('$field must be an integer');
}

List<T> _objectList<T>(
  Map<String, Object?> json,
  String field,
  T Function(Map<String, Object?>) parser,
) {
  final value = json[field];
  if (value is! List<Object?>) {
    throw FormatException('$field must be an array');
  }
  return List<T>.unmodifiable(value.map((item) => parser(_map(item, field))));
}
