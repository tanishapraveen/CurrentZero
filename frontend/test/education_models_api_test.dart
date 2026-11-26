import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';

import 'support/fixtures.dart';

void main() {
  test('parses every canonical analysis-derived education contract', () {
    final investigator = investigatorResponseFixture();
    final check = knowledgeCheckFixture();
    final answer = knowledgeCheckAnswerFixture();
    final today = todayYouLearnedFixture();

    expect(investigator.providerMode, InvestigatorProviderMode.deterministic);
    expect(investigator.groundingStatus, GroundingStatus.notRequired);
    expect(investigator.fallbackUsed, isFalse);
    expect(investigator.fallbackReason, FallbackReason.providerDisabled);
    expect(investigator.risk?.name, 'caution');
    expect(investigator.confidence?.name, 'moderate');
    expect(investigator.explanations, isNotEmpty);
    expect(check.status, KnowledgeCheckStatus.available);
    expect(check.options, hasLength(3));
    expect(answer.correct, isTrue);
    expect(today.concepts, isNotEmpty);
    expect(today.safeHabit, isNotEmpty);
  });

  test('rejects unknown education enums rather than guessing', () {
    final json = Map<String, Object?>.from(
      readJsonFixture('investigator_url_deterministic.json'),
    )..['grounding_status'] = 'maybe_grounded';

    expect(() => InvestigatorReport.fromJson(json), throwsFormatException);
  });

  test('typed education gateway sends only reference and answer IDs', () async {
    const session = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';
    const analysisId = '00000000-0000-4000-8000-000000000001';
    final requests = <http.Request>[];
    var call = 0;
    final responses = <Map<String, Object?>>[
      readJsonFixture('url_analysis_passive_development.json'),
      readJsonFixture('investigator_url_deterministic.json'),
      readJsonFixture('knowledge_check_url.json'),
      readJsonFixture('knowledge_check_answer_url_correct.json'),
      readJsonFixture('today_you_learned_url.json'),
    ];
    final client = MockClient((request) async {
      requests.add(request);
      final response = http.Response(
        jsonEncode(responses[call]),
        200,
        headers: call == 0
            ? const {
                'content-type': 'application/json',
                'x-quishguard-temporary-session': session,
              }
            : const {'content-type': 'application/json'},
      );
      call += 1;
      return response;
    });
    final apiClient = AnalysisApiClient(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );
    final gateway = HttpEducationGateway(apiClient);

    await apiClient.post('/api/v1/analyses/url', <String, Object?>{
      'url': 'https://example.com',
    });
    await gateway.loadInvestigator(analysisId);
    await gateway.loadKnowledgeCheck(analysisId);
    await gateway.answerKnowledgeCheck(
      analysisId: analysisId,
      checkId: 'check_safe_verification',
      selectedAnswerId: 'known_method',
    );
    await gateway.loadTodayYouLearned(analysisId);

    expect(requests[1].method, 'POST');
    expect(requests[1].body, isEmpty);
    expect(requests[2].method, 'GET');
    expect(requests[3].method, 'POST');
    expect(jsonDecode(requests[3].body), <String, Object?>{
      'check_id': 'check_safe_verification',
      'selected_answer_id': 'known_method',
    });
    expect(requests[4].method, 'GET');
    for (final request in requests.skip(1)) {
      expect(
        request.headers[AnalysisApiClient.temporarySessionHeader],
        session,
      );
      expect(request.url.path, contains(analysisId));
      expect(request.body, isNot(contains('correct_answer_id')));
      expect(request.body, isNot(contains('evidence_ids')));
    }
  });
}
