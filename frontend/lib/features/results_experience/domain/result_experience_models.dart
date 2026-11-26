import '../../education/domain/education_models.dart';
import '../../message_analysis/domain/message_models.dart';
import '../../qr_analysis/domain/qr_models.dart';
import '../../screenshot_analysis/domain/screenshot_models.dart';
import '../../url_analysis/domain/analysis_models.dart';

enum AnatomyAvailability {
  available,
  empty;

  factory AnatomyAvailability.parse(String value) => switch (value) {
    'available' => AnatomyAvailability.available,
    'empty' => AnatomyAvailability.empty,
    _ => throw FormatException('Unknown Attack Anatomy status: $value'),
  };
}

enum AnatomyCategory {
  hook,
  pressure,
  requestedAction,
  likelyGoal,
  potentialOutcome,
  defense;

  factory AnatomyCategory.parse(String value) => switch (value) {
    'hook' => AnatomyCategory.hook,
    'pressure' => AnatomyCategory.pressure,
    'requested_action' => AnatomyCategory.requestedAction,
    'likely_goal' => AnatomyCategory.likelyGoal,
    'potential_outcome' => AnatomyCategory.potentialOutcome,
    'defense' => AnatomyCategory.defense,
    _ => throw FormatException('Unknown Attack Anatomy category: $value'),
  };
}

enum AnatomyBasis {
  observed,
  inferred;

  factory AnatomyBasis.parse(String value) => switch (value) {
    'observed' => AnatomyBasis.observed,
    'inferred' => AnatomyBasis.inferred,
    _ => throw FormatException('Unknown Attack Anatomy basis: $value'),
  };

  String get label => switch (this) {
    AnatomyBasis.observed => 'Observed',
    AnatomyBasis.inferred => 'Inference',
  };
}

final class ImmediateSafeAction {
  const ImmediateSafeAction({
    required this.actionId,
    required this.summary,
    required this.sourceActionId,
    required this.sourceStepIndex,
    required this.wordingVersion,
  });

  factory ImmediateSafeAction.fromJson(Map<String, Object?> json) {
    return ImmediateSafeAction(
      actionId: _string(json, 'action_id'),
      summary: _string(json, 'summary'),
      sourceActionId: _string(json, 'source_action_id'),
      sourceStepIndex: _nullableInt(json, 'source_step_index'),
      wordingVersion: _string(json, 'wording_version'),
    );
  }

  final String actionId;
  final String summary;
  final String sourceActionId;
  final int? sourceStepIndex;
  final String wordingVersion;
}

final class ResultNextStep {
  const ResultNextStep({
    required this.stepId,
    required this.text,
    required this.sourceActionId,
    required this.sourceStepIndex,
  });

  factory ResultNextStep.fromJson(Map<String, Object?> json) {
    return ResultNextStep(
      stepId: _string(json, 'step_id'),
      text: _string(json, 'text'),
      sourceActionId: _string(json, 'source_action_id'),
      sourceStepIndex: _int(json, 'source_step_index'),
    );
  }

  final String stepId;
  final String text;
  final String sourceActionId;
  final int sourceStepIndex;
}

final class AttackAnatomyItem {
  const AttackAnatomyItem({
    required this.itemId,
    required this.category,
    required this.title,
    required this.summary,
    required this.basis,
    required this.evidenceIds,
    required this.educationalConcepts,
    required this.sourceActionId,
  });

  factory AttackAnatomyItem.fromJson(Map<String, Object?> json) {
    return AttackAnatomyItem(
      itemId: _string(json, 'item_id'),
      category: AnatomyCategory.parse(_string(json, 'category')),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      basis: AnatomyBasis.parse(_string(json, 'basis')),
      evidenceIds: _stringList(json, 'evidence_ids'),
      educationalConcepts: _stringList(
        json,
        'educational_concepts',
      ).map(EducationalConcept.parse).toList(growable: false),
      sourceActionId: _nullableString(json, 'source_action_id'),
    );
  }

  final String itemId;
  final AnatomyCategory category;
  final String title;
  final String summary;
  final AnatomyBasis basis;
  final List<String> evidenceIds;
  final List<EducationalConcept> educationalConcepts;
  final String? sourceActionId;
}

final class AttackAnatomy {
  const AttackAnatomy({
    required this.status,
    required this.items,
    required this.emptyReason,
  });

  factory AttackAnatomy.fromJson(Map<String, Object?> json) {
    return AttackAnatomy(
      status: AnatomyAvailability.parse(_string(json, 'status')),
      items: _objectList(json, 'items', AttackAnatomyItem.fromJson),
      emptyReason: _nullableString(json, 'empty_reason'),
    );
  }

  final AnatomyAvailability status;
  final List<AttackAnatomyItem> items;
  final String? emptyReason;
}

final class ResultStrategySection {
  const ResultStrategySection({required this.title, required this.insights});

  factory ResultStrategySection.fromJson(Map<String, Object?> json) {
    return ResultStrategySection(
      title: _string(json, 'title'),
      insights: _objectList(json, 'insights', StrategyInsight.fromJson),
    );
  }

  final String title;
  final List<StrategyInsight> insights;
}

final class SaferExampleDifference {
  const SaferExampleDifference({
    required this.differenceId,
    required this.title,
    required this.explanation,
  });

  factory SaferExampleDifference.fromJson(Map<String, Object?> json) {
    return SaferExampleDifference(
      differenceId: _string(json, 'difference_id'),
      title: _string(json, 'title'),
      explanation: _string(json, 'explanation'),
    );
  }

  final String differenceId;
  final String title;
  final String explanation;
}

final class SaferExample {
  const SaferExample({
    required this.exampleId,
    required this.conceptId,
    required this.title,
    required this.synthetic,
    required this.exampleText,
    required this.differences,
    required this.evidenceIds,
    required this.disclaimer,
  });

  factory SaferExample.fromJson(Map<String, Object?> json) {
    return SaferExample(
      exampleId: _string(json, 'example_id'),
      conceptId: EducationalConcept.parse(_string(json, 'concept_id')),
      title: _string(json, 'title'),
      synthetic: _bool(json, 'synthetic'),
      exampleText: _string(json, 'example_text'),
      differences: _objectList(
        json,
        'differences',
        SaferExampleDifference.fromJson,
      ),
      evidenceIds: _stringList(json, 'evidence_ids'),
      disclaimer: _string(json, 'disclaimer'),
    );
  }

  final String exampleId;
  final EducationalConcept conceptId;
  final String title;
  final bool synthetic;
  final String exampleText;
  final List<SaferExampleDifference> differences;
  final List<String> evidenceIds;
  final String disclaimer;
}

final class ResultExperience {
  const ResultExperience({
    required this.schemaVersion,
    required this.inputType,
    required this.providerMode,
    required this.groundingStatus,
    required this.fallbackUsed,
    required this.fallbackReason,
    required this.risk,
    required this.confidence,
    required this.primaryExplanation,
    required this.immediateSafeAction,
    required this.teachingCards,
    required this.nextSteps,
    required this.attackAnatomy,
    required this.strategy,
    required this.reusableLessons,
    required this.saferExample,
    required this.recommendedActionId,
    required this.recommendedAction,
    required this.analysisVersions,
    required this.catalogVersion,
    required this.compositionPolicyVersion,
  });

  factory ResultExperience.fromJson(Map<String, Object?> json) {
    return ResultExperience(
      schemaVersion: _string(json, 'schema_version'),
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
      immediateSafeAction: ImmediateSafeAction.fromJson(
        _map(json['immediate_safe_action'], 'immediate_safe_action'),
      ),
      teachingCards: _objectList(
        json,
        'teaching_cards',
        TeachingFinding.fromJson,
      ),
      nextSteps: _objectList(json, 'next_steps', ResultNextStep.fromJson),
      attackAnatomy: AttackAnatomy.fromJson(
        _map(json['attack_anatomy'], 'attack_anatomy'),
      ),
      strategy: json['strategy'] == null
          ? null
          : ResultStrategySection.fromJson(_map(json['strategy'], 'strategy')),
      reusableLessons: _objectList(
        json,
        'reusable_lessons',
        ReusableLesson.fromJson,
      ),
      saferExample: json['safer_example'] == null
          ? null
          : SaferExample.fromJson(_map(json['safer_example'], 'safer_example')),
      recommendedActionId: _string(json, 'recommended_action_id'),
      recommendedAction: RecommendedAction.fromJson(
        _map(json['recommended_action'], 'recommended_action'),
      ),
      analysisVersions: AnalysisVersionMetadata.fromJson(
        _map(json['analysis_versions'], 'analysis_versions'),
      ),
      catalogVersion: _string(json, 'catalog_version'),
      compositionPolicyVersion: _string(json, 'composition_policy_version'),
    );
  }

  final String schemaVersion;
  final InputType inputType;
  final InvestigatorProviderMode providerMode;
  final GroundingStatus groundingStatus;
  final bool fallbackUsed;
  final FallbackReason? fallbackReason;
  final RiskLevel? risk;
  final ConfidenceLevel? confidence;
  final PrimaryExplanation primaryExplanation;
  final ImmediateSafeAction immediateSafeAction;
  final List<TeachingFinding> teachingCards;
  final List<ResultNextStep> nextSteps;
  final AttackAnatomy attackAnatomy;
  final ResultStrategySection? strategy;
  final List<ReusableLesson> reusableLessons;
  final SaferExample? saferExample;
  final String recommendedActionId;
  final RecommendedAction recommendedAction;
  final AnalysisVersionMetadata analysisVersions;
  final String catalogVersion;
  final String compositionPolicyVersion;
}

final class DetectorResultViewData {
  const DetectorResultViewData({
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
    required this.schemaVersion,
    required this.modelVersion,
    required this.featureSchemaVersion,
    required this.decoderVersion,
    required this.policyVersion,
    required this.inputFacts,
  });

  factory DetectorResultViewData.fromAnalysis(AnalysisResult result) {
    return DetectorResultViewData(
      analysisId: result.analysisId,
      inputType: result.inputType,
      status: result.status,
      stage: result.stage,
      preliminary: result.preliminary,
      risk: result.risk?.level,
      confidence: result.confidence?.level,
      suspiciousEvidence: result.suspiciousEvidence,
      protectiveEvidence: result.protectiveEvidence,
      unavailableChecks: result.unavailableChecks,
      uncertainty: result.uncertainty,
      recommendedAction: result.recommendedAction,
      schemaVersion: result.schemaVersion,
      modelVersion: result.modelVersion,
      featureSchemaVersion: result.featureSchemaVersion,
      decoderVersion: null,
      policyVersion: result.policyVersion,
      inputFacts: const [],
    );
  }

  factory DetectorResultViewData.fromQr(QrAnalysisResponse result) {
    final nested = result.urlAnalysis;
    return DetectorResultViewData(
      analysisId: result.analysisId,
      inputType: result.inputType,
      status: result.status,
      stage: result.stage,
      preliminary: result.preliminary,
      risk: nested?.risk?.level,
      confidence: nested?.confidence?.level,
      suspiciousEvidence: nested?.suspiciousEvidence ?? const [],
      protectiveEvidence: nested?.protectiveEvidence ?? const [],
      unavailableChecks: result.unavailableChecks,
      uncertainty: result.uncertainty,
      recommendedAction: result.recommendedAction,
      schemaVersion: result.schemaVersion,
      modelVersion: nested?.modelVersion,
      featureSchemaVersion: nested?.featureSchemaVersion,
      decoderVersion: result.decoderVersion,
      policyVersion: result.policyVersion,
      inputFacts: [
        ResultInputFact(
          label: 'Decoded content type',
          value: result.content.contentType.label,
        ),
        ResultInputFact(
          label: 'Decoded content',
          value: result.content.summary,
        ),
        ResultInputFact(
          label: 'Decoded size',
          value: '${result.content.payloadLength} characters; content hidden.',
        ),
        if (result.content.schemeAssumed)
          const ResultInputFact(
            label: 'Scheme handling',
            value: 'HTTPS was assumed before passive URL analysis.',
          ),
      ],
    );
  }

  factory DetectorResultViewData.fromMessage(MessageAnalysisResult result) {
    final base = DetectorResultViewData.fromAnalysis(result.analysis);
    final actionLabels = result.requestedActions
        .map((item) => _requestedActionLabel(item.actionType))
        .toSet()
        .toList(growable: false);
    return DetectorResultViewData(
      analysisId: base.analysisId,
      inputType: base.inputType,
      status: base.status,
      stage: base.stage,
      preliminary: base.preliminary,
      risk: base.risk,
      confidence: base.confidence,
      suspiciousEvidence: base.suspiciousEvidence,
      protectiveEvidence: base.protectiveEvidence,
      unavailableChecks: base.unavailableChecks,
      uncertainty: base.uncertainty,
      recommendedAction: base.recommendedAction,
      schemaVersion: base.schemaVersion,
      modelVersion: base.modelVersion,
      featureSchemaVersion: base.featureSchemaVersion,
      decoderVersion: base.decoderVersion,
      policyVersion: base.policyVersion,
      inputFacts: [
        ResultInputFact(
          label: 'Requested actions',
          value: actionLabels.isEmpty
              ? 'No clear requested action was detected.'
              : actionLabels.join(', '),
        ),
        ResultInputFact(
          label: 'Links',
          value:
              '${result.urlProcessing.detectedCount} detected; '
              '${result.urlProcessing.analyzedCount} analyzed; '
              '${result.urlProcessing.failedCount} failed; '
              '${result.urlProcessing.skippedCount} skipped.',
        ),
        if (result.contextualCaution != null ||
            result.analysis.userContextSummary != null)
          const ResultInputFact(
            label: 'User-provided context',
            value: 'Kept separate and did not alter technical risk.',
          ),
      ],
    );
  }

  factory DetectorResultViewData.fromScreenshot(
    ScreenshotAnalysisResult result,
  ) => DetectorResultViewData(
    analysisId: result.analysisId,
    inputType: InputType.screenshot,
    status: result.status,
    stage: AnalysisStage.result,
    preliminary: false,
    risk: result.risk?.level,
    confidence: result.confidence?.level,
    suspiciousEvidence: result.suspiciousEvidence,
    protectiveEvidence: result.protectiveEvidence,
    unavailableChecks: result.unavailableChecks,
    uncertainty: result.uncertainty,
    recommendedAction: result.recommendedAction,
    schemaVersion: result.schemaVersion,
    modelVersion: result.modelVersion,
    featureSchemaVersion: result.featureSchemaVersion,
    decoderVersion: 'tesseract-5.5.3-pgm1',
    policyVersion: result.policyVersion,
    inputFacts: [
      ResultInputFact(
        label: 'Visible text',
        value: result.ocr == null
            ? 'Recognition unavailable; no text was retained.'
            : '${result.ocr!.usableWordCount} reliability-filtered words; '
                  '${result.ocr!.semanticLanguage.replaceAll('_', ' ')}.',
      ),
      ResultInputFact(
        label: 'QR symbols',
        value:
            '${result.qrFindings.length} bounded QR finding(s); payloads hidden.',
      ),
    ],
  );

  final String analysisId;
  final InputType inputType;
  final AnalysisStatus status;
  final AnalysisStage stage;
  final bool preliminary;
  final RiskLevel? risk;
  final ConfidenceLevel? confidence;
  final List<Evidence> suspiciousEvidence;
  final List<Evidence> protectiveEvidence;
  final List<UnavailableCheck> unavailableChecks;
  final Uncertainty uncertainty;
  final RecommendedAction recommendedAction;
  final String schemaVersion;
  final String? modelVersion;
  final String? featureSchemaVersion;
  final String? decoderVersion;
  final String policyVersion;
  final List<ResultInputFact> inputFacts;

  Evidence? get primaryEvidence {
    final candidates =
        suspiciousEvidence
            .where((item) => !item.userProvided)
            .toList(growable: false)
          ..sort((left, right) {
            final importance = _importanceRank(
              right.importance,
            ).compareTo(_importanceRank(left.importance));
            if (importance != 0) return importance;
            final reliability = _confidenceRank(
              right.reliability,
            ).compareTo(_confidenceRank(left.reliability));
            if (reliability != 0) return reliability;
            return left.evidenceId.compareTo(right.evidenceId);
          });
    return candidates.firstOrNull;
  }
}

final class ResultInputFact {
  const ResultInputFact({required this.label, required this.value});

  final String label;
  final String value;
}

String _requestedActionLabel(RequestedActionType value) => switch (value) {
  RequestedActionType.openLink => 'Open a supplied link',
  RequestedActionType.provideCredentials => 'Provide sign-in credentials',
  RequestedActionType.provideVerificationCode => 'Provide a verification code',
  RequestedActionType.makePayment => 'Make a payment or transfer',
  RequestedActionType.providePersonalInformation =>
    'Provide personal information',
  RequestedActionType.downloadOrOpen => 'Download or open content',
  RequestedActionType.contactAlternate => 'Switch contact paths',
  RequestedActionType.disableSecurity => 'Disable a security control',
  RequestedActionType.verifyAccount => 'Perform account verification',
};

int _importanceRank(EvidenceImportance value) => switch (value) {
  EvidenceImportance.informational => 1,
  EvidenceImportance.low => 2,
  EvidenceImportance.medium => 3,
  EvidenceImportance.high => 4,
  EvidenceImportance.critical => 5,
};

int _confidenceRank(ConfidenceLevel value) => switch (value) {
  ConfidenceLevel.low => 1,
  ConfidenceLevel.moderate => 2,
  ConfidenceLevel.high => 3,
};

Map<String, Object?> _map(Object? value, String field) {
  if (value is Map<String, Object?>) return value;
  if (value is Map<String, dynamic>) return value.cast<String, Object?>();
  throw FormatException('$field must be an object');
}

String _string(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is String) return value;
  throw FormatException('$field must be a string');
}

String? _nullableString(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value == null) return null;
  if (value is String) return value;
  throw FormatException('$field must be a string or null');
}

bool _bool(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is bool) return value;
  throw FormatException('$field must be a boolean');
}

int _int(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value is int) return value;
  throw FormatException('$field must be an integer');
}

int? _nullableInt(Map<String, Object?> json, String field) {
  final value = json[field];
  if (value == null) return null;
  if (value is int) return value;
  throw FormatException('$field must be an integer or null');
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
