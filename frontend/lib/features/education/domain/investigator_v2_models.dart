enum InvestigatorIntentV2 {
  whyFlagged('why_flagged'),
  mostImportantClue('most_important_clue'),
  whatAttackerWants('what_attacker_wants'),
  whatCouldHappen('what_could_happen'),
  whatShouldIDo('what_should_i_do'),
  howToVerifySafely('how_to_verify_safely'),
  whyThisRiskLevel('why_this_risk_level'),
  whyThisConfidence('why_this_confidence'),
  explainEvidence('explain_evidence'),
  explainSimply('explain_simply'),
  technicalExplanation('technical_explanation'),
  howToSpotNextTime('how_to_spot_next_time'),
  whatWasNotChecked('what_was_not_checked'),
  whatIfIAlreadyInteracted('what_if_i_already_interacted'),
  customAnalysisQuestion('custom_analysis_question');

  const InvestigatorIntentV2(this.wireValue);
  final String wireValue;

  static InvestigatorIntentV2 parse(Object? value) => values.firstWhere(
    (item) => item.wireValue == value,
    orElse: () => throw FormatException('Unknown Investigator intent: $value'),
  );
}

enum InvestigatorDepthV2 {
  simple('simple'),
  detailed('detailed'),
  technical('technical');

  const InvestigatorDepthV2(this.wireValue);
  final String wireValue;

  static InvestigatorDepthV2 parse(Object? value) => values.firstWhere(
    (item) => item.wireValue == value,
    orElse: () => throw FormatException('Unknown explanation depth: $value'),
  );
}

final class InvestigatorFollowUpV2 {
  const InvestigatorFollowUpV2({
    required this.followUpId,
    required this.intent,
    required this.label,
    this.evidenceId,
  });

  factory InvestigatorFollowUpV2.fromJson(Map<String, Object?> json) =>
      InvestigatorFollowUpV2(
        followUpId: _string(json, 'follow_up_id'),
        intent: InvestigatorIntentV2.parse(json['intent']),
        label: _string(json, 'label'),
        evidenceId: _optionalString(json, 'evidence_id'),
      );

  final String followUpId;
  final InvestigatorIntentV2 intent;
  final String label;
  final String? evidenceId;
}

final class InvestigatorDepthOptionV2 {
  const InvestigatorDepthOptionV2({
    required this.depth,
    required this.label,
    required this.description,
  });

  factory InvestigatorDepthOptionV2.fromJson(Map<String, Object?> json) =>
      InvestigatorDepthOptionV2(
        depth: InvestigatorDepthV2.parse(json['depth']),
        label: _string(json, 'label'),
        description: _string(json, 'description'),
      );

  final InvestigatorDepthV2 depth;
  final String label;
  final String description;
}

final class InvestigatorEvidenceReferenceV2 {
  const InvestigatorEvidenceReferenceV2({
    required this.evidenceId,
    required this.label,
  });

  factory InvestigatorEvidenceReferenceV2.fromJson(Map<String, Object?> json) =>
      InvestigatorEvidenceReferenceV2(
        evidenceId: _string(json, 'evidence_id'),
        label: _string(json, 'label'),
      );

  final String evidenceId;
  final String label;
}

final class InvestigatorSafeActionV2 {
  const InvestigatorSafeActionV2({
    required this.actionId,
    required this.title,
    required this.explanation,
  });

  factory InvestigatorSafeActionV2.fromJson(Map<String, Object?> json) =>
      InvestigatorSafeActionV2(
        actionId: _string(json, 'action_id'),
        title: _string(json, 'title'),
        explanation: _string(json, 'explanation'),
      );

  final String actionId;
  final String title;
  final String explanation;
}

final class InvestigatorConceptV2 {
  const InvestigatorConceptV2({
    required this.conceptId,
    required this.title,
    required this.learnTopicId,
  });

  factory InvestigatorConceptV2.fromJson(Map<String, Object?> json) =>
      InvestigatorConceptV2(
        conceptId: _string(json, 'concept_id'),
        title: _string(json, 'title'),
        learnTopicId: _string(json, 'learn_topic_id'),
      );

  final String conceptId;
  final String title;
  final String learnTopicId;
}

final class InvestigatorLimitationV2 {
  const InvestigatorLimitationV2({
    required this.limitationId,
    required this.explanation,
  });

  factory InvestigatorLimitationV2.fromJson(Map<String, Object?> json) =>
      InvestigatorLimitationV2(
        limitationId: _string(json, 'limitation_id'),
        explanation: _string(json, 'explanation'),
      );

  final String limitationId;
  final String explanation;
}

final class InvestigatorAnswerV2 {
  const InvestigatorAnswerV2({
    required this.intent,
    required this.depth,
    required this.answer,
    required this.evidenceReferences,
    required this.safeActions,
    required this.educationalConcepts,
    required this.limitations,
    this.whyThisMatters,
  });

  factory InvestigatorAnswerV2.fromJson(Map<String, Object?> json) =>
      InvestigatorAnswerV2(
        intent: InvestigatorIntentV2.parse(json['intent']),
        depth: InvestigatorDepthV2.parse(json['depth']),
        answer: _string(json, 'answer'),
        whyThisMatters: _optionalString(json, 'why_this_matters'),
        evidenceReferences: _models(
          json,
          'evidence_references',
          InvestigatorEvidenceReferenceV2.fromJson,
        ),
        safeActions: _models(
          json,
          'safe_actions',
          InvestigatorSafeActionV2.fromJson,
        ),
        educationalConcepts: _models(
          json,
          'educational_concepts',
          InvestigatorConceptV2.fromJson,
        ),
        limitations: _models(
          json,
          'limitations',
          InvestigatorLimitationV2.fromJson,
        ),
      );

  final InvestigatorIntentV2 intent;
  final InvestigatorDepthV2 depth;
  final String answer;
  final String? whyThisMatters;
  final List<InvestigatorEvidenceReferenceV2> evidenceReferences;
  final List<InvestigatorSafeActionV2> safeActions;
  final List<InvestigatorConceptV2> educationalConcepts;
  final List<InvestigatorLimitationV2> limitations;
}

final class InvestigatorSessionV2 {
  const InvestigatorSessionV2({
    required this.overview,
    required this.followUps,
    required this.depthOptions,
    required this.customQuestionMaxCharacters,
  });

  factory InvestigatorSessionV2.fromJson(Map<String, Object?> json) {
    _requireVersion(json, 'schema_version', 'investigator-response-2.0.0');
    _requireVersion(
      json,
      'capability_version',
      'investigator-capabilities-2.0.0',
    );
    _requireVersion(json, 'response_mode', 'deterministic_only');
    return InvestigatorSessionV2(
      overview: InvestigatorAnswerV2.fromJson(
        _map(json, 'deterministic_overview'),
      ),
      followUps: _models(
        json,
        'supported_follow_ups',
        InvestigatorFollowUpV2.fromJson,
      ),
      depthOptions: _models(
        json,
        'depth_options',
        InvestigatorDepthOptionV2.fromJson,
      ),
      customQuestionMaxCharacters: _integer(
        json,
        'custom_question_max_characters',
      ),
    );
  }

  final InvestigatorAnswerV2 overview;
  final List<InvestigatorFollowUpV2> followUps;
  final List<InvestigatorDepthOptionV2> depthOptions;
  final int customQuestionMaxCharacters;
}

final class InvestigatorResponseV2 {
  const InvestigatorResponseV2({
    required this.answer,
    required this.suggestedFollowUps,
    required this.fallbackUsed,
    this.boundaryReason,
  });

  factory InvestigatorResponseV2.fromJson(Map<String, Object?> json) {
    _requireVersion(json, 'schema_version', 'investigator-response-2.0.0');
    _requireVersion(json, 'response_mode', 'deterministic_only');
    return InvestigatorResponseV2(
      answer: InvestigatorAnswerV2.fromJson(_map(json, 'answer')),
      suggestedFollowUps: _models(
        json,
        'suggested_follow_ups',
        InvestigatorFollowUpV2.fromJson,
      ),
      boundaryReason: _optionalString(json, 'boundary_reason'),
      fallbackUsed: _boolean(json, 'fallback_used'),
    );
  }

  final InvestigatorAnswerV2 answer;
  final List<InvestigatorFollowUpV2> suggestedFollowUps;
  final String? boundaryReason;
  final bool fallbackUsed;
}

String _string(Map<String, Object?> json, String key) {
  final value = json[key];
  if (value is! String || value.trim().isEmpty) {
    throw FormatException('Expected non-empty string for $key');
  }
  return value;
}

String? _optionalString(Map<String, Object?> json, String key) {
  final value = json[key];
  if (value == null) return null;
  if (value is! String || value.trim().isEmpty) {
    throw FormatException('Expected string or null for $key');
  }
  return value;
}

int _integer(Map<String, Object?> json, String key) {
  final value = json[key];
  if (value is! int) throw FormatException('Expected integer for $key');
  return value;
}

bool _boolean(Map<String, Object?> json, String key) {
  final value = json[key];
  if (value is! bool) throw FormatException('Expected boolean for $key');
  return value;
}

Map<String, Object?> _map(Map<String, Object?> json, String key) {
  final value = json[key];
  if (value is Map<String, Object?>) return value;
  if (value is Map<String, dynamic>) return value.cast<String, Object?>();
  throw FormatException('Expected object for $key');
}

List<T> _models<T>(
  Map<String, Object?> json,
  String key,
  T Function(Map<String, Object?>) parse,
) {
  final value = json[key];
  if (value is! List<Object?>) throw FormatException('Expected list for $key');
  return List<T>.unmodifiable(
    value.map((item) {
      if (item is Map<String, Object?>) return parse(item);
      if (item is Map<String, dynamic>) {
        return parse(item.cast<String, Object?>());
      }
      throw FormatException('Expected object item for $key');
    }),
  );
}

void _requireVersion(Map<String, Object?> json, String key, String expected) {
  if (json[key] != expected) {
    throw FormatException('Unsupported $key: ${json[key]}');
  }
}
