import '../../shared_analysis/domain/user_context_input.dart';
import '../../url_analysis/domain/analysis_models.dart';

enum MessageType {
  email,
  sms;

  String get wireValue => name;
}

enum RequestedActionType {
  openLink,
  provideCredentials,
  provideVerificationCode,
  makePayment,
  providePersonalInformation,
  downloadOrOpen,
  contactAlternate,
  disableSecurity,
  verifyAccount;

  factory RequestedActionType.parse(String value) => switch (value) {
    'open_link' => RequestedActionType.openLink,
    'provide_credentials' => RequestedActionType.provideCredentials,
    'provide_verification_code' => RequestedActionType.provideVerificationCode,
    'make_payment' => RequestedActionType.makePayment,
    'provide_personal_information' =>
      RequestedActionType.providePersonalInformation,
    'download_or_open' => RequestedActionType.downloadOrOpen,
    'contact_alternate' => RequestedActionType.contactAlternate,
    'disable_security' => RequestedActionType.disableSecurity,
    'verify_account' => RequestedActionType.verifyAccount,
    _ => throw FormatException('Unknown requested action type: $value'),
  };
}

final class MessageSubmission {
  const MessageSubmission({
    required this.messageType,
    required this.body,
    this.displayedSender,
    this.subject,
    this.claimedOrganization,
    this.userContext,
  });

  final MessageType messageType;
  final String body;
  final String? displayedSender;
  final String? subject;
  final String? claimedOrganization;
  final UserContextInput? userContext;

  Map<String, Object?> toJson() => <String, Object?>{
    'message_type': messageType.wireValue,
    'body': body,
    if (displayedSender != null) 'displayed_sender': displayedSender,
    if (subject != null) 'subject': subject,
    if (claimedOrganization != null)
      'claimed_organization': claimedOrganization,
    if (userContext != null) 'user_context': userContext!.toJson(),
  };
}

final class RequestedAction {
  const RequestedAction({
    required this.actionId,
    required this.actionType,
    required this.summary,
    required this.supportingEvidenceIds,
    required this.inferred,
  });

  factory RequestedAction.fromJson(Map<String, Object?> json) {
    return RequestedAction(
      actionId: _string(json, 'action_id'),
      actionType: RequestedActionType.parse(_string(json, 'action_type')),
      summary: _string(json, 'summary'),
      supportingEvidenceIds: _stringList(json, 'supporting_evidence_ids'),
      inferred: _bool(json, 'inferred'),
    );
  }

  final String actionId;
  final RequestedActionType actionType;
  final String summary;
  final List<String> supportingEvidenceIds;
  final bool inferred;
}

final class UrlProcessingSummary {
  const UrlProcessingSummary({
    required this.detectedCount,
    required this.uniqueCount,
    required this.analyzedCount,
    required this.skippedCount,
    required this.failedCount,
    required this.limit,
  });

  factory UrlProcessingSummary.fromJson(Map<String, Object?> json) {
    return UrlProcessingSummary(
      detectedCount: _int(json, 'detected_count'),
      uniqueCount: _int(json, 'unique_count'),
      analyzedCount: _int(json, 'analyzed_count'),
      skippedCount: _int(json, 'skipped_count'),
      failedCount: _int(json, 'failed_count'),
      limit: _int(json, 'limit'),
    );
  }

  final int detectedCount;
  final int uniqueCount;
  final int analyzedCount;
  final int skippedCount;
  final int failedCount;
  final int limit;
}

final class UrlSubanalysisFailure {
  const UrlSubanalysisFailure({required this.code, required this.summary});

  factory UrlSubanalysisFailure.fromJson(Map<String, Object?> json) {
    return UrlSubanalysisFailure(
      code: _string(json, 'code'),
      summary: _string(json, 'summary'),
    );
  }

  final String code;
  final String summary;
}

final class MessageUrlAnalysis {
  const MessageUrlAnalysis({
    required this.occurrenceIndex,
    required this.analysis,
    required this.failure,
  });

  factory MessageUrlAnalysis.fromJson(Map<String, Object?> json) {
    return MessageUrlAnalysis(
      occurrenceIndex: _int(json, 'occurrence_index'),
      analysis: json['analysis'] == null
          ? null
          : AnalysisResult.fromJson(_map(json['analysis'], 'analysis')),
      failure: json['failure'] == null
          ? null
          : UrlSubanalysisFailure.fromJson(_map(json['failure'], 'failure')),
    );
  }

  final int occurrenceIndex;
  final AnalysisResult? analysis;
  final UrlSubanalysisFailure? failure;
}

final class ContextualCaution {
  const ContextualCaution({
    required this.summary,
    required this.concernIds,
    required this.verificationSteps,
    required this.userProvided,
    required this.affectsTechnicalRisk,
  });

  factory ContextualCaution.fromJson(Map<String, Object?> json) {
    return ContextualCaution(
      summary: _string(json, 'summary'),
      concernIds: _stringList(json, 'concern_ids'),
      verificationSteps: _stringList(json, 'verification_steps'),
      userProvided: _bool(json, 'user_provided'),
      affectsTechnicalRisk: _bool(json, 'affects_technical_risk'),
    );
  }

  final String summary;
  final List<String> concernIds;
  final List<String> verificationSteps;
  final bool userProvided;
  final bool affectsTechnicalRisk;
}

final class MessageAnalysisResult {
  const MessageAnalysisResult({
    required this.analysis,
    required this.messageType,
    required this.requestedActions,
    required this.urlProcessing,
    required this.urlAnalyses,
    required this.contextualCaution,
  });

  factory MessageAnalysisResult.fromJson(Map<String, Object?> json) {
    return MessageAnalysisResult(
      analysis: AnalysisResult.fromJson(json),
      messageType: switch (_string(json, 'message_type')) {
        'email' => MessageType.email,
        'sms' => MessageType.sms,
        final value => throw FormatException('Unknown message type: $value'),
      },
      requestedActions: _objectList(
        json,
        'requested_actions',
        RequestedAction.fromJson,
      ),
      urlProcessing: UrlProcessingSummary.fromJson(
        _map(json['url_processing'], 'url_processing'),
      ),
      urlAnalyses: _objectList(
        json,
        'url_analyses',
        MessageUrlAnalysis.fromJson,
      ),
      contextualCaution: json['contextual_caution'] == null
          ? null
          : ContextualCaution.fromJson(
              _map(json['contextual_caution'], 'contextual_caution'),
            ),
    );
  }

  final AnalysisResult analysis;
  final MessageType messageType;
  final List<RequestedAction> requestedActions;
  final UrlProcessingSummary urlProcessing;
  final List<MessageUrlAnalysis> urlAnalyses;
  final ContextualCaution? contextualCaution;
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
