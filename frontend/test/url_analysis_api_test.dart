import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

import 'support/fixtures.dart';

void main() {
  test('HTTP gateway submits JSON and parses the canonical result', () async {
    late http.Request capturedRequest;
    final client = MockClient((request) async {
      capturedRequest = request;
      return http.Response(
        jsonEncode(readJsonFixture('url_analysis_passive_development.json')),
        200,
        headers: const {'content-type': 'application/json'},
      );
    });
    final gateway = HttpUrlAnalysisGateway(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );

    final result = await gateway.analyzeUrl(
      'https://example.com/security-check',
    );

    expect(capturedRequest.url.path, '/api/v1/analyses/url');
    expect(capturedRequest.headers['Content-Type'], 'application/json');
    expect(jsonDecode(capturedRequest.body), <String, Object?>{
      'url': 'https://example.com/security-check',
    });
    expect(result.risk?.level, RiskLevel.caution);
  });

  test('HTTP gateway parses a typed validation error', () async {
    final client = MockClient(
      (_) async => http.Response(
        jsonEncode(readJsonFixture('validation_error.json')),
        422,
        headers: const {'content-type': 'application/json'},
      ),
    );
    final gateway = HttpUrlAnalysisGateway(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );

    await expectLater(
      gateway.analyzeUrl('not a url'),
      throwsA(
        isA<ApiException>()
            .having((error) => error.code, 'code', 'validation_error')
            .having((error) => error.statusCode, 'status', 422)
            .having((error) => error.details.single.field, 'field', 'url'),
      ),
    );
  });

  test('HTTP gateway safely handles unreadable responses', () async {
    final client = MockClient((_) async => http.Response('<html>', 502));
    final gateway = HttpUrlAnalysisGateway(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );

    await expectLater(
      gateway.analyzeUrl('https://example.com'),
      throwsA(
        isA<ApiException>().having(
          (error) => error.code,
          'code',
          'invalid_response',
        ),
      ),
    );
  });
}
