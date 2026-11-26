import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_discovery.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/results_experience/presentation/result_discovery_widgets.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

import 'support/fixtures.dart';

Map<String, Object?> _evidence(
  String id,
  String concept, {
  bool userProvided = false,
  String importance = 'high',
}) => {
  'evidence_id': id,
  'category': 'message_content',
  'title': 'Fixture clue $id',
  'explanation': 'A bounded fixture explanation.',
  'observed_value': 'Request type only; value hidden.',
  'importance': importance,
  'source': 'message_analysis',
  'reliability': 'moderate',
  'user_provided': userProvided,
  'educational_concept': concept,
};

DetectorResultViewData _result({
  InputType type = InputType.sms,
  List<Map<String, Object?>>? evidence,
  String? risk = 'caution',
}) {
  final json = readJsonFixture('url_analysis_passive_development.json');
  json['input_type'] = type.name;
  json['suspicious_evidence'] =
      evidence ??
      [_evidence('message_verification_code_request', 'credential_requests')];
  json['protective_evidence'] = <Object?>[];
  json['risk'] = risk == null ? null : {'level': risk};
  if (risk == null) {
    json['confidence'] = null;
    json['status'] = 'failed';
  }
  return DetectorResultViewData.fromAnalysis(AnalysisResult.fromJson(json));
}

Widget _host(Widget child, {bool reduced = false, double scale = 1}) =>
    MaterialApp(
      theme: AppTheme.dark,
      home: MediaQuery(
        data: MediaQueryData(
          disableAnimations: reduced,
          textScaler: TextScaler.linear(scale),
        ),
        child: Scaffold(body: SingleChildScrollView(child: child)),
      ),
    );

void main() {
  test(
    'brand lookalike teaches the spelling clue and recommends its lesson',
    () {
      final result = _result(
        type: InputType.url,
        evidence: [_evidence('brand_lookalike_domain', 'suspicious_domains')],
      );
      final clue = result.suspiciousEvidence.single;
      expect(clueTitle(clue), contains('imitates'));
      expect(clueTakeaway(clue), contains('0 instead of o'));
      expect(suggestResultLesson(result).lessonId, 'lookalike_domains');
    },
  );
  test('aggregate link warning does not hide a specific request lesson', () {
    for (final type in InputType.values) {
      final result = _result(
        type: type,
        evidence: [
          _evidence('message_caution_url', 'suspicious_domains'),
          _evidence(
            'message_delivery_problem',
            'urgency_and_social_engineering',
          ),
        ],
      );
      expect(suggestResultLesson(result).lessonId, 'delivery_scams');
      expect(
        suggestResultLesson(result).evidenceId,
        'message_delivery_problem',
      );
      expect(result.risk, RiskLevel.caution);
    }
  });

  testWidgets('aggregate and no-warning clues hide internal rule counts', (
    tester,
  ) async {
    for (final id in [
      'message_caution_url',
      'message_high_risk_url',
      'message_low_risk_urls',
      'message_no_sensitive_action_detected',
      'message_no_manipulation_detected',
    ]) {
      final result = _result(evidence: [_evidence(id, 'safe_verification')]);
      await tester.pumpWidget(_host(ResultClueScene(detector: result)));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('result-clue-observed')), findsNothing);
      expect(
        clueMeaning(result.suspiciousEvidence.first),
        isNot(contains('rule matches')),
      );
      expect(result.suspiciousEvidence.first.observedValue, isNotNull);
    }
  });

  for (final type in InputType.values) {
    testWidgets('${type.name} keeps the submitted input above its clues', (
      tester,
    ) async {
      final image = type == InputType.qr || type == InputType.screenshot;
      final input = image
          ? 'my-upload-${type.name}.png'
          : type == InputType.url
          ? 'https://paypal-login.example.com/verify'
          : 'Please review the school notice at https://example.com/help.';
      final json = readJsonFixture('url_analysis_passive_development.json');
      json['input_type'] = type.name;
      json['suspicious_evidence'] = [
        _evidence('brand_domain_mismatch', 'suspicious_domains'),
      ];
      json['protective_evidence'] = [
        {
          ..._evidence('registered_domain_identified', 'url_structure'),
          'observed_value': 'example.com',
        },
      ];
      final result = DetectorResultViewData.fromAnalysis(
        AnalysisResult.fromJson(json),
      );
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: result,
            originalText: image ? null : input,
            uploadedFilename: image ? input : null,
          ),
        ),
      );
      await tester.pumpAndSettle();
      final preview = find.byKey(const Key('result-original-input-value'));
      expect(tester.widget<Text>(preview).data, input);
      expect(
        tester.getTopLeft(preview).dy,
        lessThan(tester.getTopLeft(find.byKey(const Key('result-clue-0'))).dy),
      );
      expect(find.byKey(const Key('result-domain-reveal')), findsNothing);
      expect(find.text('example.com'), findsNothing);
      // The input is inert even when it contains a URL.
      expect(
        find.ancestor(of: preview, matching: find.byType(TextButton)),
        findsNothing,
      );
      await tester.ensureVisible(find.text('The main website name was found'));
      await tester.tap(find.text('The main website name was found'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('result-domain-reveal')), findsOneWidget);
      expect(find.text('example.com'), findsOneWidget);
      expect(tester.widget<Text>(preview).data, input);
      await tester.ensureVisible(find.byKey(const Key('result-clue-0')));
      await tester.tap(find.byKey(const Key('result-clue-0')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('result-domain-reveal')), findsNothing);
      expect(tester.widget<Text>(preview).data, input);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets(
    'missing and replaced inputs never use an extracted domain as the original',
    (tester) async {
      final result = _result(type: InputType.url, evidence: []);
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: result,
            originalText: 'https://first.example.com/help',
          ),
        ),
      );
      await tester.pumpAndSettle();
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: result,
            originalText: 'https://second.example.org/help',
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('https://first.example.com/help'), findsNothing);
      expect(find.text('https://second.example.org/help'), findsOneWidget);
      await tester.pumpWidget(_host(ResultClueScene(detector: result)));
      await tester.pumpAndSettle();
      expect(find.text('https://second.example.org/help'), findsNothing);
      expect(
        find.text('The original input is no longer available.'),
        findsOneWidget,
      );
    },
  );

  testWidgets('long original links wrap at narrow width with enlarged text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final input = 'https://${'long-name.' * 20}example.com/verify';
    await tester.pumpWidget(
      _host(
        ResultClueScene(
          detector: _result(type: InputType.url),
          originalText: input,
        ),
        scale: 2,
      ),
    );
    await tester.pumpAndSettle();
    expect(
      tester
          .widget<Text>(find.byKey(const Key('result-original-input-value')))
          .data,
      input,
    );
    expect(tester.takeException(), isNull);
  });

  test('takeaways teach a transferable concept for every detector', () {
    for (final type in InputType.values) {
      final evidence = discoveryEvidence(_result(type: type)).first;
      expect(
        clueTakeaway(evidence),
        contains('can let someone into your account'),
      );
      expect(clueTakeaway(evidence), isNot(evidence.explanation));
      expect(clueTakeaway(evidence), isNot(evidence.observedValue));
    }
    final domain = Evidence.fromJson(
      _evidence('registered_domain_identified', 'url_structure'),
    );
    expect(clueTakeaway(domain), contains('main website name'));
    expect(clueTakeaway(domain), isNot(contains('was found')));
    final calm = Evidence.fromJson(
      _evidence('message_no_manipulation_detected', 'safe_verification'),
    );
    expect(clueTakeaway(calm), contains('do not prove'));
  });
  test(
    'delivery and identity clues do not become password lessons through broad concepts',
    () {
      for (final id in [
        'message_delivery_information_request',
        'message_delivery_problem',
      ]) {
        final clue = Evidence.fromJson(_evidence(id, 'credential_requests'));
        expect(clueTakeaway(clue), contains('delivery company'));
        expect(clueTakeaway(clue), isNot(contains('password')));
        expect(clueMeaning(clue), clueTakeaway(clue));
      }
      final identity = Evidence.fromJson(
        _evidence(
          'message_identity_information_request',
          'credential_requests',
        ),
      );
      expect(clueTakeaway(identity), contains('impersonate'));
      expect(clueTakeaway(identity), isNot(contains('sign-in code')));
      final unknown = Evidence.fromJson(
        _evidence('future_rule', 'credential_requests'),
      );
      expect(clueTakeaway(unknown), contains('If you are unsure'));
    },
  );
  test('discovery choices keep readable colors on paper and navy panels', () {
    for (final paper in [false, true]) {
      final theme = ResultPalette.chips(paper: paper);
      expect(
        theme.backgroundColor,
        paper ? Colors.white : ResultPalette.surface,
      );
      expect(theme.selectedColor, ResultPalette.blue);
      expect(
        ResultPalette.choiceLabel(paper: paper, selected: true).color,
        ResultPalette.ink,
      );
      expect(theme.labelStyle!.color, paper ? ResultPalette.ink : Colors.white);
    }
  });

  test(
    'clues are deduplicated and user context cannot become technical evidence',
    () {
      final result = _result(
        evidence: [
          _evidence('context', 'credential_requests', userProvided: true),
          _evidence(
            'message_urgency',
            'urgency_and_social_engineering',
            importance: 'medium',
          ),
          _evidence(
            'message_verification_code_request',
            'credential_requests',
            importance: 'critical',
          ),
          _evidence('message_urgency', 'urgency_and_social_engineering'),
        ],
      );
      final clues = discoveryEvidence(result);
      expect(clues.map((e) => e.evidenceId), [
        'message_verification_code_request',
        'message_urgency',
      ]);
      expect(result.suspiciousEvidence.length, 4);
      expect(result.risk, RiskLevel.caution);
      expect(clueMeaning(clues.first), contains('could'));
    },
  );

  test('lesson matches evidence rather than input type or risk label', () {
    for (final type in InputType.values) {
      final suggestion = suggestResultLesson(_result(type: type));
      expect(suggestion.lessonId, 'mfa_basics');
      expect(suggestion.evidenceId, 'message_verification_code_request');
    }
    expect(
      suggestResultLesson(_result(risk: 'low_risk')).lessonId,
      'mfa_basics',
    );
    expect(
      suggestResultLesson(_result(risk: null)).evidenceId,
      'message_verification_code_request',
    );
  });

  test('all suggested lessons exist in the shipped catalog', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    final catalog = (await BundledLearningStudioGateway(
      rootBundle,
    ).loadCatalog()).catalog;
    for (final (concept, expected) in [
      ('url_structure', 'suspicious_urls'),
      ('suspicious_domains', 'suspicious_urls'),
      ('credential_requests', 'credential_requests'),
      ('qr_code_risks', 'qr_phishing'),
      ('urgency_and_social_engineering', 'social_engineering_basics'),
      ('safe_verification', 'safe_verification'),
    ]) {
      final suggestion = suggestResultLesson(
        _result(evidence: [_evidence('fixture', concept)]),
      );
      expect(suggestion.lessonId, expected);
      expect(catalog.lesson(suggestion.lessonId), isNotNull);
    }
  });

  test(
    'no-evidence and unclassified results recommend a general habit honestly',
    () {
      for (final result in [
        _result(evidence: [], risk: 'low_risk'),
        _result(evidence: [], risk: null),
      ]) {
        final suggestion = suggestResultLesson(result);
        expect(suggestion.lessonId, 'safe_verification');
        expect(suggestion.evidenceId, isNull);
        expect(suggestion.reason, contains('Not enough clues'));
      }
    },
  );

  test('unknown evidence preserves the server wording', () {
    final evidence = Evidence.fromJson(
      _evidence('future_rule', 'safe_verification'),
    );
    expect(clueTitle(evidence), evidence.title);
    expect(clueMeaning(evidence), evidence.explanation);
  });

  test('specific clues recommend their closest shipped lesson', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    final catalog = (await BundledLearningStudioGateway(
      rootBundle,
    ).loadCatalog()).catalog;
    const expected = {
      'encoded_characters': 'url_encoding',
      'internationalized_domain': 'homoglyphs_idn',
      'known_url_shortener': 'redirect_concepts',
      'brand_domain_mismatch': 'lookalike_domains',
      'many_subdomains': 'domain_structure',
      'https_transport': 'domain_structure',
      'url_userinfo_deception': 'suspicious_urls',
      'message_credential_request': 'credential_requests',
      'message_verification_code_request': 'mfa_basics',
      'message_payment_request': 'payment_scams',
      'message_delivery_problem': 'delivery_scams',
      'message_delivery_information_request': 'delivery_scams',
      'message_personal_information_request': 'personal_information_safety',
      'message_impersonation': 'message_impersonation',
      'message_threat': 'urgency_and_pressure',
    };
    for (final entry in expected.entries) {
      final suggestion = suggestResultLesson(
        _result(evidence: [_evidence(entry.key, 'safe_verification')]),
      );
      expect(suggestion.lessonId, entry.value, reason: entry.key);
      expect(suggestion.evidenceId, entry.key);
      expect(catalog.lesson(suggestion.lessonId), isNotNull);
    }
  });

  test(
    'screenshot OCR gets simple wording without changing evidence identity',
    () {
      final json = _evidence(
        'screenshot_verification_code_request',
        'credential_requests',
      )..['source'] = 'screenshot_ocr';
      final evidence = Evidence.fromJson(json);
      expect(clueTitle(evidence), 'A private code is being requested');
      expect(clueMeaning(evidence), contains('could let someone else sign in'));
      expect(evidence.evidenceId, 'screenshot_verification_code_request');
      expect(evidence.reliability, ConfidenceLevel.moderate);
    },
  );

  for (final type in InputType.values) {
    testWidgets(
      '${type.name} uses its own clue scene without a real clickable destination',
      (tester) async {
        final result = _result(type: type);
        await tester.pumpWidget(_host(ResultClueScene(detector: result)));
        await tester.pumpAndSettle();
        expect(find.byKey(const Key('result-clue-meaning')), findsOneWidget);
        expect(find.textContaining('temporary account key'), findsOneWidget);
        expect(find.byType(SelectableText), findsNothing);
        expect(
          find.textContaining('Request type only; value hidden.'),
          findsOneWidget,
        );
        expect(tester.takeException(), isNull);
        expect(result.risk, RiskLevel.caution);
      },
    );
  }

  testWidgets(
    'clue selection reveals actual evidence, not inferred message quotes',
    (tester) async {
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: _result(
              evidence: [
                _evidence(
                  'message_verification_code_request',
                  'credential_requests',
                  importance: 'critical',
                ),
                _evidence('message_urgency', 'urgency_and_social_engineering'),
                _evidence('third', 'safe_verification'),
                _evidence('fourth', 'safe_verification'),
              ],
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.text('The wording pushes you to hurry'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Urgent wording alone does not prove a scam'),
        findsOneWidget,
      );
      expect(find.textContaining('temporary account key'), findsNothing);
      await tester.ensureVisible(find.text('See all 4 clues'));
      await tester.tap(find.text('See all 4 clues'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('result-clue-3')), findsOneWidget);
    },
  );

  testWidgets(
    'unclassified QR text does not invent a decoded link or warning',
    (tester) async {
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: DetectorResultViewData.fromQr(qrTextResponseFixture()),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(
        find.text('There is not enough evidence for a clue reveal.'),
        findsOneWidget,
      );
      expect(find.text('Decoded link details'), findsNothing);
      expect(find.byKey(const Key('result-clue-0')), findsNothing);
    },
  );

  testWidgets(
    'low risk uses genuinely observed protective clues and retains uncertainty',
    (tester) async {
      await tester.pumpWidget(
        _host(
          ResultClueScene(
            detector: DetectorResultViewData.fromAnalysis(
              lowRiskResultFixture(),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('What this does—and does not—tell us'), findsOneWidget);
      expect(
        find.textContaining(
          'The website can still read it—even if it is a scam',
        ),
        findsOneWidget,
      );
    },
  );

  for (final exercise in DiscoveryExercise.values) {
    testWidgets(
      '${exercise.name} what-if is synthetic and shows why appearance is not proof',
      (tester) async {
        await tester.pumpWidget(_host(ResultWhatIf(exercise: exercise)));
        await tester.pumpAndSettle();
        expect(find.textContaining('made-up example'), findsOneWidget);
        expect(find.byKey(const Key('what-if-takeaway')), findsNothing);
        await tester.tap(find.byKey(const Key('what-if-1')));
        await tester.pumpAndSettle();
        expect(
          find.textContaining('Whenever you have a moment:'),
          findsOneWidget,
        );
        expect(find.byKey(const Key('what-if-takeaway')), findsOneWidget);
        await tester.tap(find.byKey(const Key('what-if-2')));
        await tester.pumpAndSettle();
        expect(find.text('EXAMPLE SERVICE'), findsOneWidget);
        expect(
          find.textContaining('Your analysis stays the same'),
          findsOneWidget,
        );
      },
    );
  }

  testWidgets('lesson card opens actual lesson using guarded shell callback', (
    tester,
  ) async {
    String? opened;
    await tester.pumpWidget(
      _host(
        ResultLearningLink(
          enabled: true,
          openLesson: (id) => opened = id,
          child: ResultLessonCard(detector: _result()),
        ),
      ),
    );
    await tester.runAsync(() async {
      await Future<void>.delayed(const Duration(milliseconds: 150));
    });
    await tester.pumpAndSettle();
    expect(find.text('MFA basics'), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('start-result-lesson')));
    await tester.tap(find.byKey(const Key('start-result-lesson')));
    expect(opened, 'mfa_basics');
  });

  testWidgets(
    'disabled Learning Studio does not advertise an unavailable lesson',
    (tester) async {
      await tester.pumpWidget(
        _host(ResultLessonCard(detector: _result(), learningEnabled: false)),
      );
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('start-result-lesson')), findsNothing);
    },
  );

  testWidgets(
    '320px and 200% text keep the new activities usable with reduced motion',
    (tester) async {
      tester.view.physicalSize = const Size(320, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.pumpWidget(
        _host(
          Column(
            children: [
              ResultClueScene(detector: _result()),
              const ResultWhatIf(exercise: DiscoveryExercise.website),
            ],
          ),
          reduced: true,
          scale: 2,
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Replay reveal'), findsNothing);
      expect(tester.takeException(), isNull);
    },
  );

  final items = [
    for (final category in [
      AnatomyCategory.pressure,
      AnatomyCategory.likelyGoal,
    ])
      AttackAnatomyItem(
        itemId: category.name,
        category: category,
        title: category.name,
        summary: 'A supplied ${category.name} explanation.',
        basis: AnatomyBasis.inferred,
        evidenceIds: const ['fixture'],
        educationalConcepts: const [EducationalConcept.credentialRequests],
        sourceActionId: null,
      ),
  ];

  testWidgets(
    'anatomy plays, pauses, steps, and stops without inventing statements',
    (tester) async {
      await tester.pumpWidget(
        _host(ResultAnatomyPlayer(items: items, inputType: InputType.sms)),
      );
      await tester.pumpAndSettle();
      expect(find.text('A supplied pressure explanation.'), findsOneWidget);
      await tester.tap(find.text('Play the breakdown'));
      await tester.pump(const Duration(seconds: 2));
      await tester.tap(find.text('Pause'));
      await tester.pump();
      await tester.tap(find.text('Next part'));
      await tester.pumpAndSettle();
      expect(find.text('A supplied likelyGoal explanation.'), findsOneWidget);
      expect(find.text('A possible explanation · 2/2'), findsOneWidget);
      await tester.tap(find.text('Play the breakdown'));
      await tester.pump(const Duration(seconds: 6));
      await tester.pump(const Duration(seconds: 6));
      await tester.pumpAndSettle();
      expect(find.text('Pause'), findsNothing);
    },
  );

  testWidgets('reduced-motion anatomy uses manual, keyboard-operable steps', (
    tester,
  ) async {
    await tester.pumpWidget(
      _host(
        ResultAnatomyPlayer(items: items, inputType: InputType.url),
        reduced: true,
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('anatomy-play')), findsNothing);
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.sendKeyEvent(LogicalKeyboardKey.space);
    await tester.pumpAndSettle();
    expect(find.text('A supplied likelyGoal explanation.'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
