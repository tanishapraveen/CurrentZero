import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';

void main() {
  test('retains a server-issued temporary session only in memory', () async {
    const issued = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';
    final captured = <http.Request>[];
    final client = MockClient((request) async {
      captured.add(request);
      return http.Response(
        jsonEncode(<String, Object?>{'sequence': captured.length}),
        200,
        headers: captured.length == 1
            ? const {
                'content-type': 'application/json',
                'x-quishguard-temporary-session': issued,
              }
            : const {'content-type': 'application/json'},
      );
    });
    final apiClient = AnalysisApiClient(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );

    await apiClient.post('/api/v1/analyses/url', <String, Object?>{
      'url': 'https://example.com',
    });
    await apiClient.post('/api/v1/analyses/url', <String, Object?>{
      'url': 'https://example.org',
    });

    expect(
      captured.first.headers[AnalysisApiClient.temporarySessionHeader],
      isNull,
    );
    expect(
      captured.last.headers[AnalysisApiClient.temporarySessionHeader],
      issued,
    );
  });

  test('ignores malformed server session identifiers', () async {
    late http.Request secondRequest;
    var calls = 0;
    final client = MockClient((request) async {
      calls += 1;
      if (calls == 2) {
        secondRequest = request;
      }
      return http.Response(
        '{"ok":true}',
        200,
        headers: const {
          'content-type': 'application/json',
          'x-quishguard-temporary-session': 'predictable',
        },
      );
    });
    final apiClient = AnalysisApiClient(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
    );

    await apiClient.post('/first', const <String, Object?>{});
    await apiClient.post('/second', const <String, Object?>{});

    expect(
      secondRequest.headers[AnalysisApiClient.temporarySessionHeader],
      isNull,
    );
  });

  test('Web transport sends CSRF for mutations and never a bearer', () async {
    late http.Request request;
    final client = MockClient((candidate) async {
      request = candidate;
      return http.Response('{"ok":true}', 200);
    });
    final apiClient = AnalysisApiClient(
      client: client,
      baseUri: Uri.parse('http://127.0.0.1:8000'),
      transport: ApiTransport.web,
    )..useWebCsrf('AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA');

    await apiClient.post('/mutation', const <String, Object?>{});

    expect(request.headers[AnalysisApiClient.csrfHeader], isNotNull);
    expect(request.headers['Authorization'], isNull);
  });

  test('native transport sends only its explicit bearer credential', () async {
    final captured = <http.Request>[];
    final client = MockClient((request) async {
      captured.add(request);
      return http.Response('{"ok":true}', 200);
    });
    final apiClient =
        AnalysisApiClient(
            client: client,
            baseUri: Uri.parse('http://127.0.0.1:8000'),
            transport: ApiTransport.native,
          )
          ..useWebCsrf('BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB')
          ..useNativeAuthenticatedToken(
            'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA',
          );

    await apiClient.post('/authenticated', const <String, Object?>{});
    await apiClient.post(
      '/login',
      const <String, Object?>{},
      includeSession: false,
    );

    expect(
      captured.first.headers['Authorization'],
      'Bearer AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA',
    );
    expect(captured.first.headers[AnalysisApiClient.csrfHeader], isNull);
    expect(captured.last.headers['Authorization'], isNull);
  });
}
