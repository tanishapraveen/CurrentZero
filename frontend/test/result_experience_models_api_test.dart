import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/results_experience/data/result_experience_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

import 'support/fixtures.dart';

void main() {
  test('parses the canonical V2 result experience without an analysis ID', () {
    final result = resultExperienceFixture();

    expect(result.schemaVersion, 'result-experience-2.2.0');
    expect(result.compositionPolicyVersion, 'result-composition-policy-2.2.2');
    expect(result.inputType, InputType.url);
    expect(result.risk, RiskLevel.caution);
    expect(
      result.immediateSafeAction.sourceActionId,
      result.recommendedActionId,
    );
    expect(result.nextSteps, isNotEmpty);
    expect(result.attackAnatomy.status, AnatomyAvailability.empty);
    expect(result.saferExample?.synthetic, isTrue);
    expect(
      readJsonFixture('result_experience_url_v2.json'),
      isNot(contains('analysis_id')),
    );
  });

  test('rejects unknown V2 composition enums rather than guessing', () {
    final json = Map<String, Object?>.from(
      readJsonFixture('result_experience_url_v2.json'),
    );
    final anatomy = Map<String, Object?>.from(
      json['attack_anatomy']! as Map<String, Object?>,
    )..['status'] = 'probably_empty';
    json['attack_anatomy'] = anatomy;

    expect(() => ResultExperience.fromJson(json), throwsFormatException);
  });

  test('typed V2 gateway sends a private bodyless POST', () async {
    const session = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';
    const analysisId = '00000000-0000-4000-8000-000000000001';
    final requests = <http.Request>[];
    var call = 0;
    final client = MockClient((request) async {
      requests.add(request);
      final response = call == 0
          ? http.Response(
              jsonEncode(
                readJsonFixture('url_analysis_passive_development.json'),
              ),
              200,
              headers: const {
                'content-type': 'application/json',
                'x-quishguard-temporary-session': session,
              },
            )
          : http.Response(
              jsonEncode(readJsonFixture('result_experience_url_v2.json')),
              200,
              headers: const {'content-type': 'application/json'},
            );
      call += 1;
      return response;
    });
    final apiClient = AnalysisApiClient(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );
    final gateway = HttpResultExperienceGateway(apiClient);

    await apiClient.post('/api/v1/analyses/url', <String, Object?>{
      'url': 'https://example.com',
    });
    final result = await gateway.loadResultExperience(analysisId);

    expect(result.inputType, InputType.url);
    expect(requests[1].method, 'POST');
    expect(requests[1].body, isEmpty);
    expect(
      requests[1].url.path,
      '/api/v2/analyses/$analysisId/result-experience',
    );
    expect(
      requests[1].headers[AnalysisApiClient.temporarySessionHeader],
      session,
    );
  });

  test('detector adapters preserve each input-specific authority', () {
    final url = DetectorResultViewData.fromAnalysis(
      passiveDevelopmentResultFixture(),
    );
    final qr = DetectorResultViewData.fromQr(qrTextResponseFixture());
    final message = DetectorResultViewData.fromMessage(
      messageResponseFixture(),
    );

    expect(url.inputType, InputType.url);
    expect(url.primaryEvidence, isNotNull);
    expect(qr.inputType, InputType.qr);
    expect(qr.risk, isNull);
    expect(qr.decoderVersion, isNotNull);
    expect(message.inputType, InputType.sms);
    expect(message.risk, RiskLevel.highRisk);
  });
}
