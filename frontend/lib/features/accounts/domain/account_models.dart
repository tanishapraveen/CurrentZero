import '../../../core/network/analysis_api_client.dart';

final class AccountUser {
  const AccountUser({
    required this.userId,
    required this.email,
    required this.emailVerified,
  });

  factory AccountUser.fromJson(Map<String, Object?> json) => AccountUser(
    userId: json['user_id'] as String,
    email: json['email'] as String,
    emailVerified: json['email_verified'] as bool,
  );

  final String userId;
  final String email;
  final bool emailVerified;
}

final class AnalysisHistoryItem {
  const AnalysisHistoryItem({
    required this.analysisId,
    required this.inputType,
    required this.status,
    required this.risk,
    required this.confidence,
    required this.createdAt,
  });

  factory AnalysisHistoryItem.fromJson(Map<String, Object?> json) =>
      AnalysisHistoryItem(
        analysisId: json['analysis_id'] as String,
        inputType: json['input_type'] as String,
        status: json['status'] as String,
        risk: json['risk'] as String?,
        confidence: json['confidence'] as String?,
        createdAt: DateTime.parse(json['created_at'] as String),
      );

  final String analysisId;
  final String inputType;
  final String status;
  final String? risk;
  final String? confidence;
  final DateTime createdAt;
}

final class SavedAnalysisDetail {
  const SavedAnalysisDetail({
    required this.analysisId,
    required this.inputType,
    required this.risk,
    required this.confidence,
    required this.uncertainty,
    required this.recommendedAction,
  });

  factory SavedAnalysisDetail.fromJson(Map<String, Object?> json) {
    final analysis = jsonMap(json['analysis']);
    return SavedAnalysisDetail(
      analysisId: analysis['analysis_id'] as String,
      inputType: analysis['input_type'] as String,
      risk: analysis['risk'] as String?,
      confidence: analysis['confidence'] as String?,
      uncertainty: jsonMap(analysis['uncertainty'])['summary'] as String,
      recommendedAction:
          jsonMap(analysis['recommended_action'])['summary'] as String,
    );
  }

  final String analysisId;
  final String inputType;
  final String? risk;
  final String? confidence;
  final String uncertainty;
  final String recommendedAction;
}

final class TransferPreview {
  const TransferPreview({required this.candidates, required this.selectedIds});

  factory TransferPreview.fromJson(Map<String, Object?> json) =>
      TransferPreview(
        candidates: _jsonList(json['candidates'])
            .map((item) => AnalysisHistoryItem.fromJson(jsonMap(item)))
            .toList(growable: false),
        selectedIds: _jsonList(
          json['selected_analysis_ids'],
        ).cast<String>().toList(growable: false),
      );

  final List<AnalysisHistoryItem> candidates;
  final List<String> selectedIds;
}

final class TopicProgressItem {
  const TopicProgressItem({
    required this.conceptId,
    required this.attempts,
    required this.correctAttempts,
    this.lastAttemptAt,
  });

  factory TopicProgressItem.fromJson(Map<String, Object?> json) =>
      TopicProgressItem(
        conceptId: json['concept_id'] as String,
        attempts: json['attempts'] as int,
        correctAttempts: json['correct_attempts'] as int,
        lastAttemptAt: json['last_attempt_at'] == null
            ? null
            : DateTime.parse(json['last_attempt_at'] as String),
      );

  final String conceptId;
  final int attempts;
  final int correctAttempts;
  final DateTime? lastAttemptAt;
}

final class KnowledgeAttemptItem {
  const KnowledgeAttemptItem({
    required this.conceptId,
    required this.correct,
    required this.createdAt,
  });

  factory KnowledgeAttemptItem.fromJson(Map<String, Object?> json) =>
      KnowledgeAttemptItem(
        conceptId: json['concept_id'] as String,
        correct: json['correct'] as bool,
        createdAt: DateTime.parse(json['created_at'] as String),
      );

  final String conceptId;
  final bool correct;
  final DateTime createdAt;
}

final class ProgressSummary {
  const ProgressSummary({
    required this.totalAttempts,
    required this.correctAttempts,
    required this.topicsStarted,
    required this.topics,
    this.recentAttempts = const <KnowledgeAttemptItem>[],
  });

  factory ProgressSummary.fromJson(Map<String, Object?> json) =>
      ProgressSummary(
        totalAttempts: json['total_attempts'] as int,
        correctAttempts: json['correct_attempts'] as int,
        topicsStarted: json['topics_started'] as int,
        topics: _jsonList(json['topics'])
            .map((item) => TopicProgressItem.fromJson(jsonMap(item)))
            .toList(growable: false),
        recentAttempts: _jsonList(json['recent_attempts'])
            .map((item) => KnowledgeAttemptItem.fromJson(jsonMap(item)))
            .toList(growable: false),
      );

  final int totalAttempts;
  final int correctAttempts;
  final int topicsStarted;
  final List<TopicProgressItem> topics;
  final List<KnowledgeAttemptItem> recentAttempts;
}

List<Object?> _jsonList(Object? value) {
  if (value is List<Object?>) {
    return value;
  }
  throw const FormatException('Expected a JSON list');
}
