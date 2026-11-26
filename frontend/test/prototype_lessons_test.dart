import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/prototype_lesson_player.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('the design proof is limited to five named lessons', () {
    expect(prototypeLessonIds, {
      'social_engineering_basics',
      'url_encoding',
      'mfa_basics',
      'qr_phishing',
      'malware_vs_phishing',
    });
    expect(PrototypeLessonPlayer.supports('delivery_scams'), isFalse);
    expect(PrototypeLessonPlayer.supports('incident_response_basics'), isFalse);
  });

  test('prototype mechanics, questions, and final answer sets are distinct', () {
    expect(prototypeExperienceProfiles, hasLength(5));
    expect(
      prototypeExperienceProfiles.map((item) => item.primaryMechanic).toSet(),
      hasLength(5),
    );
    expect(
      prototypeExperienceProfiles
          .expand((item) => item.questionTypes)
          .map((item) => item.toLowerCase())
          .toSet(),
      hasLength(
        prototypeExperienceProfiles.fold<int>(
          0,
          (total, item) => total + item.questionTypes.length,
        ),
      ),
    );
    final normalizedAnswerSets = prototypeExperienceProfiles
        .map((item) => ([...item.finalAnswerSet]..sort()).join('|'))
        .toSet();
    expect(normalizedAnswerSets, hasLength(5));

    final source = File(
      'lib/features/learning_studio/presentation/prototype_lesson_player.dart',
    ).readAsStringSync().toLowerCase();
    for (final banned in [
      'authored safe reference',
      'semantic region',
      'evidence capacity',
      'controlled example',
    ]) {
      expect(source, isNot(contains(banned)));
    }
  });

  test('prototype lessons define an idea before asking for practice', () {
    expect(
      prototypeEstimatedMinutes.values.every((minutes) => minutes >= 6),
      isTrue,
    );
    expect(stableLearnerCharacterVariant, 1);
  });

  for (final actionFirst in [true, false]) {
    testWidgets(
      'social clues work in either order: action first $actionFirst',
      (tester) async {
        await _pump(
          tester,
          const SocialEngineeringPrototype(onFinished: null, completed: false),
        );
        await _tapVisible(tester, const Key('primer-start-social'));
        await tester.pumpAndSettle();
        await _tapVisible(
          tester,
          Key(actionFirst ? 'social-action-clue' : 'social-pressure-clue'),
        );
        await tester.pumpAndSettle();
        expect(
          find.text(
            actionFirst
                ? 'The sender wants you to verify through the message.'
                : 'That deadline is creating pressure.',
          ),
          findsOneWidget,
        );
        expect(find.text('HOOK'), findsNothing);
        await _tapVisible(
          tester,
          Key(actionFirst ? 'social-pressure-clue' : 'social-action-clue'),
        );
        await tester.pumpAndSettle();
        expect(find.text('HOOK'), findsOneWidget);
        expect(
          find.text('Separate the pattern from a normal reminder'),
          findsOneWidget,
        );
        expect(tester.takeException(), isNull);
      },
    );
  }

  testWidgets('social engineering uses clues inside the message', (
    tester,
  ) async {
    await _pump(
      tester,
      const SocialEngineeringPrototype(onFinished: null, completed: false),
    );

    expect(find.text('THE IDEA'), findsOneWidget);
    expect(find.textContaining('Social engineering is when'), findsOneWidget);
    expect(find.byKey(const Key('social-pressure-clue')), findsNothing);
    await _tapVisible(tester, const Key('primer-start-social'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('social-pressure-clue'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('social-action-clue'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('choice-independent'));
    await tester.pumpAndSettle();

    expect(find.text('HOOK'), findsOneWidget);
    expect(find.text('Use the idea on a new message'), findsOneWidget);
    await _tapVisible(tester, const Key('choice-message'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('lesson-follow-up-open'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('lesson-follow-up-choice-0')), findsOneWidget);
    expect(find.byKey(const Key('lesson-follow-up-feedback')), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('URL safety teaches website ownership before URL encoding', (
    tester,
  ) async {
    await _pump(
      tester,
      const UrlSafetyPrototype(onFinished: null, completed: false),
    );

    expect(find.textContaining('tells a browser where to go'), findsOneWidget);
    expect(find.byKey(const Key('url-encoded-section')), findsNothing);
    await _tapVisible(tester, const Key('primer-start-url'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('url-website-name'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('url-encoded-section'));
    await tester.pumpAndSettle();
    expect(find.textContaining('reads %20 as a space'), findsOneWidget);
    await _tapVisible(tester, const Key('url-candidate-lookalike'));
    await tester.pumpAndSettle();

    expect(find.textContaining('example-parking.invalid'), findsWidgets);
    expect(find.byKey(const Key('prototype-complete')), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('MFA visibly adds a separate login barrier', (tester) async {
    await _pump(tester, const MfaPrototype(onFinished: null, completed: false));

    expect(
      find.textContaining('asks for two different kinds of proof'),
      findsOneWidget,
    );
    await _tapVisible(tester, const Key('primer-start-mfa'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('mfa-reveal-password'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('choice-approval'));
    await tester.pumpAndSettle();

    expect(find.text('Second check'), findsOneWidget);
    expect(find.text('Blocked'), findsOneWidget);
    await _tapVisible(tester, const Key('choice-deny'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('prototype-complete')), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'QR safety inspects scene context before revealing a destination',
    (tester) async {
      await _pump(
        tester,
        const QrPhishingPrototype(onFinished: null, completed: false),
      );

      expect(
        find.textContaining('picture that can open an address'),
        findsOneWidget,
      );
      await _tapVisible(tester, const Key('primer-start-qr'));
      await tester.pumpAndSettle();
      await _tapVisible(tester, const Key('qr-context-sticker'));
      await tester.pump();
      await _tapVisible(tester, const Key('qr-context-alternative'));
      await tester.pumpAndSettle();

      expect(find.text('DESTINATION REVEALED'), findsOneWidget);
      await _tapVisible(tester, const Key('choice-independent'));
      await tester.pumpAndSettle();
      await _tapVisible(tester, const Key('choice-official'));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('prototype-complete')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('malware and phishing uses visual comparison then transfer', (
    tester,
  ) async {
    await _pump(
      tester,
      const MalwarePhishingPrototype(onFinished: null, completed: false),
    );

    expect(
      find.textContaining('Phishing tries to trick a person'),
      findsOneWidget,
    );
    await _tapVisible(tester, const Key('primer-start-malware'));
    await tester.pumpAndSettle();
    final phishing = find.descendant(
      of: find.byKey(const Key('malware-compare-phishing')),
      matching: find.text('Phishing'),
    );
    final malware = find.descendant(
      of: find.byKey(const Key('malware-compare-malware')),
      matching: find.text('Malware'),
    );
    await tester.scrollUntilVisible(
      phishing,
      280,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.tap(phishing);
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(
      malware,
      280,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.tap(malware);
    await tester.pumpAndSettle();

    expect(find.text('POSSIBLE\nMALWARE EXPOSURE'), findsOneWidget);
    await _tapVisible(tester, const Key('choice-risk_not_proof'));
    await tester.pumpAndSettle();
    await _tapVisible(tester, const Key('choice-not_proven'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('prototype-complete')), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('all five prototypes fit 320 CSS pixels at 200 percent text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(640, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    final prototypes = <Widget>[
      const SocialEngineeringPrototype(onFinished: null, completed: false),
      const UrlSafetyPrototype(onFinished: null, completed: false),
      const MfaPrototype(onFinished: null, completed: false),
      const QrPhishingPrototype(onFinished: null, completed: false),
      const MalwarePhishingPrototype(onFinished: null, completed: false),
    ];

    for (final prototype in prototypes) {
      await _pump(tester, prototype, textScale: 2);
      expect(
        tester.takeException(),
        isNull,
        reason: 'overflow in ${prototype.runtimeType}',
      );
    }
  });

  testWidgets('all five prototypes provide reduced-motion equivalents', (
    tester,
  ) async {
    final prototypes = <Widget>[
      const SocialEngineeringPrototype(onFinished: null, completed: false),
      const UrlSafetyPrototype(onFinished: null, completed: false),
      const MfaPrototype(onFinished: null, completed: false),
      const QrPhishingPrototype(onFinished: null, completed: false),
      const MalwarePhishingPrototype(onFinished: null, completed: false),
    ];

    for (final prototype in prototypes) {
      await _pump(tester, prototype, disableAnimations: true);
      expect(
        tester.takeException(),
        isNull,
        reason: 'reduced-motion failure in ${prototype.runtimeType}',
      );
    }
  });
}

Future<void> _tapVisible(WidgetTester tester, Key key) async {
  final finder = find.byKey(key);
  await tester.scrollUntilVisible(
    finder,
    280,
    scrollable: find.byType(Scrollable).first,
  );
  await tester.ensureVisible(finder);
  await tester.pumpAndSettle();
  await tester.tap(finder);
}

Future<void> _pump(
  WidgetTester tester,
  Widget child, {
  double textScale = 1,
  bool disableAnimations = false,
}) async {
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(useMaterial3: true),
      builder: (context, widget) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          textScaler: TextScaler.linear(textScale),
          disableAnimations: disableAnimations,
        ),
        child: widget!,
      ),
      home: Scaffold(body: SingleChildScrollView(child: child)),
    ),
  );
  await tester.pump(const Duration(milliseconds: 900));
}
