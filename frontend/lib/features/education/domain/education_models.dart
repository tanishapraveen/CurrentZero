import '../../url_analysis/domain/analysis_models.dart';

enum InvestigatorProviderMode {
  deterministic,
  external;

  factory InvestigatorProviderMode.parse(String value) => switch (value) {
    'deterministic' => InvestigatorProviderMode.deterministic,
    'external' => InvestigatorProviderMode.external,
    _ => throw FormatException('Unknown Investigator provider mode: $value'),
  };
}

enum GroundingStatus {
  notRequired,
  passed,
  fallback;

  factory GroundingStatus.parse(String value) => switch (value) {
    'not_required' => GroundingStatus.notRequired,
    'passed' => GroundingStatus.passed,
    'fallback' => GroundingStatus.fallback,
    _ => throw FormatException('Unknown grounding status: $value'),
  };
}

enum FallbackReason {
  providerDisabled,
  providerTimeout,
  providerUnavailable,
  providerException,
  malformedOutput,
  groundingFailed,
  unsafeOutput;

  factory FallbackReason.parse(String value) => switch (value) {
    'provider_disabled' => FallbackReason.providerDisabled,
    'provider_timeout' => FallbackReason.providerTimeout,
    'provider_unavailable' => FallbackReason.providerUnavailable,
    'provider_exception' => FallbackReason.providerException,
    'malformed_output' => FallbackReason.malformedOutput,
    'grounding_failed' => FallbackReason.groundingFailed,
    'unsafe_output' => FallbackReason.unsafeOutput,
    _ => throw FormatException('Unknown fallback reason: $value'),
  };
}

enum InvestigatorSectionKind {
  risk,
  confidence,
  evidence,
  uncertainty,
  unavailableChecks,
  safeAction;

  factory InvestigatorSectionKind.parse(String value) => switch (value) {
    'risk' => InvestigatorSectionKind.risk,
    'confidence' => InvestigatorSectionKind.confidence,
    'evidence' => InvestigatorSectionKind.evidence,
    'uncertainty' => InvestigatorSectionKind.uncertainty,
    'unavailable_checks' => InvestigatorSectionKind.unavailableChecks,
    'safe_action' => InvestigatorSectionKind.safeAction,
    _ => throw FormatException('Unknown Investigator section: $value'),
  };
}

final class InvestigatorExplanation {
  const InvestigatorExplanation({
    required this.claimId,
    required this.section,
    required this.title,
    required this.explanation,
    required this.evidenceIds,
    required this.uncertaintyIds,
    required this.educationalConcept,
  });

  factory InvestigatorExplanation.fromJson(Map<String, Object?> json) {
    return InvestigatorExplanation(
      claimId: _string(json, 'claim_id'),
      section: InvestigatorSectionKind.parse(_string(json, 'section')),
      title: _string(json, 'title'),
      explanation: _string(json, 'explanation'),
      evidenceIds: _stringList(json, 'evidence_ids'),
      uncertaintyIds: _stringList(json, 'uncertainty_ids'),
      educationalConcept: json['educational_concept'] == null
          ? null
          : EducationalConcept.parse(_string(json, 'educational_concept')),
    );
  }

  final String claimId;
  final InvestigatorSectionKind section;
  final String title;
  final String explanation;
  final List<String> evidenceIds;
  final List<String> uncertaintyIds;
  final EducationalConcept? educationalConcept;
}

final class PrimaryExplanation {
  const PrimaryExplanation({
    required this.claimId,
    required this.title,
    required this.explanation,
    required this.evidenceIds,
    required this.uncertaintyIds,
  });

  factory PrimaryExplanation.fromJson(Map<String, Object?> json) {
    return PrimaryExplanation(
      claimId: _string(json, 'claim_id'),
      title: _string(json, 'title'),
      explanation: _string(json, 'explanation'),
      evidenceIds: _stringList(json, 'evidence_ids'),
      uncertaintyIds: _stringList(json, 'uncertainty_ids'),
    );
  }

  final String claimId;
  final String title;
  final String explanation;
  final List<String> evidenceIds;
  final List<String> uncertaintyIds;
}

final class TeachingFinding {
  const TeachingFinding({
    required this.findingId,
    required this.title,
    required this.observed,
    required this.whyItMatters,
    required this.pattern,
    required this.saferAction,
    required this.remember,
    required this.evidenceIds,
    required this.educationalConcept,
  });

  factory TeachingFinding.fromJson(Map<String, Object?> json) {
    return TeachingFinding(
      findingId: _string(json, 'finding_id'),
      title: _string(json, 'title'),
      observed: _string(json, 'observed'),
      whyItMatters: _string(json, 'why_it_matters'),
      pattern: _string(json, 'pattern'),
      saferAction: _string(json, 'safer_action'),
      remember: _string(json, 'remember'),
      evidenceIds: _stringList(json, 'evidence_ids'),
      educationalConcept: EducationalConcept.parse(
        _string(json, 'educational_concept'),
      ),
    );
  }

  final String findingId;
  final String title;
  final String observed;
  final String whyItMatters;
  final String pattern;
  final String saferAction;
  final String remember;
  final List<String> evidenceIds;
  final EducationalConcept educationalConcept;
}

final class StrategyInsight {
  const StrategyInsight({
    required this.insightId,
    required this.title,
    required this.explanation,
    required this.evidenceIds,
    required this.educationalConcept,
  });

  factory StrategyInsight.fromJson(Map<String, Object?> json) {
    return StrategyInsight(
      insightId: _string(json, 'insight_id'),
      title: _string(json, 'title'),
      explanation: _string(json, 'explanation'),
      evidenceIds: _stringList(json, 'evidence_ids'),
      educationalConcept: EducationalConcept.parse(
        _string(json, 'educational_concept'),
      ),
    );
  }

  final String insightId;
  final String title;
  final String explanation;
  final List<String> evidenceIds;
  final EducationalConcept educationalConcept;
}

final class ReusableLesson {
  const ReusableLesson({
    required this.lessonId,
    required this.title,
    required this.takeaway,
    required this.evidenceIds,
    required this.educationalConcept,
  });

  factory ReusableLesson.fromJson(Map<String, Object?> json) {
    return ReusableLesson(
      lessonId: _string(json, 'lesson_id'),
      title: _string(json, 'title'),
      takeaway: _string(json, 'takeaway'),
      evidenceIds: _stringList(json, 'evidence_ids'),
      educationalConcept: EducationalConcept.parse(
        _string(json, 'educational_concept'),
      ),
    );
  }

  final String lessonId;
  final String title;
  final String takeaway;
  final List<String> evidenceIds;
  final EducationalConcept educationalConcept;
}

final class AnalysisVersionMetadata {
  const AnalysisVersionMetadata({
    required this.modelVersion,
    required this.featureSchemaVersion,
    required this.decoderVersion,
    required this.policyVersion,
  });

  factory AnalysisVersionMetadata.fromJson(Map<String, Object?> json) {
    return AnalysisVersionMetadata(
      modelVersion: _nullableString(json, 'model_version'),
      featureSchemaVersion: _nullableString(json, 'feature_schema_version'),
      decoderVersion: _nullableString(json, 'decoder_version'),
      policyVersion: _string(json, 'policy_version'),
    );
  }

  final String? modelVersion;
  final String? featureSchemaVersion;
  final String? decoderVersion;
  final String policyVersion;
}

final class InvestigatorReport {
  const InvestigatorReport({
    required this.schemaVersion,
    required this.analysisId,
    required this.inputType,
    required this.providerMode,
    required this.groundingStatus,
    required this.fallbackUsed,
    required this.fallbackReason,
    required this.risk,
    required this.confidence,
    required this.primaryExplanation,
    required this.teachingFindings,
    required this.strategyInsights,
    required this.reusableLessons,
    required this.explanations,
    required this.recommendedActionId,
    required this.recommendedAction,
    required this.analysisVersions,
    required this.catalogVersion,
  });

  factory InvestigatorReport.fromJson(Map<String, Object?> json) {
    return InvestigatorReport(
      schemaVersion: _string(json, 'schema_version'),
      analysisId: _string(json, 'analysis_id'),
      inputType: InputType.parse(_string(json, 'input_type')),
      providerMode: InvestigatorProviderMode.parse(
        _string(json, 'provider_mode'),
      ),
      groundingStatus: GroundingStatus.parse(_string(json, 'grounding_status')),
      fallbackUsed: _bool(json, 'fallback_used'),
      fallbackReason: json['fallback_reason'] == null
          ? null
          : FallbackReason.parse(_string(json, 'fallback_reason')),
      risk: json['risk'] == null
          ? null
          : RiskLevel.parse(_string(json, 'risk')),
      confidence: json['confidence'] == null
          ? null
          : ConfidenceLevel.parse(_string(json, 'confidence')),
      primaryExplanation: PrimaryExplanation.fromJson(
        _map(json['primary_explanation'], 'primary_explanation'),
      ),
      teachingFindings: _objectList(
        json,
        'teaching_findings',
        TeachingFinding.fromJson,
      ),
      strategyInsights: _objectList(
        json,
        'strategy_insights',
        StrategyInsight.fromJson,
      ),
      reusableLessons: _objectList(
        json,
        'reusable_lessons',
        ReusableLesson.fromJson,
      ),
      explanations: _objectList(
        json,
        'explanations',
        InvestigatorExplanation.fromJson,
      ),
      recommendedActionId: _string(json, 'recommended_action_id'),
      recommendedAction: RecommendedAction.fromJson(
        _map(json['recommended_action'], 'recommended_action'),
      ),
      analysisVersions: AnalysisVersionMetadata.fromJson(
        _map(json['analysis_versions'], 'analysis_versions'),
      ),
      catalogVersion: _string(json, 'catalog_version'),
    );
  }

  final String schemaVersion;
  final String analysisId;
  final InputType inputType;
  final InvestigatorProviderMode providerMode;
  final GroundingStatus groundingStatus;
  final bool fallbackUsed;
  final FallbackReason? fallbackReason;
  final RiskLevel? risk;
  final ConfidenceLevel? confidence;
  final PrimaryExplanation primaryExplanation;
  final List<TeachingFinding> teachingFindings;
  final List<StrategyInsight> strategyInsights;
  final List<ReusableLesson> reusableLessons;
  final List<InvestigatorExplanation> explanations;
  final String recommendedActionId;
  final RecommendedAction recommendedAction;
  final AnalysisVersionMetadata analysisVersions;
  final String catalogVersion;
}

enum KnowledgeCheckStatus {
  available,
  noCheckAvailable;

  factory KnowledgeCheckStatus.parse(String value) => switch (value) {
    'available' => KnowledgeCheckStatus.available,
    'no_check_available' => KnowledgeCheckStatus.noCheckAvailable,
    _ => throw FormatException('Unknown Knowledge Check status: $value'),
  };
}

final class KnowledgeCheckOption {
  const KnowledgeCheckOption({required this.answerId, required this.text});

  factory KnowledgeCheckOption.fromJson(Map<String, Object?> json) {
    return KnowledgeCheckOption(
      answerId: _string(json, 'answer_id'),
      text: _string(json, 'text'),
    );
  }

  final String answerId;
  final String text;
}

final class KnowledgeCheck {
  const KnowledgeCheck({
    required this.schemaVersion,
    required this.analysisId,
    required this.status,
    required this.checkId,
    required this.conceptId,
    required this.question,
    required this.options,
    required this.evidenceIds,
    required this.catalogVersion,
  });

  factory KnowledgeCheck.fromJson(Map<String, Object?> json) {
    return KnowledgeCheck(
      schemaVersion: _string(json, 'schema_version'),
      analysisId: _string(json, 'analysis_id'),
      status: KnowledgeCheckStatus.parse(_string(json, 'status')),
      checkId: _nullableString(json, 'check_id'),
      conceptId: _nullableString(json, 'concept_id'),
      question: _nullableString(json, 'question'),
      options: _objectList(json, 'options', KnowledgeCheckOption.fromJson),
      evidenceIds: _stringList(json, 'evidence_ids'),
      catalogVersion: _string(json, 'catalog_version'),
    );
  }

  final String schemaVersion;
  final String analysisId;
  final KnowledgeCheckStatus status;
  final String? checkId;
  final String? conceptId;
  final String? question;
  final List<KnowledgeCheckOption> options;
  final List<String> evidenceIds;
  final String catalogVersion;
}

final class KnowledgeCheckAnswerResult {
  const KnowledgeCheckAnswerResult({
    required this.analysisId,
    required this.checkId,
    required this.conceptId,
    required this.selectedAnswerId,
    required this.correctAnswerId,
    required this.correct,
    required this.explanation,
  });

  factory KnowledgeCheckAnswerResult.fromJson(Map<String, Object?> json) {
    return KnowledgeCheckAnswerResult(
      analysisId: _string(json, 'analysis_id'),
      checkId: _string(json, 'check_id'),
      conceptId: _string(json, 'concept_id'),
      selectedAnswerId: _string(json, 'selected_answer_id'),
      correctAnswerId: _string(json, 'correct_answer_id'),
      correct: _bool(json, 'correct'),
      explanation: _string(json, 'explanation'),
    );
  }

  final String analysisId;
  final String checkId;
  final String conceptId;
  final String selectedAnswerId;
  final String correctAnswerId;
  final bool correct;
  final String explanation;
}

final class LearnedConcept {
  const LearnedConcept({
    required this.conceptId,
    required this.title,
    required this.takeaway,
    required this.evidenceIds,
  });

  factory LearnedConcept.fromJson(Map<String, Object?> json) {
    return LearnedConcept(
      conceptId: _string(json, 'concept_id'),
      title: _string(json, 'title'),
      takeaway: _string(json, 'takeaway'),
      evidenceIds: _stringList(json, 'evidence_ids'),
    );
  }

  final String conceptId;
  final String title;
  final String takeaway;
  final List<String> evidenceIds;
}

final class TodayYouLearned {
  const TodayYouLearned({
    required this.schemaVersion,
    required this.analysisId,
    required this.concepts,
    required this.safeHabit,
    required this.catalogVersion,
  });

  factory TodayYouLearned.fromJson(Map<String, Object?> json) {
    return TodayYouLearned(
      schemaVersion: _string(json, 'schema_version'),
      analysisId: _string(json, 'analysis_id'),
      concepts: _objectList(json, 'concepts', LearnedConcept.fromJson),
      safeHabit: _string(json, 'safe_habit'),
      catalogVersion: _string(json, 'catalog_version'),
    );
  }

  final String schemaVersion;
  final String analysisId;
  final List<LearnedConcept> concepts;
  final String safeHabit;
  final String catalogVersion;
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
  if (value == null) {
    return null;
  }
  if (value is String) {
    return value;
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
