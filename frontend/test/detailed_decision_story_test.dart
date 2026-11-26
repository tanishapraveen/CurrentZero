import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/detailed_decision_story.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/story_actor.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/story_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/story_scene.dart';

void main() {
  final snapshot = LearningGameCatalogSnapshot.fromJson(
    jsonDecode(
          File('assets/learning/v2/games.v1.snapshot.json').readAsStringSync(),
        )
        as Map<String, dynamic>,
  );
  final game = snapshot.catalog.game('what_would_you_do')!;
  final stories = game.challenges.where(
    (c) => decisionStoryPlans.containsKey(c.id),
  );

  test(
    'six stories map every governed branch and ending; pilots untouched',
    () {
      expect(stories, hasLength(6));
      expect(decisionStoryPlans.keys, isNot(contains('wwyd_package')));
      expect(decisionStoryPlans.keys, isNot(contains('wwyd_school')));
      for (final story in stories) {
        final plan = decisionStoryPlans[story.id]!;
        expect(
          plan.branches.keys.toSet(),
          story.options.map((o) => o.id).toSet(),
        );
        expect(
          plan.endings.keys.toSet(),
          story.decisionBranches
              .expand((b) => b.outcomes)
              .map((o) => o.id)
              .toSet(),
        );
        expect(plan.message.length, greaterThan(90));
        expect(plan.character, inInclusiveRange(0, storyPalettes.length - 1));
        expect(
          plan.endings.values.every((s) => s.screenLines.isNotEmpty),
          isTrue,
        );
      }
      expect(
        decisionStoryPlans.values.map((p) => p.setting).toSet(),
        hasLength(6),
      );
    },
  );

  for (final story in stories) {
    final plan = decisionStoryPlans[story.id]!;
    for (final branch in story.decisionBranches) {
      for (final outcome in branch.outcomes) {
        testWidgets(
          '${outcome.id}: visible consequence, ending-only verdict, one record',
          (tester) async {
            final recorded = <String>[];
            await _mount(tester, story, recorded, reduced: true);
            expect(find.text('SUCCESS'), findsNothing);
            expect(find.text('FAIL'), findsNothing);
            await _tap(tester, 'decision-opening-${branch.choiceId}');
            expect(find.text(branch.consequence), findsOneWidget);
            expect(find.text('SUCCESS'), findsNothing);
            expect(find.text('FAIL'), findsNothing);
            expect(recorded, isEmpty);
            expect(_painter(tester).shot, same(plan.branches[branch.choiceId]));
            expect(_painter(tester).plan.character, plan.character);
            await _tap(tester, 'decision-outcome-${outcome.id}');
            expect(recorded, [outcome.id]);
            expect(
              find.text(outcome.success ? 'SUCCESS' : 'FAIL'),
              findsOneWidget,
            );
            expect(find.text(outcome.explanation), findsOneWidget);
            expect(_painter(tester).shot, same(plan.endings[outcome.id]));
            expect(_painter(tester).plan.character, plan.character);
            expect(story.evaluate([outcome.id]).correct, outcome.success);
            expect(
              find.byKey(const Key('decision-motion-toggle')),
              findsNothing,
            );
            await tester.pump(const Duration(seconds: 20));
            expect(recorded, [outcome.id]);
            expect(tester.takeException(), isNull);
          },
        );
      }
    }

    testWidgets(
      '${story.id}: narrow 200-percent layout and semantic narrative',
      (tester) async {
        tester.view.physicalSize = const Size(360, 780);
        tester.view.devicePixelRatio = 1;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);
        final semantics = tester.ensureSemantics();
        await _mount(tester, story, [], reduced: true, textScale: 2);
        final sceneSize = tester.getSize(
          find.byKey(Key('detailed-scene-${story.id}')),
        );
        expect(sceneSize.width / sceneSize.height, closeTo(610 / 470, .0001));
        expect(find.text(plan.message), findsOneWidget);
        expect(
          find.bySemanticsLabel('${plan.opening.screenTitle}. ${plan.message}'),
          findsOneWidget,
        );
        final branch = story.decisionBranches.last;
        await _tap(tester, 'decision-opening-${branch.choiceId}');
        await _tap(tester, 'decision-outcome-${branch.outcomes.last.id}');
        expect(find.text(branch.outcomes.last.explanation), findsOneWidget);
        expect(tester.takeException(), isNull);
        semantics.dispose();
      },
    );
  }

  testWidgets(
    'pause, skip, replay, keyboard choice and disposal do not resubmit',
    (tester) async {
      final story = stories.first;
      final recorded = <String>[];
      await _mount(tester, story, recorded);
      await tester.pump(const Duration(seconds: 1));
      expect(
        find.byKey(Key('decision-opening-${story.options.first.id}')),
        findsNothing,
      );
      await _tap(tester, 'decision-motion-toggle', settle: false);
      final progress = _painter(tester).progress;
      await tester.pump(const Duration(seconds: 8));
      expect(_painter(tester).progress, progress);
      expect(find.text('Play'), findsOneWidget);
      await _tap(tester, 'decision-skip-scene');
      final opening = find.byKey(
        Key('decision-opening-${story.options.first.id}'),
      );
      await tester.ensureVisible(opening);
      final button = tester.widget<OutlinedButton>(opening);
      // Focus the native control, then activate by keyboard, not its callback.
      Focus.of(
        tester.element(
          find.descendant(of: opening, matching: find.byType(Text)).first,
        ),
      ).requestFocus();
      await tester.pump();
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      // Native button remains a genuine enabled keyboard action.
      expect(button.onPressed, isNotNull);
      expect(
        find.byKey(const Key('decision-follow-up-prompt')),
        findsOneWidget,
      );
      final outcome = story.decisionBranches.first.outcomes.first;
      await _tap(tester, 'decision-outcome-${outcome.id}', settle: false);
      expect(recorded, [outcome.id]);
      expect(find.text('SUCCESS'), findsNothing);
      expect(find.text('FAIL'), findsNothing);
      await _tap(tester, 'decision-skip-scene');
      await _tap(tester, 'decision-motion-toggle', settle: false);
      await tester.pump(const Duration(seconds: 2));
      expect(recorded, [outcome.id]);
      await tester.pumpWidget(const MaterialApp(home: SizedBox()));
      await tester.pump(const Duration(seconds: 10));
      expect(tester.takeException(), isNull);
    },
  );

  test('recovery shots do not pretend to undo a payment or ID exposure', () {
    expect(
      decisionStoryPlans['wwyd_social']!
          .endings['wwyd_social_send_stop']!
          .screenLines
          .join(),
      contains('not refunded'),
    );
    expect(
      decisionStoryPlans['wwyd_verify']!
          .endings['wwyd_verify_upload_stop']!
          .screenLines
          .join(),
      contains('copy may remain'),
    );
  });
}

Future<void> _mount(
  WidgetTester tester,
  LearningGameChallenge story,
  List<String> recorded, {
  bool reduced = false,
  double textScale = 1,
}) async {
  var evaluated = false;
  await tester.pumpWidget(
    MaterialApp(
      home: MediaQuery(
        data: MediaQueryData(
          disableAnimations: reduced,
          textScaler: TextScaler.linear(textScale),
        ),
        child: Scaffold(
          body: SingleChildScrollView(
            child: StatefulBuilder(
              builder: (context, setState) => DetailedDecisionStory(
                challenge: story,
                evaluated: evaluated,
                onOutcome: (id) {
                  recorded.add(id);
                  setState(() => evaluated = true);
                },
                onContinue: () {},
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
  await tester.pump();
  await tester.tap(finder);
  if (settle) {
    await tester.pumpAndSettle();
  } else {
    await tester.pump();
  }
}

DecisionScenePainter _painter(WidgetTester tester) => tester
    .widgetList<CustomPaint>(find.byType(CustomPaint))
    .map((w) => w.painter)
    .whereType<DecisionScenePainter>()
    .single;
