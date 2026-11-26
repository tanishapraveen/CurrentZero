final class LearnTopicSummary {
  const LearnTopicSummary({
    required this.topicId,
    required this.title,
    required this.summary,
  });

  factory LearnTopicSummary.fromJson(Map<String, Object?> json) {
    return LearnTopicSummary(
      topicId: _string(json, 'topic_id'),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
    );
  }

  final String topicId;
  final String title;
  final String summary;
}

final class LearnTopicList {
  const LearnTopicList({
    required this.schemaVersion,
    required this.topics,
    required this.catalogVersion,
  });

  factory LearnTopicList.fromJson(Map<String, Object?> json) {
    return LearnTopicList(
      schemaVersion: _string(json, 'schema_version'),
      topics: _objectList(json, 'topics', LearnTopicSummary.fromJson),
      catalogVersion: _string(json, 'catalog_version'),
    );
  }

  final String schemaVersion;
  final List<LearnTopicSummary> topics;
  final String catalogVersion;
}

final class LearnPracticeOption {
  const LearnPracticeOption({required this.answerId, required this.text});

  factory LearnPracticeOption.fromJson(Map<String, Object?> json) {
    return LearnPracticeOption(
      answerId: _string(json, 'answer_id'),
      text: _string(json, 'text'),
    );
  }

  final String answerId;
  final String text;
}

final class LearnPracticeItem {
  const LearnPracticeItem({
    required this.prompt,
    required this.options,
    required this.correctAnswerId,
    required this.explanation,
  });

  factory LearnPracticeItem.fromJson(Map<String, Object?> json) {
    final item = LearnPracticeItem(
      prompt: _string(json, 'prompt'),
      options: _objectList(json, 'options', LearnPracticeOption.fromJson),
      correctAnswerId: _string(json, 'correct_answer_id'),
      explanation: _string(json, 'explanation'),
    );
    if (!item.options.any(
      (option) => option.answerId == item.correctAnswerId,
    )) {
      throw const FormatException(
        'correct_answer_id must reference a practice option',
      );
    }
    return item;
  }

  final String prompt;
  final List<LearnPracticeOption> options;
  final String correctAnswerId;
  final String explanation;
}

final class LearnTopicDetail extends LearnTopicSummary {
  const LearnTopicDetail({
    required super.topicId,
    required super.title,
    required super.summary,
    required this.explanation,
    required this.example,
    required this.warningSigns,
    required this.saferAction,
    required this.conceptIds,
    required this.practice,
  });

  factory LearnTopicDetail.fromJson(Map<String, Object?> json) {
    final practiceValue = json['practice'];
    return LearnTopicDetail(
      topicId: _string(json, 'topic_id'),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      explanation: _string(json, 'explanation'),
      example: _string(json, 'example'),
      warningSigns: _stringList(json, 'warning_signs'),
      saferAction: _string(json, 'safer_action'),
      conceptIds: _stringList(json, 'concept_ids'),
      practice: practiceValue == null
          ? null
          : LearnPracticeItem.fromJson(_map(practiceValue, 'practice')),
    );
  }

  final String explanation;
  final String example;
  final List<String> warningSigns;
  final String saferAction;
  final List<String> conceptIds;
  final LearnPracticeItem? practice;
}

final class LearnTopicDetailResponse {
  const LearnTopicDetailResponse({
    required this.schemaVersion,
    required this.topic,
    required this.catalogVersion,
  });

  factory LearnTopicDetailResponse.fromJson(Map<String, Object?> json) {
    return LearnTopicDetailResponse(
      schemaVersion: _string(json, 'schema_version'),
      topic: LearnTopicDetail.fromJson(_map(json['topic'], 'topic')),
      catalogVersion: _string(json, 'catalog_version'),
    );
  }

  final String schemaVersion;
  final LearnTopicDetail topic;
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
