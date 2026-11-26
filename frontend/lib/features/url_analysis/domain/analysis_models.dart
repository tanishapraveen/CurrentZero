enum InputType {
  url,
  qr,
  email,
  sms,
  screenshot;

  factory InputType.parse(String value) => switch (value) {
    'url' => InputType.url,
    'qr' => InputType.qr,
    'email' => InputType.email,
    'sms' => InputType.sms,
    'screenshot' => InputType.screenshot,
    _ => throw FormatException('Unknown input type: $value'),
  };
}

enum AnalysisStatus {
  created,
  queued,
  processing,
  partial,
  complete,
  failed,
  cancelled,
  expired,
  insufficientEvidence;

  factory AnalysisStatus.parse(String value) => switch (value) {
    'created' => AnalysisStatus.created,
    'queued' => AnalysisStatus.queued,
    'processing' => AnalysisStatus.processing,
    'partial' => AnalysisStatus.partial,
    'complete' => AnalysisStatus.complete,
    'failed' => AnalysisStatus.failed,
    'cancelled' => AnalysisStatus.cancelled,
    'expired' => AnalysisStatus.expired,
    'insufficient_evidence' => AnalysisStatus.insufficientEvidence,
    _ => throw FormatException('Unknown analysis status: $value'),
  };
}

enum AnalysisStage {
  validation,
  developmentFixture,
  passiveAnalysis,
  qrValidation,
  qrDecoding,
  contentClassification,
  messageAnalysis,
  aggregation,
  result;

  factory AnalysisStage.parse(String value) => switch (value) {
    'validation' => AnalysisStage.validation,
    'development_fixture' => AnalysisStage.developmentFixture,
    'passive_analysis' => AnalysisStage.passiveAnalysis,
    'qr_validation' => AnalysisStage.qrValidation,
    'qr_decoding' => AnalysisStage.qrDecoding,
    'content_classification' => AnalysisStage.contentClassification,
    'message_analysis' => AnalysisStage.messageAnalysis,
    'aggregation' => AnalysisStage.aggregation,
    'result' => AnalysisStage.result,
    _ => throw FormatException('Unknown analysis stage: $value'),
  };
}

enum RiskLevel {
  lowRisk,
  caution,
  highRisk;

  factory RiskLevel.parse(String value) => switch (value) {
    'low_risk' => RiskLevel.lowRisk,
    'caution' => RiskLevel.caution,
    'high_risk' => RiskLevel.highRisk,
    _ => throw FormatException('Unknown risk level: $value'),
  };

  String get label => switch (this) {
    RiskLevel.lowRisk => 'Low Risk',
    RiskLevel.caution => 'Caution',
    RiskLevel.highRisk => 'High Risk',
  };
}

enum ConfidenceLevel {
  low,
  moderate,
  high;

  factory ConfidenceLevel.parse(String value) => switch (value) {
    'low' => ConfidenceLevel.low,
    'moderate' => ConfidenceLevel.moderate,
    'high' => ConfidenceLevel.high,
    _ => throw FormatException('Unknown confidence level: $value'),
  };

  String get label => switch (this) {
    ConfidenceLevel.low => 'Low',
    ConfidenceLevel.moderate => 'Moderate',
    ConfidenceLevel.high => 'High',
  };
}

enum EvidenceCategory {
  developmentFixture,
  urlStructure,
  domain,
  socialEngineering,
  messageContent,
  requestedAction,
  urlFinding,
  visibleText,
  qrContent,
  userContext;

  factory EvidenceCategory.parse(String value) => switch (value) {
    'development_fixture' => EvidenceCategory.developmentFixture,
    'url_structure' => EvidenceCategory.urlStructure,
    'domain' => EvidenceCategory.domain,
    'social_engineering' => EvidenceCategory.socialEngineering,
    'message_content' => EvidenceCategory.messageContent,
    'requested_action' => EvidenceCategory.requestedAction,
    'url_finding' => EvidenceCategory.urlFinding,
    'visible_text' => EvidenceCategory.visibleText,
    'qr_content' => EvidenceCategory.qrContent,
    'user_context' => EvidenceCategory.userContext,
    _ => throw FormatException('Unknown evidence category: $value'),
  };
}

enum EvidenceImportance {
  informational,
  low,
  medium,
  high,
  critical;

  factory EvidenceImportance.parse(String value) => switch (value) {
    'informational' => EvidenceImportance.informational,
    'low' => EvidenceImportance.low,
    'medium' => EvidenceImportance.medium,
    'high' => EvidenceImportance.high,
    'critical' => EvidenceImportance.critical,
    _ => throw FormatException('Unknown evidence importance: $value'),
  };
}

enum EvidenceSource {
  developmentFixture,
  passiveAnalysis,
  qrAnalysis,
  messageAnalysis,
  urlSubAnalysis,
  userMetadata,
  screenshotOcr,
  screenshotQr,
  userContext;

  factory EvidenceSource.parse(String value) => switch (value) {
    'development_fixture' => EvidenceSource.developmentFixture,
    'passive_analysis' => EvidenceSource.passiveAnalysis,
    'qr_analysis' => EvidenceSource.qrAnalysis,
    'message_analysis' => EvidenceSource.messageAnalysis,
    'url_sub_analysis' => EvidenceSource.urlSubAnalysis,
    'user_metadata' => EvidenceSource.userMetadata,
    'screenshot_ocr' => EvidenceSource.screenshotOcr,
    'screenshot_qr' => EvidenceSource.screenshotQr,
    'user_context' => EvidenceSource.userContext,
    _ => throw FormatException('Unknown evidence source: $value'),
  };
}

enum EducationalConcept {
  urlStructure,
  suspiciousDomains,
  urgencyAndSocialEngineering,
  credentialRequests,
  qrCodeRisks,
  safeVerification,
  developmentLimitations;

  factory EducationalConcept.parse(String value) => switch (value) {
    'url_structure' => EducationalConcept.urlStructure,
    'suspicious_domains' => EducationalConcept.suspiciousDomains,
    'urgency_and_social_engineering' =>
      EducationalConcept.urgencyAndSocialEngineering,
    'credential_requests' => EducationalConcept.credentialRequests,
    'qr_code_risks' => EducationalConcept.qrCodeRisks,
    'safe_verification' => EducationalConcept.safeVerification,
    'development_limitations' => EducationalConcept.developmentLimitations,
    _ => throw FormatException('Unknown educational concept: $value'),
  };
}

final class RiskAssessment {
  const RiskAssessment({required this.level});

  factory RiskAssessment.fromJson(Map<String, Object?> json) {
    return RiskAssessment(level: RiskLevel.parse(_string(json, 'level')));
  }

  final RiskLevel level;
}

final class ConfidenceAssessment {
  const ConfidenceAssessment({required this.level, required this.rationale});

  factory ConfidenceAssessment.fromJson(Map<String, Object?> json) {
    return ConfidenceAssessment(
      level: ConfidenceLevel.parse(_string(json, 'level')),
      rationale: _string(json, 'rationale'),
    );
  }

  final ConfidenceLevel level;
  final String rationale;
}

final class Evidence {
  const Evidence({
    required this.evidenceId,
    required this.category,
    required this.title,
    required this.explanation,
    required this.observedValue,
    required this.importance,
    required this.source,
    required this.reliability,
    required this.userProvided,
    required this.educationalConcept,
  });

  factory Evidence.fromJson(Map<String, Object?> json) {
    return Evidence(
      evidenceId: _string(json, 'evidence_id'),
      category: EvidenceCategory.parse(_string(json, 'category')),
      title: _string(json, 'title'),
      explanation: _string(json, 'explanation'),
      observedValue: _nullableString(json, 'observed_value'),
      importance: EvidenceImportance.parse(_string(json, 'importance')),
      source: EvidenceSource.parse(_string(json, 'source')),
      reliability: ConfidenceLevel.parse(_string(json, 'reliability')),
      userProvided: _bool(json, 'user_provided'),
      educationalConcept: EducationalConcept.parse(
        _string(json, 'educational_concept'),
      ),
    );
  }

  final String evidenceId;
  final EvidenceCategory category;
  final String title;
  final String explanation;
  final String? observedValue;
  final EvidenceImportance importance;
  final EvidenceSource source;
  final ConfidenceLevel reliability;
  final bool userProvided;
  final EducationalConcept educationalConcept;
}

final class UnavailableCheck {
  const UnavailableCheck({
    required this.checkId,
    required this.title,
    required this.reason,
  });

  factory UnavailableCheck.fromJson(Map<String, Object?> json) {
    return UnavailableCheck(
      checkId: _string(json, 'check_id'),
      title: _string(json, 'title'),
      reason: _string(json, 'reason'),
    );
  }

  final String checkId;
  final String title;
  final String reason;
}

final class Uncertainty {
  const Uncertainty({required this.summary, required this.factors});

  factory Uncertainty.fromJson(Map<String, Object?> json) {
    return Uncertainty(
      summary: _string(json, 'summary'),
      factors: _stringList(json, 'factors'),
    );
  }

  final String summary;
  final List<String> factors;
}

final class RecommendedAction {
  const RecommendedAction({required this.summary, required this.steps});

  factory RecommendedAction.fromJson(Map<String, Object?> json) {
    return RecommendedAction(
      summary: _string(json, 'summary'),
      steps: _stringList(json, 'steps'),
    );
  }

  final String summary;
  final List<String> steps;
}

final class UserContextSummary {
  const UserContextSummary({
    required this.provided,
    required this.summary,
    required this.userProvided,
  });

  factory UserContextSummary.fromJson(Map<String, Object?> json) {
    return UserContextSummary(
      provided: _bool(json, 'provided'),
      summary: _string(json, 'summary'),
      userProvided: _bool(json, 'user_provided'),
    );
  }

  final bool provided;
  final String summary;
  final bool userProvided;
}

final class AnalysisResult {
  const AnalysisResult({
    required this.schemaVersion,
    required this.analysisId,
    required this.inputType,
    required this.status,
    required this.stage,
    required this.preliminary,
    required this.risk,
    required this.confidence,
    required this.suspiciousEvidence,
    required this.protectiveEvidence,
    required this.unavailableChecks,
    required this.uncertainty,
    required this.recommendedAction,
    required this.userContextSummary,
    required this.modelVersion,
    required this.featureSchemaVersion,
    required this.policyVersion,
    required this.createdAt,
    required this.updatedAt,
  });

  factory AnalysisResult.fromJson(Map<String, Object?> json) {
    return AnalysisResult(
      schemaVersion: _string(json, 'schema_version'),
      analysisId: _string(json, 'analysis_id'),
      inputType: InputType.parse(_string(json, 'input_type')),
      status: AnalysisStatus.parse(_string(json, 'status')),
      stage: AnalysisStage.parse(_string(json, 'stage')),
      preliminary: _bool(json, 'preliminary'),
      risk: _nullableMap(json, 'risk', RiskAssessment.fromJson),
      confidence: _nullableMap(
        json,
        'confidence',
        ConfidenceAssessment.fromJson,
      ),
      suspiciousEvidence: _objectList(
        json,
        'suspicious_evidence',
        Evidence.fromJson,
      ),
      protectiveEvidence: _objectList(
        json,
        'protective_evidence',
        Evidence.fromJson,
      ),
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
      userContextSummary: _nullableMap(
        json,
        'user_context_summary',
        UserContextSummary.fromJson,
      ),
      modelVersion: _string(json, 'model_version'),
      featureSchemaVersion: _string(json, 'feature_schema_version'),
      policyVersion: _string(json, 'policy_version'),
      createdAt: _dateTime(json, 'created_at'),
      updatedAt: _dateTime(json, 'updated_at'),
    );
  }

  final String schemaVersion;
  final String analysisId;
  final InputType inputType;
  final AnalysisStatus status;
  final AnalysisStage stage;
  final bool preliminary;
  final RiskAssessment? risk;
  final ConfidenceAssessment? confidence;
  final List<Evidence> suspiciousEvidence;
  final List<Evidence> protectiveEvidence;
  final List<UnavailableCheck> unavailableChecks;
  final Uncertainty uncertainty;
  final RecommendedAction recommendedAction;
  final UserContextSummary? userContextSummary;
  final String modelVersion;
  final String featureSchemaVersion;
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

String? _nullableString(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value == null || value is String) {
    return value as String?;
  }
  throw FormatException('$field must be a string or null');
}

bool _bool(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is bool) {
    return value;
  }
  throw FormatException('$field must be a boolean');
}

List<String> _stringList(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is! List<Object?> || value.any((item) => item is! String)) {
    throw FormatException('$field must be a string array');
  }
  return List<String>.unmodifiable(value.cast<String>());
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

T? _nullableMap<T>(
  Map<String, Object?> json,
  String field,
  T Function(Map<String, Object?>) parser,
) {
  final value = json[field];
  return value == null ? null : parser(_map(value, field));
}

DateTime _dateTime(Map<String, Object?> json, String field) {
  return DateTime.parse(_string(json, field));
}
