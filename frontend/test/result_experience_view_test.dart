import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/data/investigator_v2_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/education/domain/investigator_v2_models.dart';
import 'package:security_analyzer_v1/features/results_experience/data/result_experience_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/results_experience/presentation/result_experience_view.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/domain/screenshot_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

import 'support/fixtures.dart';

final class _FixtureResultGateway implements ResultExperienceGateway {
  _FixtureResultGateway(this.result);

  final ResultExperience result;

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) async =>
      result;
}

final class _LoadingResultGateway implements ResultExperienceGateway {
  final Completer<ResultExperience> completer = Completer<ResultExperience>();

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) =>
      completer.future;
}

final class _FailingResultGateway implements ResultExperienceGateway {
  @override
  Future<ResultExperience> loadResultExperience(String analysisId) {
    throw const ApiException(
      code: 'result_experience_unavailable',
      message: 'The educational result is temporarily unavailable.',
      statusCode: 503,
    );
  }
}

final class _FixtureEducationGateway
    implements EducationGateway, InvestigatorV2Gateway {
  int sessionCalls = 0;
  int answerCalls = 0;
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async {
    answerCalls++;
    final reference = knowledgeCheckAnswerFixture();
    return KnowledgeCheckAnswerResult(
      analysisId: analysisId,
      checkId: checkId,
      conceptId: reference.conceptId,
      selectedAnswerId: selectedAnswerId,
      correctAnswerId: reference.correctAnswerId,
      correct: selectedAnswerId == reference.correctAnswerId,
      explanation: reference.explanation,
    );
  }

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async =>
      investigatorResponseFixture();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();

  @override
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(
    String analysisId,
  ) async {
    sessionCalls++;
    return _investigatorV2Session();
  }

  @override
  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  }) async => throw StateError('This test does not request a follow-up.');
}

final class _GeneralEducationGateway extends _FixtureEducationGateway {
  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      KnowledgeCheck(
        schemaVersion: '1.0.0',
        analysisId: analysisId,
        status: KnowledgeCheckStatus.available,
        checkId: 'check_v2_safe_verification_guidance',
        conceptId: 'safe_verification',
        question: 'Which way gives you a separate check?',
        options: const [
          KnowledgeCheckOption(
            answerId: 'choice_1',
            text: 'Reply to the message.',
          ),
          KnowledgeCheckOption(
            answerId: 'choice_2',
            text: 'Open the app you already have.',
          ),
          KnowledgeCheckOption(
            answerId: 'choice_3',
            text: 'Call the number in the message.',
          ),
        ],
        evidenceIds: const [],
        catalogVersion: 'education-catalog-1.2.0',
      );
}

Widget _app(
  ResultExperienceGateway resultGateway, {
  Size size = const Size(900, 900),
  TextScaler textScaler = TextScaler.noScaling,
  bool reducedMotion = false,
  bool investigatorV2Enabled = false,
  DetectorResultViewData? detector,
  EducationGateway? educationGateway,
  String? originalText,
  String? uploadedFilename,
  String? qrWebsiteAddress,
}) {
  return MaterialApp(
    home: MediaQuery(
      data: MediaQueryData(
        size: size,
        textScaler: textScaler,
        disableAnimations: reducedMotion,
      ),
      child: Scaffold(
        body: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: ResultExperienceView(
            originalText: originalText,
            uploadedFilename: uploadedFilename,
            qrWebsiteAddress: qrWebsiteAddress,
            detector:
                detector ??
                DetectorResultViewData.fromAnalysis(
                  passiveDevelopmentResultFixture(),
                ),
            resultGateway: resultGateway,
            educationGateway: educationGateway ?? _FixtureEducationGateway(),
            investigatorV2Enabled: investigatorV2Enabled,
          ),
        ),
      ),
    ),
  );
}

DetectorResultViewData _insufficientScreenshotDetector() =>
    DetectorResultViewData.fromScreenshot(
      ScreenshotAnalysisResult.fromJson(<String, Object?>{
        'schema_version': 'screenshot-analysis-2.0.0',
        'analysis_id': '00000000-0000-4000-8000-000000000099',
        'status': 'insufficient_evidence',
        'risk': null,
        'confidence': null,
        'suspicious_evidence': <Object?>[],
        'protective_evidence': <Object?>[],
        'unavailable_checks': <Object?>[],
        'uncertainty': <String, Object?>{
          'summary': 'Not enough passive evidence.',
          'factors': <Object?>['No reliable visible text or QR content.'],
        },
        'recommended_action': <String, Object?>{
          'summary': 'Provide a clearer screenshot or verify independently.',
          'steps': <Object?>['Use an official route.'],
        },
        'model_version': 'development-screenshot-decision-table-2.0.0',
        'feature_schema_version': 'screenshot-features-2.0.0',
        'policy_version': 'composition-policy-2.2.0',
        'qr_findings': <Object?>[],
        'ocr': null,
      }),
    );

InvestigatorSessionV2 _investigatorV2Session() {
  final answer = <String, Object?>{
    'intent': 'why_flagged',
    'depth': 'simple',
    'answer': 'The supplied evidence explains this detector result.',
    'why_this_matters': null,
    'evidence_references': <Object?>[],
    'safe_actions': <Object?>[],
    'educational_concepts': <Object?>[],
    'limitations': <Object?>[],
  };
  final followUps = <Object?>[
    for (final (id, intent, label) in <(String, String, String)>[
      ('clue', 'most_important_clue', 'Which clue matters most?'),
      ('verify', 'how_to_verify_safely', 'How can I verify this safely?'),
      ('limits', 'what_was_not_checked', 'What was not checked?'),
    ])
      <String, Object?>{
        'follow_up_id': id,
        'intent': intent,
        'label': label,
        'evidence_id': null,
      },
  ];
  return InvestigatorSessionV2.fromJson(<String, Object?>{
    'schema_version': 'investigator-response-2.0.0',
    'capability_version': 'investigator-capabilities-2.0.0',
    'response_mode': 'deterministic_only',
    'deterministic_overview': answer,
    'supported_follow_ups': followUps,
    'depth_options': <Object?>[
      for (final (depth, label) in <(String, String)>[
        ('simple', 'Simple'),
        ('detailed', 'Detailed'),
        ('technical', 'Technical'),
      ])
        <String, Object?>{
          'depth': depth,
          'label': label,
          'description': '$label explanation detail.',
        },
    ],
    'custom_question_max_characters': 500,
    'generator_version': 'deterministic-investigator-v2-1.0.0',
  });
}

ResultExperience _richExperience({String inputType = 'sms'}) {
  final decoded = jsonDecode(
    jsonEncode(readJsonFixture('result_experience_url_v2.json')),
  );
  final json = (decoded as Map<String, dynamic>).cast<String, Object?>();
  json['input_type'] = inputType;
  json['attack_anatomy'] = <String, Object?>{
    'status': 'available',
    'items': <Object?>[
      <String, Object?>{
        'item_id': 'anatomy_pressure',
        'category': 'pressure',
        'title': 'Pressure',
        'summary': 'The wording encouraged action before an independent check.',
        'basis': 'observed',
        'evidence_ids': <String>['known_url_shortener'],
        'educational_concepts': <String>['safe_verification'],
        'source_action_id': null,
      },
      <String, Object?>{
        'item_id': 'anatomy_requested_action',
        'category': 'requested_action',
        'title': 'Opening Move',
        'summary':
            'Begin with a request that can feel ordinary. In an attack, that '
            'familiarity could lower hesitation and make a later request easier '
            'to accept.',
        'basis': 'inferred',
        'evidence_ids': <String>['known_url_shortener'],
        'educational_concepts': <String>['safe_verification'],
        'source_action_id': 'action_fixture',
      },
      <String, Object?>{
        'item_id': 'anatomy_likely_goal',
        'category': 'likely_goal',
        'title': 'Possible Goal',
        'summary':
            'An attacker may hope to build a more useful identity profile.',
        'basis': 'inferred',
        'evidence_ids': <String>['known_url_shortener'],
        'educational_concepts': <String>['safe_verification'],
        'source_action_id': 'action_fixture',
      },
      <String, Object?>{
        'item_id': 'anatomy_potential_outcome',
        'category': 'potential_outcome',
        'title': 'If It Worked',
        'summary':
            'The information could make a later impersonation attempt sound '
            'more believable. These are possible outcomes, not confirmed plans.',
        'basis': 'inferred',
        'evidence_ids': <String>['known_url_shortener'],
        'educational_concepts': <String>['safe_verification'],
        'source_action_id': 'action_fixture',
      },
    ],
    'empty_reason': null,
  };
  json['strategy'] = <String, Object?>{
    'title': 'Pattern to Notice',
    'insights': <Object?>[
      <String, Object?>{
        'insight_id': 'strategy_1',
        'title': 'Check the request another way',
        'explanation':
            'Keeping each step in a supplied channel prevents an independent check.',
        'evidence_ids': <String>['known_url_shortener'],
        'educational_concept': 'safe_verification',
      },
    ],
  };
  return ResultExperience.fromJson(json);
}

Future<void> _open(WidgetTester tester, String section) async {
  final target = find.byKey(Key('result-explore-$section'));
  await tester.ensureVisible(target);
  await tester.tap(target);
  await tester.pump(const Duration(seconds: 1));
}

void main() {
  for (final type in InputType.values) {
    for (final level in RiskLevel.values) {
      testWidgets('${type.name} ${level.name} always offers a useful example', (
        tester,
      ) async {
        final json = readJsonFixture('url_analysis_passive_development.json');
        json['input_type'] = type.name;
        (json['risk'] as Map)['level'] = switch (level) {
          RiskLevel.lowRisk => 'low_risk',
          RiskLevel.caution => 'caution',
          RiskLevel.highRisk => 'high_risk',
        };
        await tester.pumpWidget(
          _app(
            _FixtureResultGateway(resultExperienceFixture()),
            detector: DetectorResultViewData.fromAnalysis(
              AnalysisResult.fromJson(json),
            ),
          ),
        );
        await tester.pumpAndSettle();
        await _open(tester, 'compare');
        expect(find.byKey(const Key('safer-example-message')), findsOneWidget);
        if (level == RiskLevel.lowRisk) {
          expect(find.text('Another Example'), findsOneWidget);
          expect(find.text('What to notice'), findsOneWidget);
          expect(find.text('Safer Example'), findsNothing);
        }
        if (type == InputType.url || type == InputType.qr) {
          expect(find.text('https://example.com/help'), findsOneWidget);
        } else if (level == RiskLevel.lowRisk) {
          expect(
            find.textContaining('The meeting starts at 3'),
            findsOneWidget,
          );
        }
        expect(tester.takeException(), isNull);
      });
    }
  }

  testWidgets('example stays available when composition is unavailable', (
    tester,
  ) async {
    await tester.pumpWidget(
      _app(
        _FailingResultGateway(),
        detector: _insufficientScreenshotDetector(),
      ),
    );
    await tester.pumpAndSettle();
    await _open(tester, 'compare');
    expect(find.text('Another Example'), findsOneWidget);
    expect(find.byKey(const Key('safer-example-message')), findsOneWidget);
  });
  testWidgets('detector layer stays visible while Investigator is loading', (
    tester,
  ) async {
    final gateway = _LoadingResultGateway();
    await tester.pumpWidget(_app(gateway));
    await tester.pump();

    await _open(tester, 'ask');

    expect(
      find.byKey(const Key('result-investigator-loading')),
      findsOneWidget,
    );
    expect(find.byKey(const Key('result-risk')), findsOneWidget);
    expect(find.byKey(const Key('result-confidence')), findsOneWidget);
    expect(find.byKey(const Key('result-primary-reason')), findsOneWidget);
    expect(find.byKey(const Key('result-immediate-action')), findsOneWidget);
    expect(find.byKey(const Key('result-model-disclosure')), findsNothing);
    expect(find.byKey(const Key('result-visible-uncertainty')), findsNothing);
  });

  testWidgets('composition failure never hides immutable detector result', (
    tester,
  ) async {
    await tester.pumpWidget(_app(_FailingResultGateway()));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('result-investigator-error')), findsOneWidget);
    expect(find.byKey(const Key('retry-result-investigator')), findsOneWidget);
    expect(find.byKey(const Key('result-risk')), findsOneWidget);
    expect(find.byKey(const Key('result-immediate-action')), findsOneWidget);
    await _open(tester, 'quiz');
    expect(find.byKey(const Key('result-knowledge-check')), findsOneWidget);
    expect(find.byKey(const Key('result-today-you-learned')), findsOneWidget);
  });

  testWidgets(
    'insufficient evidence omits question controls and explains the boundary',
    (tester) async {
      await tester.pumpWidget(
        _app(
          _FailingResultGateway(),
          detector: _insufficientScreenshotDetector(),
          investigatorV2Enabled: true,
        ),
      );
      await tester.pumpAndSettle();

      expect(
        find.byKey(const Key('investigator-insufficient-evidence')),
        findsOneWidget,
      );
      expect(
        find.textContaining('does not mean the item is safe'),
        findsOneWidget,
      );
      expect(find.text('• Upload a clearer image.'), findsOneWidget);
      expect(
        find.byKey(const Key('investigator-v2-custom-question')),
        findsNothing,
      );
      expect(find.text('Guided questions'), findsNothing);
      expect(find.text('Simple'), findsNothing);
      expect(find.byKey(const Key('result-risk')), findsOneWidget);
      expect(find.byKey(const Key('result-immediate-action')), findsOneWidget);
      expect(find.byKey(const Key('retry-result-investigator')), findsNothing);
    },
  );

  testWidgets('shared result order prioritizes the first useful answer', (
    tester,
  ) async {
    final result = resultExperienceFixture();
    const input = 'https://paypal-login.example.com/verify';
    await tester.pumpWidget(
      _app(_FixtureResultGateway(result), originalText: input),
    );
    await tester.pumpAndSettle();
    expect(
      tester
          .widget<Text>(find.byKey(const Key('result-original-input-value')))
          .data,
      input,
    );
    final takeaway = tester.widget<Container>(
      find.byKey(const Key('result-today-you-learned')),
    );
    expect(
      (takeaway.decoration as BoxDecoration).color,
      const Color(0xffffd56a),
    );
    final heading = tester.widget<Text>(find.text('Today You Learned'));
    expect(heading.style!.fontSize, 23);
    expect(heading.style!.color, const Color(0xff101625));

    final orderedKeys = <Key>[
      const Key('result-risk'),
      const Key('result-confidence'),
      const Key('result-primary-reason'),
      const Key('result-immediate-action'),
      const Key('result-clue-scene'),
      const Key('result-explore-ask'),
      const Key('result-today-you-learned'),
      const Key('result-evidence-details'),
      const Key('result-unavailable-checks'),
      const Key('result-technical-details'),
    ];
    final positions = orderedKeys
        .map((key) => tester.getTopLeft(find.byKey(key)).dy)
        .toList(growable: false);

    for (var index = 1; index < positions.length; index++) {
      if (orderedKeys[index] == const Key('result-confidence')) {
        expect(positions[index], positions[index - 1]);
      } else {
        expect(positions[index], greaterThan(positions[index - 1]));
      }
    }
    expect(find.byKey(const Key('result-strategy')), findsNothing);
    expect(find.byKey(const Key('result-investigator')), findsNothing);
    expect(find.byKey(const Key('safer-example')), findsNothing);
  });

  testWidgets('interactive Investigator stays below detector priorities', (
    tester,
  ) async {
    final result = resultExperienceFixture();
    await tester.pumpWidget(
      _app(_FixtureResultGateway(result), investigatorV2Enabled: true),
    );
    await tester.pumpAndSettle();

    await _open(tester, 'ask');
    await tester.pumpAndSettle();
    final panel = tester.getTopLeft(
      find.byKey(const Key('investigator-v2-panel')),
    );
    expect(
      tester.getTopLeft(find.byKey(const Key('result-risk'))).dy,
      lessThan(panel.dy),
    );
    expect(
      tester.getTopLeft(find.byKey(const Key('result-primary-reason'))).dy,
      lessThan(panel.dy),
    );
    expect(
      tester.getTopLeft(find.byKey(const Key('result-immediate-action'))).dy,
      lessThan(panel.dy),
    );
    expect(find.byKey(const Key('result-investigator')), findsNothing);
    expect(
      find.byKey(const Key('investigator-v2-current-answer')),
      findsOneWidget,
    );
  });

  testWidgets('exploring another section does not reload the Investigator', (
    tester,
  ) async {
    final education = _FixtureEducationGateway();
    await tester.pumpWidget(
      _app(
        _FixtureResultGateway(resultExperienceFixture()),
        investigatorV2Enabled: true,
        educationGateway: education,
      ),
    );
    await tester.pumpAndSettle();
    expect(education.sessionCalls, 0);
    await _open(tester, 'ask');
    await tester.pumpAndSettle();
    expect(education.sessionCalls, 1);
    await _open(tester, 'quiz');
    expect(find.byKey(const Key('investigator-v2-panel')), findsNothing);
    await _open(tester, 'ask');
    expect(education.sessionCalls, 1);
    expect(
      find.byKey(const Key('investigator-v2-current-answer')),
      findsOneWidget,
    );
  });

  testWidgets('Attack Anatomy expands into a distinct grounded clue board', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(1200, 900));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    final semantics = tester.ensureSemantics();
    final result = _richExperience();
    await tester.pumpWidget(_app(_FixtureResultGateway(result)));
    await tester.pumpAndSettle();

    await _open(tester, 'story');
    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('attack-anatomy')), findsOneWidget);
    expect(
      find.bySemanticsLabel(
        'Attack Anatomy, expanded. See how the request could influence a choice. Hide Attack Anatomy.',
      ),
      findsOneWidget,
    );
    expect(
      find.text('See how the request could influence a choice.'),
      findsOneWidget,
    );
    expect(find.text('Hide Attack Anatomy'), findsOneWidget);
    expect(find.byKey(const Key('anatomy_pressure')), findsNothing);

    await tester.ensureVisible(find.text('Read all parts'));
    await tester.tap(find.text('Read all parts'));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('anatomy_pressure')), findsOneWidget);
    expect(find.byKey(const Key('anatomy_requested_action')), findsOneWidget);
    expect(find.byKey(const Key('anatomy_likely_goal')), findsOneWidget);
    expect(find.byKey(const Key('anatomy_potential_outcome')), findsOneWidget);
    expect(find.byKey(const Key('anatomy_defense')), findsNothing);
    expect(find.text('How the pieces could fit'), findsOneWidget);
    expect(find.text('What rushes the decision'), findsOneWidget);
    expect(find.text('How resistance may be lowered'), findsOneWidget);
    expect(find.text('What the attacker may want'), findsOneWidget);
    expect(find.text('What success could enable'), findsOneWidget);
    expect(find.text('1. Pressure'), findsOneWidget);
    expect(find.byKey(const Key('anatomy-play')), findsOneWidget);
    expect(find.text('Inference'), findsNWidgets(3));
    expect(
      find.bySemanticsLabel(
        'Possible Goal. What the attacker may want. Inference. '
        'An attacker may hope to build a more useful identity profile.',
      ),
      findsOneWidget,
    );
    expect(find.byKey(const Key('attack-anatomy-limitation')), findsOneWidget);
    expect(
      tester.getTopLeft(find.byKey(const Key('attack-anatomy-limitation'))).dy,
      greaterThan(
        tester
            .getTopLeft(find.byKey(const Key('anatomy_potential_outcome')))
            .dy,
      ),
    );
    expect(find.byKey(const Key('result-strategy')), findsNothing);
    expect(find.text('Pattern to Notice'), findsNothing);
    semantics.dispose();
  });

  testWidgets('URL Attack Anatomy uses link-specific conditional wording', (
    tester,
  ) async {
    final result = _richExperience(inputType: 'url');
    await tester.pumpWidget(_app(_FixtureResultGateway(result)));
    await tester.pumpAndSettle();

    await _open(tester, 'story');
    expect(
      find.text('See how a link could borrow your trust.'),
      findsOneWidget,
    );

    expect(
      find.textContaining('If this link were part of an attack'),
      findsOneWidget,
    );
    expect(
      find.textContaining('The destination was not opened'),
      findsOneWidget,
    );
    expect(find.textContaining('detected request'), findsNothing);
  });

  for (final band in ['high', 'caution']) {
    testWidgets('numeric URL $band result plays every grounded anatomy step', (
      tester,
    ) async {
      final result = ResultExperience.fromJson(
        readJsonFixture('result_experience_numeric_${band}_v2.json'),
      );
      await tester.pumpWidget(_app(_FixtureResultGateway(result)));
      await tester.pumpAndSettle();
      await _open(tester, 'story');
      expect(find.byKey(const Key('attack-anatomy')), findsOneWidget);
      expect(find.byKey(const Key('attack-anatomy-empty')), findsNothing);
      expect(find.text(result.attackAnatomy.items.first.summary), findsOneWidget);
      for (var index = 1; index < result.attackAnatomy.items.length; index++) {
        final chip = find.byKey(Key('anatomy-step-$index'));
        await tester.ensureVisible(chip);
        await tester.tap(chip);
        await tester.pumpAndSettle();
        expect(find.text(result.attackAnatomy.items[index].summary), findsOneWidget);
      }
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('Safer Example is synthetic and keeps its disclaimer visible', (
    tester,
  ) async {
    final result = resultExperienceFixture();
    await tester.pumpWidget(_app(_FixtureResultGateway(result)));
    await tester.pumpAndSettle();

    await _open(tester, 'compare');
    expect(find.byKey(const Key('safer-example')), findsOneWidget);
    expect(find.text('Synthetic'), findsOneWidget);
    expect(find.text('A clearer link example'), findsOneWidget);
    expect(find.text('https://example.com/help'), findsOneWidget);
    expect(find.text('Example link'), findsOneWidget);
    expect(find.text('What changed and why'), findsOneWidget);
    expect(find.byKey(const Key('safer-example-introduction')), findsNothing);
    expect(find.byKey(const Key('safer-example-message')), findsOneWidget);
    expect(find.byKey(const Key('safer-example-disclaimer')), findsOneWidget);
    expect(find.textContaining('does not prove'), findsOneWidget);
    expect(find.byType(SelectableText), findsNothing);
  });

  testWidgets(
    'expandable sections announce state and expose technical details',
    (tester) async {
      final semantics = tester.ensureSemantics();
      final result = resultExperienceFixture();
      await tester.pumpWidget(_app(_FixtureResultGateway(result)));
      await tester.pumpAndSettle();

      expect(
        find.bySemanticsLabel('Technical Details, collapsed'),
        findsOneWidget,
      );
      await tester.ensureVisible(
        find.byKey(const Key('result-technical-details')),
      );
      await tester.tap(find.text('Technical Details'));
      await tester.pumpAndSettle();

      expect(
        find.bySemanticsLabel('Technical Details, expanded'),
        findsOneWidget,
      );
      expect(find.textContaining('Experience schema:'), findsOneWidget);
      semantics.dispose();
    },
  );

  testWidgets('Knowledge Check remains operable in the shared flow', (
    tester,
  ) async {
    final result = resultExperienceFixture();
    await tester.pumpWidget(_app(_FixtureResultGateway(result)));
    await tester.pumpAndSettle();

    await _open(tester, 'quiz');
    final answer = find.byKey(const Key('result-answer-choice_2'));
    await tester.ensureVisible(answer);
    await tester.tap(answer);
    await tester.pump();
    final submit = find.byKey(const Key('submit-result-knowledge'));
    await tester.ensureVisible(submit);
    await tester.tap(submit);
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('result-answer-feedback')), findsOneWidget);
    expect(find.text('Correct'), findsOneWidget);
  });

  testWidgets('QR changes appear only when a website preview is available', (
    tester,
  ) async {
    final detector = DetectorResultViewData.fromQr(qrUrlResponseFixture());
    final result = _FixtureResultGateway(resultExperienceFixture());
    await tester.pumpWidget(_app(result, detector: detector));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('result-explore-change')), findsNothing);
    await tester.pumpWidget(
      _app(
        result,
        detector: detector,
        qrWebsiteAddress: 'https://example.com/',
      ),
    );
    await tester.pumpAndSettle();
    await _open(tester, 'change');
    expect(find.text('Website address from your QR'), findsOneWidget);
    expect(find.text('https://example.com/'), findsOneWidget);
    expect(find.textContaining('Please open the link'), findsNothing);
  });

  testWidgets(
    'wrong answer can be cleared and corrected without another saved attempt',
    (tester) async {
      final education = _FixtureEducationGateway();
      final result = _FixtureResultGateway(resultExperienceFixture());
      await tester.pumpWidget(_app(result, educationGateway: education));
      await tester.pumpAndSettle();
      await _open(tester, 'quiz');
      final submit = find.byKey(const Key('submit-result-knowledge'));
      expect(tester.widget<FilledButton>(submit).onPressed, isNull);
      final wrong = find.byKey(const Key('result-answer-choice_1'));
      await tester.ensureVisible(wrong);
      await tester.tap(wrong);
      await tester.pump();
      await tester.ensureVisible(submit);
      await tester.tap(submit);
      await tester.pumpAndSettle();
      expect(find.text('Not quite'), findsOneWidget);
      final retry = find.byKey(const Key('retry-result-knowledge'));
      await tester.ensureVisible(retry);
      await tester.tap(retry);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('result-answer-feedback')), findsNothing);
      expect(tester.widget<FilledButton>(submit).onPressed, isNull);
      final correct = find.byKey(const Key('result-answer-choice_2'));
      await tester.ensureVisible(correct);
      await tester.tap(correct);
      await tester.pump();
      await tester.ensureVisible(submit);
      await tester.tap(submit);
      await tester.pumpAndSettle();
      expect(find.text('Correct'), findsOneWidget);
      expect(education.answerCalls, 1);

      final next = readJsonFixture('url_analysis_passive_development.json');
      next['analysis_id'] = '00000000-0000-4000-8000-000000000099';
      await tester.pumpWidget(
        _app(
          result,
          educationGateway: education,
          detector: DetectorResultViewData.fromAnalysis(
            AnalysisResult.fromJson(next),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await _open(tester, 'quiz');
      expect(find.byKey(const Key('result-answer-feedback')), findsNothing);
      expect(find.byKey(const Key('retry-result-knowledge')), findsNothing);
      expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    },
  );

  testWidgets(
    'general Knowledge Check teaches the habit before asking without invented evidence',
    (tester) async {
      await tester.pumpWidget(
        _app(
          _FixtureResultGateway(resultExperienceFixture()),
          educationGateway: _GeneralEducationGateway(),
        ),
      );
      await tester.pumpAndSettle();
      await _open(tester, 'quiz');
      expect(find.byKey(const Key('quiz-general-teaching')), findsOneWidget);
      expect(
        find.textContaining('phone number you already know'),
        findsOneWidget,
      );
      expect(
        find.text('Which way gives you a separate check?'),
        findsOneWidget,
      );
      expect(find.text('From your result'), findsNothing);
      expect(find.byKey(const Key('result-knowledge-empty')), findsNothing);
      expect(
        tester.getTopLeft(find.byKey(const Key('quiz-general-teaching'))).dy,
        lessThan(
          tester
              .getTopLeft(find.text('Which way gives you a separate check?'))
              .dy,
        ),
      );
    },
  );

  testWidgets('320 pixel layout and 200 percent text avoid overflow', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final result = _richExperience();

    await tester.pumpWidget(
      _app(
        _FixtureResultGateway(result),
        size: const Size(320, 900),
        textScaler: const TextScaler.linear(2),
      ),
    );
    await tester.pumpAndSettle();

    await _open(tester, 'story');
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('result-experience')), findsOneWidget);
  });

  testWidgets('reduced motion uses a static education loading indicator', (
    tester,
  ) async {
    await tester.pumpWidget(_app(_LoadingResultGateway(), reducedMotion: true));
    await tester.pump();

    await _open(tester, 'ask');
    expect(find.byType(CircularProgressIndicator), findsNothing);
    expect(find.byIcon(Icons.hourglass_top), findsOneWidget);
  });

  testWidgets('keyboard can expand a lower-priority section', (tester) async {
    final result = resultExperienceFixture();
    await tester.pumpWidget(_app(_FixtureResultGateway(result)));
    await tester.pumpAndSettle();
    await tester.ensureVisible(
      find.byKey(const Key('result-evidence-details')),
    );

    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
  });
}
