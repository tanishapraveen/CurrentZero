import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/application/investigator_v2_controller.dart';
import 'package:security_analyzer_v1/features/education/data/investigator_v2_api.dart';
import 'package:security_analyzer_v1/features/education/domain/investigator_v2_models.dart';
import 'package:security_analyzer_v1/features/education/presentation/investigator_v2_panel.dart';

Map<String, Object?> _answer({
  String intent = 'why_flagged',
  String depth = 'simple',
  String text = 'The strongest supplied clue is the displayed domain pattern.',
}) => <String, Object?>{
  'intent': intent,
  'depth': depth,
  'answer': text,
  'why_this_matters': 'It can help you pause before following the request.',
  'evidence_references': <Object?>[
    <String, Object?>{
      'evidence_id': 'domain_pattern',
      'label': 'Displayed domain pattern',
    },
  ],
  'safe_actions': <Object?>[
    <String, Object?>{
      'action_id': 'verify_official_channel',
      'title': 'Verify another way',
      'explanation': 'Use contact details you already trust.',
    },
  ],
  'educational_concepts': <Object?>[
    <String, Object?>{
      'concept_id': 'suspicious_domains',
      'title': 'Suspicious domains',
      'learn_topic_id': 'suspicious_domains',
    },
  ],
  'limitations': <Object?>[
    <String, Object?>{
      'limitation_id': 'passive_only',
      'explanation': 'The destination was not opened.',
    },
  ],
};

List<Object?> _followUps() => <Object?>[
  <String, Object?>{
    'follow_up_id': 'most_important',
    'intent': 'most_important_clue',
    'label': 'Which clue matters most?',
    'evidence_id': null,
  },
  <String, Object?>{
    'follow_up_id': 'verify',
    'intent': 'how_to_verify_safely',
    'label': 'How can I verify this safely?',
    'evidence_id': null,
  },
  <String, Object?>{
    'follow_up_id': 'limits',
    'intent': 'what_was_not_checked',
    'label': 'What was not checked?',
    'evidence_id': null,
  },
];

Map<String, Object?> _sessionJson() => <String, Object?>{
  'schema_version': 'investigator-response-2.0.0',
  'capability_version': 'investigator-capabilities-2.0.0',
  'response_mode': 'deterministic_only',
  'deterministic_overview': _answer(),
  'supported_follow_ups': _followUps(),
  'depth_options': <Object?>[
    <String, Object?>{
      'depth': 'simple',
      'label': 'Simple',
      'description': 'A short explanation in everyday language.',
    },
    <String, Object?>{
      'depth': 'detailed',
      'label': 'Detailed',
      'description': 'More context about how the evidence fits together.',
    },
    <String, Object?>{
      'depth': 'technical',
      'label': 'Technical',
      'description': 'Deeper mechanics without adding certainty.',
    },
  ],
  'custom_question_max_characters': 500,
  'generator_version': 'deterministic-investigator-v2-1.0.0',
};

Map<String, Object?> _responseJson({
  String intent = 'most_important_clue',
  String depth = 'detailed',
  String? text,
}) => <String, Object?>{
  'schema_version': 'investigator-response-2.0.0',
  'response_mode': 'deterministic_only',
  'answer': _answer(
    intent: intent,
    depth: depth,
    text: text ?? '$depth answer for $intent.',
  ),
  'grounding': <String, Object?>{
    'status': 'passed',
    'used_evidence_ids': <Object?>['domain_pattern'],
    'used_concept_ids': <Object?>['suspicious_domains'],
    'safe_action_ids': <Object?>['verify_official_channel'],
    'limitation_ids': <Object?>['passive_only'],
  },
  'suggested_follow_ups': _followUps(),
  'boundary_reason': null,
  'fallback_used': false,
  'generator_version': 'deterministic-investigator-v2-1.0.0',
};

final class _FixtureGateway implements InvestigatorV2Gateway {
  _FixtureGateway({this.sessionCompleter, this.failResponses = false});

  final Completer<InvestigatorSessionV2>? sessionCompleter;
  final bool failResponses;
  bool rateLimited = false;
  int responseCalls = 0;
  InvestigatorDepthV2? lastDepth;
  InvestigatorIntentV2? lastIntent;

  @override
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(String analysisId) =>
      sessionCompleter?.future ??
      Future<InvestigatorSessionV2>.value(
        InvestigatorSessionV2.fromJson(_sessionJson()),
      );

  @override
  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  }) async {
    responseCalls += 1;
    lastDepth = depth;
    lastIntent = intent;
    if (rateLimited) {
      throw const ApiException(
        code: 'investigator_rate_limited',
        message: 'rate limited',
        statusCode: 429,
        retryAfterSeconds: 3,
      );
    }
    if (failResponses) {
      throw const ApiException(
        code: 'investigator_response_failed',
        message: 'The answer could not be prepared.',
        statusCode: 503,
      );
    }
    return InvestigatorResponseV2.fromJson(
      _responseJson(intent: intent.wireValue, depth: depth.wireValue),
    );
  }
}

final class _DeferredCall {
  _DeferredCall({required this.intent, required this.depth});

  final InvestigatorIntentV2 intent;
  final InvestigatorDepthV2 depth;
  final Completer<InvestigatorResponseV2> completion =
      Completer<InvestigatorResponseV2>();
}

final class _DeferredGateway implements InvestigatorV2Gateway {
  final List<_DeferredCall> calls = <_DeferredCall>[];

  @override
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(String analysisId) =>
      Future<InvestigatorSessionV2>.value(
        InvestigatorSessionV2.fromJson(_sessionJson()),
      );

  @override
  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  }) {
    final call = _DeferredCall(intent: intent, depth: depth);
    calls.add(call);
    return call.completion.future;
  }

  void complete(int index, {required String text}) {
    final call = calls[index];
    call.completion.complete(
      InvestigatorResponseV2.fromJson(
        _responseJson(
          intent: call.intent.wireValue,
          depth: call.depth.wireValue,
          text: text,
        ),
      ),
    );
  }
}

Widget _panel(
  InvestigatorV2Gateway gateway, {
  Size size = const Size(800, 900),
  TextScaler textScaler = TextScaler.noScaling,
  bool reducedMotion = false,
}) => MaterialApp(
  home: MediaQuery(
    data: MediaQueryData(
      size: size,
      textScaler: textScaler,
      disableAnimations: reducedMotion,
    ),
    child: Scaffold(
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(12),
        child: InvestigatorV2Panel(
          analysisId: '00000000-0000-4000-8000-000000000001',
          gateway: gateway,
          staticFallbackExplanation:
              'The static explanation remains available.',
        ),
      ),
    ),
  ),
);

void main() {
  test(
    'repeated guided questions reuse answers per controller and detail',
    () async {
      final gateway = _FixtureGateway();
      final controller = InvestigatorV2Controller(
        gateway: gateway,
        analysisId: 'one',
      );
      await controller.load();
      final question = controller.currentFollowUps.first;
      await controller.askFollowUp(question);
      await controller.askFollowUp(question);
      expect(gateway.responseCalls, 1);
      controller.selectDepth(InvestigatorDepthV2.detailed);
      await Future<void>.delayed(Duration.zero);
      expect(gateway.responseCalls, 2);
      controller.selectDepth(InvestigatorDepthV2.simple);
      await Future<void>.delayed(Duration.zero);
      expect(gateway.responseCalls, 2);
      controller.dispose();
      final next = InvestigatorV2Controller(
        gateway: gateway,
        analysisId: 'two',
      );
      await next.load();
      await next.askFollowUp(question);
      expect(gateway.responseCalls, 3);
      next.dispose();
    },
  );

  testWidgets('cooldown respects Retry-After and keeps cached answers usable', (
    tester,
  ) async {
    final gateway = _FixtureGateway();
    final controller = InvestigatorV2Controller(
      gateway: gateway,
      analysisId: 'one',
    );
    await controller.load();
    final questions = controller.currentFollowUps;
    await controller.askFollowUp(questions.first);
    gateway.rateLimited = true;
    await controller.askFollowUp(questions[1]);
    expect(controller.retryInSeconds, 3);
    expect(controller.errorMessage, contains('3 seconds'));
    final calls = gateway.responseCalls;
    await controller.askFollowUp(questions[2]);
    expect(gateway.responseCalls, calls);
    await controller.askFollowUp(questions.first);
    expect(controller.errorMessage, isNull);
    expect(gateway.responseCalls, calls);
    await tester.pump(const Duration(seconds: 3));
    gateway.rateLimited = false;
    await controller.askFollowUp(questions[1]);
    expect(gateway.responseCalls, calls + 1);
    expect(controller.errorMessage, isNull);
    controller.dispose();
  });

  test('HTTP client retains safe Retry-After metadata', () async {
    final client = AnalysisApiClient(
      baseUri: Uri.parse('http://localhost:8000'),
      client: MockClient(
        (_) async => http.Response(
          jsonEncode({
            'error': {
              'code': 'investigator_rate_limited',
              'message': 'Wait',
              'details': <Object?>[],
            },
          }),
          429,
          headers: {'retry-after': '47'},
        ),
      ),
    );
    await expectLater(
      client.get('/test'),
      throwsA(
        isA<ApiException>().having(
          (e) => e.retryAfterSeconds,
          'retry seconds',
          47,
        ),
      ),
    );
  });
  test('models reject unknown contracts and parse reviewed contracts', () {
    final session = InvestigatorSessionV2.fromJson(_sessionJson());

    expect(session.followUps, hasLength(3));
    expect(session.depthOptions, hasLength(3));
    expect(session.customQuestionMaxCharacters, 500);

    final invalid = Map<String, Object?>.from(_sessionJson())
      ..['schema_version'] = 'investigator-response-9.0.0';
    expect(
      () => InvestigatorSessionV2.fromJson(invalid),
      throwsFormatException,
    );
  });

  test(
    'HTTP gateway uses additive routes and sends no inferred custom intent',
    () async {
      final requests = <http.Request>[];
      final client = AnalysisApiClient(
        client: MockClient((request) async {
          requests.add(request);
          return http.Response(
            jsonEncode(
              request.method == 'GET' ? _sessionJson() : _responseJson(),
            ),
            200,
            headers: const {'content-type': 'application/json'},
          );
        }),
        baseUri: Uri.parse('http://127.0.0.1:8000'),
      );
      final gateway = HttpInvestigatorV2Gateway(client);

      await gateway.loadInvestigatorV2Session('analysis one');
      await gateway.respondToInvestigatorV2(
        analysisId: 'analysis one',
        intent: InvestigatorIntentV2.customAnalysisQuestion,
        depth: InvestigatorDepthV2.simple,
        customQuestion: 'Which clue matters?',
      );

      expect(
        requests.first.url.path,
        '/api/v2/analyses/analysis%20one/investigator/session',
      );
      expect(
        requests.last.url.path,
        '/api/v2/analyses/analysis%20one/investigator/respond',
      );
      expect(jsonDecode(requests.last.body), <String, Object?>{
        'question_intent': 'custom_analysis_question',
        'depth': 'simple',
        'custom_question': 'Which clue matters?',
      });
      expect(requests.last.body, isNot(contains('inferred_intent')));
    },
  );

  testWidgets('depth changes regenerate one visibly distinct current answer', (
    tester,
  ) async {
    final gateway = _FixtureGateway();
    await tester.pumpWidget(_panel(gateway));
    await tester.pumpAndSettle();

    expect(
      find.byKey(const Key('investigator-v2-current-answer')),
      findsOneWidget,
    );
    expect(find.text('What would you like to understand?'), findsOneWidget);
    expect(find.text('0/500'), findsNothing);
    expect(
      find.byKey(const Key('investigator-v2-custom-question')),
      findsNothing,
    );
    expect(find.text('Cyber Investigator'), findsOneWidget);
    expect(find.text('Deterministic'), findsNothing);
    expect(find.textContaining('No conversation is saved'), findsNothing);

    await tester.ensureVisible(
      find.byKey(const Key('investigator-depth-detailed')),
    );
    await tester.tap(find.byKey(const Key('investigator-depth-detailed')));
    await tester.pumpAndSettle();

    expect(gateway.responseCalls, 1);
    expect(gateway.lastDepth, InvestigatorDepthV2.detailed);
    expect(gateway.lastIntent, InvestigatorIntentV2.whyFlagged);
    expect(find.text('detailed answer for why_flagged.'), findsOneWidget);
    expect(find.text('Current answer · Detailed'), findsOneWidget);

    await tester.ensureVisible(
      find.byKey(const Key('investigator-depth-technical')),
    );
    await tester.tap(find.byKey(const Key('investigator-depth-technical')));
    await tester.pumpAndSettle();

    expect(gateway.responseCalls, 2);
    expect(find.text('technical answer for why_flagged.'), findsOneWidget);
    expect(find.text('detailed answer for why_flagged.'), findsNothing);

    await tester.ensureVisible(
      find.byKey(const Key('investigator-depth-simple')),
    );
    await tester.tap(find.byKey(const Key('investigator-depth-simple')));
    await tester.pumpAndSettle();

    expect(gateway.responseCalls, 2);
    expect(
      find.text('The strongest supplied clue is the displayed domain pattern.'),
      findsOneWidget,
    );
    expect(
      find.byKey(const Key('investigator-v2-current-answer')),
      findsOneWidget,
    );
  });

  testWidgets(
    'guided answer appears after its controls without stealing focus and replaces once',
    (tester) async {
      final semantics = tester.ensureSemantics();
      final gateway = _DeferredGateway();
      await tester.pumpWidget(_panel(gateway));
      await tester.pumpAndSettle();

      final firstQuestion = find.byKey(
        const Key('investigator-follow-up-limits'),
      );
      await tester.ensureVisible(firstQuestion);
      await tester.tap(firstQuestion);
      await tester.pump();
      final focusAfterSubmission = FocusManager.instance.primaryFocus;
      expect(gateway.calls, hasLength(1));
      expect(find.text('Preparing a simple answer.'), findsOneWidget);
      gateway.complete(0, text: 'Answer about unavailable checks.');
      await tester.pumpAndSettle();

      expect(FocusManager.instance.primaryFocus, same(focusAfterSubmission));
      expect(
        tester
            .getTopLeft(find.byKey(const Key('investigator-v2-current-answer')))
            .dy,
        greaterThan(tester.getBottomLeft(firstQuestion).dy),
      );
      expect(
        find.bySemanticsLabel(
          'What was not checked? answered at simple detail.',
        ),
        findsOneWidget,
      );
      expect(find.text('Answer about unavailable checks.'), findsOneWidget);
      expect(
        find.byKey(const Key('investigator-v2-current-answer')),
        findsOneWidget,
      );

      expect(
        Focus.of(
          tester.element(
            find.byKey(const Key('investigator-v2-current-answer')),
          ),
        ).canRequestFocus,
        isTrue,
      );

      final replacement = find.byKey(
        const Key('investigator-follow-up-most_important'),
      );
      await tester.ensureVisible(replacement);
      await tester.tap(replacement);
      await tester.pump();
      expect(gateway.calls, hasLength(2));
      gateway.complete(1, text: 'Replacement strongest-clue answer.');
      await tester.pumpAndSettle();

      expect(find.text('Replacement strongest-clue answer.'), findsOneWidget);
      expect(find.text('Answer about unavailable checks.'), findsNothing);
      expect(
        find.byKey(const Key('investigator-v2-current-answer')),
        findsOneWidget,
      );
      semantics.dispose();
    },
  );

  testWidgets('loading is static with reduced motion', (tester) async {
    final gateway = _FixtureGateway(
      sessionCompleter: Completer<InvestigatorSessionV2>(),
    );
    await tester.pumpWidget(_panel(gateway, reducedMotion: true));
    await tester.pump();

    expect(find.byIcon(Icons.hourglass_top), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsNothing);
  });

  testWidgets('320 pixel layout at 200 percent text has no overflow', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final gateway = _DeferredGateway();
    await tester.pumpWidget(
      _panel(
        gateway,
        size: const Size(320, 900),
        textScaler: const TextScaler.linear(2),
      ),
    );
    await tester.pumpAndSettle();

    final question = find.byKey(const Key('investigator-follow-up-limits'));
    await tester.ensureVisible(question);
    await tester.tap(question);
    await tester.pump();
    gateway.complete(0, text: 'A readable answer at enlarged text.');
    await tester.pumpAndSettle();
    await tester.ensureVisible(
      find.byKey(const Key('investigator-v2-current-answer')),
    );

    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('investigator-v2-panel')), findsOneWidget);
    expect(find.text('A readable answer at enlarged text.'), findsOneWidget);
  });

  test(
    'late stale depth response cannot replace the selected answer',
    () async {
      final gateway = _DeferredGateway();
      final controller = InvestigatorV2Controller(
        gateway: gateway,
        analysisId: 'analysis',
      );
      addTearDown(controller.dispose);

      await controller.load();
      final initial = controller.currentAnswer;
      final first = controller.askFollowUp(controller.session!.followUps.first);
      await Future<void>.delayed(Duration.zero);

      expect(gateway.calls, hasLength(1));
      expect(gateway.calls.first.depth, InvestigatorDepthV2.simple);

      controller.selectDepth(InvestigatorDepthV2.technical);
      expect(controller.depth, InvestigatorDepthV2.technical);
      expect(gateway.calls, hasLength(1));

      gateway.complete(0, text: 'Late simple answer.');
      await first;
      await Future<void>.delayed(Duration.zero);

      expect(gateway.calls, hasLength(2));
      expect(gateway.calls.last.depth, InvestigatorDepthV2.technical);
      expect(controller.currentAnswer, same(initial));

      gateway.complete(1, text: 'Current technical answer.');
      await Future<void>.delayed(Duration.zero);

      expect(controller.currentAnswer?.answer, 'Current technical answer.');
      expect(controller.currentAnswer?.depth, InvestigatorDepthV2.technical);
      expect(controller.state, InvestigatorV2State.ready);
    },
  );

  test(
    'controller preserves the previous answer when a response fails',
    () async {
      final gateway = _FixtureGateway(failResponses: true);
      final controller = InvestigatorV2Controller(
        gateway: gateway,
        analysisId: 'analysis',
      );
      addTearDown(controller.dispose);

      await controller.load();
      final initial = controller.currentAnswer;
      await controller.askFollowUp(controller.session!.followUps.first);

      expect(initial, isNotNull);
      expect(controller.currentAnswer, same(initial));
      expect(controller.state, InvestigatorV2State.ready);
      expect(controller.errorMessage, 'The answer could not be prepared.');
    },
  );
}
