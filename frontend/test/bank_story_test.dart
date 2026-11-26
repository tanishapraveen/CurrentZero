import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/bank_story_preview.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/bank_story_scene.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/detailed_decision_story.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/motion_study/walk_phone_motion.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/motion_study/walk_phone_painter.dart';

void main() {
  final snapshot = LearningGameCatalogSnapshot.fromJson(
    jsonDecode(
          File('assets/learning/v2/games.v1.snapshot.json').readAsStringSync(),
        )
        as Map<String, dynamic>,
  );
  final story = snapshot.catalog
      .game('what_would_you_do')!
      .challenges
      .singleWhere((c) => c.id == 'wwyd_bank');

  test('all governed branches and endings have complete phone beats', () {
    for (final branch in story.decisionBranches) {
      for (final p in [0.0, .2, .4, .6, .8, 1.0]) {
        expect(BankPhoneBeat.at(branch.choiceId, null, p).body, isNotEmpty);
        for (final outcome in branch.outcomes) {
          final beat = BankPhoneBeat.at(branch.choiceId, outcome.id, p);
          expect(beat.body, isNotEmpty);
          expect(beat.sceneLabel, isNotEmpty);
        }
      }
    }
    expect(() => BankPhoneBeat.at('unrecognized', null, 1), throwsStateError);
    expect(
      () => BankPhoneBeat.at('wwyd_bank_call', 'unrecognized', 1),
      throwsStateError,
    );
    expect(
      BankPhoneBeat.at('wwyd_bank_code', 'wwyd_bank_code_lock', 1).noticeBody,
      contains('does not undo'),
    );
  });

  for (final branch in story.decisionBranches) {
    for (final ending in branch.outcomes) {
      testWidgets(
        '${ending.id}: complete path, fixed actor, one governed result',
        (tester) async {
          final results = <String>[];
          await _mount(tester, story, results, reduced: true);
          expect(
            find.textContaining('Use this code to sign in'),
            findsOneWidget,
          );
          expect(find.byKey(const Key('bank-phone-close-up')), findsOneWidget);
          expect(find.text('SUCCESS'), findsNothing);
          expect(find.text('FAIL'), findsNothing);
          final original = _actor(tester).frame;
          await _tap(tester, 'decision-opening-${branch.choiceId}');
          expect(find.text(branch.consequence), findsOneWidget);
          expect(results, isEmpty);
          expect(find.text('SUCCESS'), findsNothing);
          expect(find.text('FAIL'), findsNothing);
          expect(_actor(tester).frame.phoneGrip, original.phoneGrip);
          expect(_actor(tester).frame.nearLeg.tip, original.nearLeg.tip);
          await _tap(tester, 'decision-outcome-${ending.id}');
          expect(results, [ending.id]);
          expect(
            find.text(ending.success ? 'SUCCESS' : 'FAIL'),
            findsOneWidget,
          );
          expect(find.text(ending.explanation), findsOneWidget);
          expect(story.evaluate(results).correct, ending.success);
          expect(_actor(tester).frame.phoneGrip, original.phoneGrip);
          expect(
            _actor(tester).reaction,
            ending.success
                ? WalkPhoneReaction.relieved
                : WalkPhoneReaction.concerned,
          );
          expect(find.byKey(const Key('bank-success-confetti')), findsNothing);
          await tester.pump(const Duration(seconds: 20));
          expect(results, [ending.id]);
          expect(tester.takeException(), isNull);
        },
      );
    }
  }

  testWidgets(
    'opening uses approved movement; decisions wait; skip/replay do not resubmit',
    (tester) async {
      final results = <String>[];
      await _mount(tester, story, results);
      await tester.pump(const Duration(seconds: 2));
      final expected = WalkPhoneFrame.at(2);
      expect(
        (_actor(tester).frame.pelvis - expected.pelvis).distance,
        lessThan(.01),
      );
      expect(
        find.byKey(const Key('decision-opening-wwyd_bank_code')),
        findsNothing,
      );
      await _tap(tester, 'decision-motion-toggle', settle: false);
      final paused = _actor(tester).frame.seconds;
      await tester.pump(const Duration(seconds: 3));
      expect(_actor(tester).frame.seconds, paused);
      await _tap(tester, 'decision-skip-scene');
      await _tap(tester, 'decision-opening-wwyd_bank_call', settle: false);
      expect(find.text('Call ended'), findsOneWidget);
      await tester.pump(const Duration(seconds: 2));
      expect(find.byKey(const Key('bank-card-route')), findsOneWidget);
      await tester.pumpAndSettle();
      await _tap(
        tester,
        'decision-outcome-wwyd_bank_call_report',
        settle: false,
      );
      expect(find.text('SUCCESS'), findsNothing);
      expect(results, ['wwyd_bank_call_report']);
      await tester.pumpAndSettle();
      expect(find.text('SUCCESS'), findsOneWidget);
      await _tap(tester, 'decision-motion-toggle', settle: false);
      await tester.pump(const Duration(seconds: 2));
      expect(results, ['wwyd_bank_call_report']);
      await tester.pumpWidget(const SizedBox());
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    '360px large text, reduced motion, semantics and keyboard choices',
    (tester) async {
      tester.view.physicalSize = const Size(360, 780);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final semantics = tester.ensureSemantics();
      final results = <String>[];
      await _mount(tester, story, results, reduced: true, scale: 2);
      expect(find.bySemanticsLabel(RegExp(r'^Phone close-up')), findsOneWidget);
      expect(find.byKey(const Key('decision-motion-toggle')), findsNothing);
      final actorSize = tester.getSize(
        find.byKey(const Key('bank-approved-character')),
      );
      expect(actorSize.width / actorSize.height, closeTo(760 / 470, .001));
      final opening = find.byKey(const Key('decision-opening-wwyd_bank_wait'));
      await tester.ensureVisible(opening);
      Focus.of(
        tester.element(
          find.descendant(of: opening, matching: find.byType(Text)).first,
        ),
      ).requestFocus();
      await tester.pump();
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(find.text('Pending transfers: 0'), findsOneWidget);
      await _tap(tester, 'decision-outcome-wwyd_bank_wait_end');
      expect(results, ['wwyd_bank_wait_end']);
      expect(tester.takeException(), isNull);
      semantics.dispose();
    },
  );

  testWidgets(
    'review entrypoint replays this story only and discloses no saved progress',
    (tester) async {
      await tester.pumpWidget(BankStoryPreviewApp(challenge: story));
      await tester.pumpAndSettle();
      expect(
        find.text('Story review · progress is not saved here'),
        findsOneWidget,
      );
      await _tap(tester, 'decision-opening-wwyd_bank_code');
      await _tap(tester, 'decision-outcome-wwyd_bank_code_more');
      expect(find.text('FAIL'), findsOneWidget);
      await _tap(tester, 'decision-review-path');
      await _tap(tester, 'bank-try-another-path');
      expect(find.text('FAIL'), findsNothing);
      expect(find.text('Bank transfer alert'), findsOneWidget);
      expect(
        find.byKey(const Key('decision-opening-wwyd_bank_code')),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
    },
  );
}

WalkPhonePainter _actor(WidgetTester tester) =>
    tester
            .widget<CustomPaint>(
              find.byKey(const Key('bank-approved-character')),
            )
            .painter!
        as WalkPhonePainter;

Future<void> _mount(
  WidgetTester tester,
  LearningGameChallenge story,
  List<String> results, {
  bool reduced = false,
  double scale = 1,
}) async {
  var evaluated = false;
  await tester.pumpWidget(
    MaterialApp(
      home: MediaQuery(
        data: MediaQueryData(
          disableAnimations: reduced,
          textScaler: TextScaler.linear(scale),
        ),
        child: Scaffold(
          body: SingleChildScrollView(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: StatefulBuilder(
                builder: (context, setState) => DetailedDecisionStory(
                  challenge: story,
                  useApprovedBankScene: true,
                  evaluated: evaluated,
                  onOutcome: (id) {
                    results.add(id);
                    setState(() => evaluated = true);
                  },
                  onContinue: () {},
                ),
              ),
            ),
          ),
        ),
      ),
    ),
  );
  await tester.pump();
}

Future<void> _tap(WidgetTester tester, String key, {bool settle = true}) async {
  final finder = find.byKey(Key(key));
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  if (settle) {
    await tester.pumpAndSettle();
  } else {
    await tester.pump();
  }
}
