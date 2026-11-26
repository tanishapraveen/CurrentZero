import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/learn_models.dart';
import 'package:security_analyzer_v1/features/education/presentation/learn_page.dart';

import 'support/fixtures.dart';

final class FixtureLearnGateway implements LearnGateway {
  int topicCalls = 0;

  @override
  Future<LearnTopicDetail> loadTopic(String topicId) async {
    topicCalls += 1;
    return learnTopicDetailFixture().topic;
  }

  @override
  Future<LearnTopicList> loadTopics() async => learnTopicListFixture();
}

Widget _app(LearnGateway gateway, {Size size = const Size(800, 700)}) {
  return MaterialApp(
    home: MediaQuery(
      data: MediaQueryData(size: size),
      child: Scaffold(body: LearnPage(gateway: gateway)),
    ),
  );
}

void main() {
  test(
    'public Learn contracts parse and requests omit temporary session',
    () async {
      const session = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA';
      final requests = <http.Request>[];
      var call = 0;
      final responses = <Map<String, Object?>>[
        readJsonFixture('url_analysis_passive_development.json'),
        readJsonFixture('learn_topics.json'),
        readJsonFixture('learn_topic_url_structure.json'),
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
      final gateway = HttpLearnGateway(apiClient);

      await apiClient.post('/api/v1/analyses/url', <String, Object?>{
        'url': 'https://example.com',
      });
      final topics = await gateway.loadTopics();
      final detail = await gateway.loadTopic('understanding_url_structure');

      expect(topics.topics, hasLength(6));
      expect(detail.topicId, 'understanding_url_structure');
      expect(requests[1].url.path, '/api/v1/learn/topics');
      expect(
        requests[2].url.path,
        '/api/v1/learn/topics/understanding_url_structure',
      );
      for (final request in requests.skip(1)) {
        expect(
          request.headers.containsKey(AnalysisApiClient.temporarySessionHeader),
          isFalse,
        );
      }
    },
  );

  test('Learn practice rejects a missing correct option', () {
    final response = Map<String, Object?>.from(
      readJsonFixture('learn_topic_url_structure.json'),
    );
    final topic = Map<String, Object?>.from(response['topic']! as Map);
    final practice = Map<String, Object?>.from(topic['practice']! as Map)
      ..['correct_answer_id'] = 'missing';
    topic['practice'] = practice;
    response['topic'] = topic;

    expect(
      () => LearnTopicDetailResponse.fromJson(response),
      throwsFormatException,
    );
  });

  testWidgets('narrow Learn flow opens a topic and completes practice', (
    tester,
  ) async {
    final gateway = FixtureLearnGateway();
    await tester.pumpWidget(_app(gateway));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);
    expect(find.text('Understanding URL structure'), findsOneWidget);
    expect(find.text('QR-code risks'), findsOneWidget);

    await tester.tap(
      find.byKey(const Key('learn-topic-understanding_url_structure')),
    );
    await tester.pumpAndSettle();

    expect(gateway.topicCalls, 1);
    expect(find.byKey(const Key('learn-topic-detail')), findsOneWidget);
    expect(find.text('The idea'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('A safer habit'),
      260,
      scrollable: find.byType(Scrollable).last,
    );
    expect(find.text('A safer habit'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.byKey(const Key('learn-practice')),
      260,
      scrollable: find.byType(Scrollable).last,
    );
    expect(find.byKey(const Key('learn-practice')), findsOneWidget);

    await tester.scrollUntilVisible(
      find.byKey(const Key('learn-practice-portal_host')),
      220,
      scrollable: find.byType(Scrollable).last,
    );
    await tester.tap(find.byKey(const Key('learn-practice-portal_host')));
    await tester.pump();
    await tester.ensureVisible(find.byKey(const Key('check-learn-practice')));
    await tester.tap(find.byKey(const Key('check-learn-practice')));
    await tester.pump();

    expect(find.byKey(const Key('learn-practice-feedback')), findsOneWidget);
    expect(find.textContaining('Good catch.'), findsOneWidget);

    await tester.tap(find.byKey(const Key('learn-back-button')));
    await tester.pump();
    expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);
  });

  testWidgets('wide Learn layout keeps topic list beside lesson detail', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(1100, 800));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    await tester.pumpWidget(
      _app(FixtureLearnGateway(), size: const Size(1100, 800)),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('learn-empty-detail')), findsOneWidget);
    await tester.tap(
      find.byKey(const Key('learn-topic-understanding_url_structure')),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);
    expect(find.byKey(const Key('learn-topic-detail')), findsOneWidget);
    expect(find.byKey(const Key('learn-back-button')), findsNothing);
    expect(tester.takeException(), isNull);
  });
}
