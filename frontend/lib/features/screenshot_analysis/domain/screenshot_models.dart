import 'dart:typed_data';

import '../../url_analysis/domain/analysis_models.dart';

final class SelectedScreenshot {
  const SelectedScreenshot({
    required this.filename,
    required this.mediaType,
    required this.bytes,
  });

  final String filename;
  final String mediaType;
  final Uint8List bytes;
}

enum ScreenshotExpected {
  yes,
  no,
  unsure;

  String get wireValue => name;
}

final class ScreenshotQrFinding {
  const ScreenshotQrFinding({
    required this.contentType,
    required this.payloadLength,
  });

  factory ScreenshotQrFinding.fromJson(Map<String, Object?> json) =>
      ScreenshotQrFinding(
        contentType: json['content_type'] as String,
        payloadLength: json['payload_length'] as int,
      );

  final String contentType;
  final int payloadLength;
}

final class ScreenshotOcrSummary {
  const ScreenshotOcrSummary({
    required this.usableWordCount,
    required this.reliability,
    required this.semanticLanguage,
    required this.truncated,
  });

  factory ScreenshotOcrSummary.fromJson(Map<String, Object?> json) =>
      ScreenshotOcrSummary(
        usableWordCount: json['usable_word_count'] as int,
        reliability: json['reliability'] as String,
        semanticLanguage: json['semantic_language'] as String,
        truncated: json['truncated'] as bool,
      );

  final int usableWordCount;
  final String reliability;
  final String semanticLanguage;
  final bool truncated;
}

final class ScreenshotAnalysisResult {
  const ScreenshotAnalysisResult({
    required this.schemaVersion,
    required this.analysisId,
    required this.status,
    required this.risk,
    required this.confidence,
    required this.suspiciousEvidence,
    required this.protectiveEvidence,
    required this.unavailableChecks,
    required this.uncertainty,
    required this.recommendedAction,
    required this.modelVersion,
    required this.featureSchemaVersion,
    required this.policyVersion,
    required this.qrFindings,
    required this.ocr,
  });

  factory ScreenshotAnalysisResult.fromJson(Map<String, Object?> json) =>
      ScreenshotAnalysisResult(
        schemaVersion: json['schema_version'] as String,
        analysisId: json['analysis_id'] as String,
        status: AnalysisStatus.parse(json['status'] as String),
        risk: json['risk'] == null
            ? null
            : RiskAssessment.fromJson(_map(json['risk'])),
        confidence: json['confidence'] == null
            ? null
            : ConfidenceAssessment.fromJson(_map(json['confidence'])),
        suspiciousEvidence: _objects(
          json['suspicious_evidence'],
          Evidence.fromJson,
        ),
        protectiveEvidence: _objects(
          json['protective_evidence'],
          Evidence.fromJson,
        ),
        unavailableChecks: _objects(
          json['unavailable_checks'],
          UnavailableCheck.fromJson,
        ),
        uncertainty: Uncertainty.fromJson(_map(json['uncertainty'])),
        recommendedAction: RecommendedAction.fromJson(
          _map(json['recommended_action']),
        ),
        modelVersion: json['model_version'] as String,
        featureSchemaVersion: json['feature_schema_version'] as String,
        policyVersion: json['policy_version'] as String,
        qrFindings: _objects(json['qr_findings'], ScreenshotQrFinding.fromJson),
        ocr: json['ocr'] == null
            ? null
            : ScreenshotOcrSummary.fromJson(_map(json['ocr'])),
      );

  final String schemaVersion;
  final String analysisId;
  final AnalysisStatus status;
  final RiskAssessment? risk;
  final ConfidenceAssessment? confidence;
  final List<Evidence> suspiciousEvidence;
  final List<Evidence> protectiveEvidence;
  final List<UnavailableCheck> unavailableChecks;
  final Uncertainty uncertainty;
  final RecommendedAction recommendedAction;
  final String modelVersion;
  final String featureSchemaVersion;
  final String policyVersion;
  final List<ScreenshotQrFinding> qrFindings;
  final ScreenshotOcrSummary? ocr;
}

Map<String, Object?> _map(Object? value) =>
    (value as Map<Object?, Object?>).cast<String, Object?>();

List<T> _objects<T>(Object? value, T Function(Map<String, Object?>) parser) =>
    (value as List<Object?>)
        .map((item) => parser(_map(item)))
        .toList(growable: false);
