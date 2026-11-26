import 'dart:convert';
import 'dart:io';

import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/education/domain/learn_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

Map<String, Object?> readJsonFixture(String name) {
  final source = File('../shared/fixtures/$name').readAsStringSync();
  final Object? decoded = jsonDecode(source);
  if (decoded is Map<String, Object?>) {
    return decoded;
  }
  if (decoded is Map<String, dynamic>) {
    return decoded.cast<String, Object?>();
  }
  throw FormatException('$name must contain a JSON object');
}

AnalysisResult passiveDevelopmentResultFixture() {
  return AnalysisResult.fromJson(
    readJsonFixture('url_analysis_passive_development.json'),
  );
}

AnalysisResult lowRiskResultFixture() {
  final json =
      Map<String, Object?>.from(
          readJsonFixture('url_analysis_passive_development.json'),
        )
        ..['risk'] = <String, Object?>{'level': 'low_risk'}
        ..['confidence'] = <String, Object?>{
          'level': 'low',
          'rationale':
              'Only passive lexical checks ran; unavailable checks still matter.',
        }
        ..['suspicious_evidence'] = <Object?>[];
  return AnalysisResult.fromJson(json);
}

AnalysisResult highRiskResultFixture() {
  final json = Map<String, Object?>.from(
    readJsonFixture('url_analysis_passive_development.json'),
  )..['risk'] = <String, Object?>{'level': 'high_risk'};
  return AnalysisResult.fromJson(json);
}

Map<String, Object?> qrUrlResponseJsonFixture() {
  return readJsonFixture('qr_analysis_url_development.json');
}

QrAnalysisResponse qrUrlResponseFixture() {
  return QrAnalysisResponse.fromJson(qrUrlResponseJsonFixture());
}

QrAnalysisResponse qrTextResponseFixture() {
  final json = Map<String, Object?>.from(qrUrlResponseJsonFixture())
    ..['content'] = <String, Object?>{
      'content_type': 'plain_text',
      'summary': 'The QR code contains plain text.',
      'payload_length': 18,
      'scheme_assumed': false,
    }
    ..['url_analysis'] = null;
  return QrAnalysisResponse.fromJson(json);
}

Map<String, Object?> messageResponseJsonFixture() {
  return readJsonFixture('message_analysis_development.json');
}

MessageAnalysisResult messageResponseFixture() {
  return MessageAnalysisResult.fromJson(messageResponseJsonFixture());
}

InvestigatorReport investigatorResponseFixture() {
  return InvestigatorReport.fromJson(
    readJsonFixture('investigator_url_deterministic.json'),
  );
}

KnowledgeCheck knowledgeCheckFixture() {
  return KnowledgeCheck.fromJson(readJsonFixture('knowledge_check_url.json'));
}

KnowledgeCheckAnswerResult knowledgeCheckAnswerFixture() {
  return KnowledgeCheckAnswerResult.fromJson(
    readJsonFixture('knowledge_check_answer_url_correct.json'),
  );
}

TodayYouLearned todayYouLearnedFixture() {
  return TodayYouLearned.fromJson(
    readJsonFixture('today_you_learned_url.json'),
  );
}

ResultExperience resultExperienceFixture() {
  return ResultExperience.fromJson(
    readJsonFixture('result_experience_url_v2.json'),
  );
}

LearnTopicList learnTopicListFixture() {
  return LearnTopicList.fromJson(readJsonFixture('learn_topics.json'));
}

LearnTopicDetailResponse learnTopicDetailFixture() {
  return LearnTopicDetailResponse.fromJson(
    readJsonFixture('learn_topic_url_structure.json'),
  );
}
