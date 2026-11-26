import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_game_scenes.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/spot_scenes/detailed_spot_scene.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/spot_scenes/inspectable_message.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/spot_scenes/spot_scene_plans.dart';

void main() {
  late LearningGameDefinition game;
  setUpAll(() {
    final json =
        jsonDecode(
              File(
                'assets/learning/v2/games.v1.snapshot.json',
              ).readAsStringSync(),
            )
            as Map<String, dynamic>;
    game = LearningGameCatalogSnapshot.fromJson(
      json.cast<String, Object?>(),
    ).catalog.game('spot_the_red_flags')!;
  });

  test('all twelve scenes use complete messages and distinct context', () {
    expect(detailedSpotPlans, hasLength(12));
    expect({
      ...detailedSpotPlans.keys,
      'rf_delivery',
      'rf_school',
    }, game.challenges.map((item) => item.id).toSet());
    expect(
      detailedSpotPlans.values.map((item) => item.setting).toSet(),
      SpotSetting.values.toSet(),
    );
    expect(
      detailedSpotPlans.values.map((item) => item.vocabulary).toSet(),
      hasLength(12),
    );
  });

  for (final id in detailedSpotPlans.keys) {
    testWidgets(
      '$id opens, selects actual content, and explains missed or found clues',
      (tester) async {
        final challenge = game.challenges.singleWhere((item) => item.id == id);
        await _pump(tester, challenge);
        expect(find.byType(DetailedSpotScene), findsOneWidget);
        expect(find.text(detailedSpotPlans[id]!.vocabulary), findsNothing);
        expect(find.byKey(const Key('spot-context')), findsNothing);
        expect(find.text('Inspect the scene'), findsNothing);
        expect(find.byKey(const Key('spot-instructions')), findsOneWidget);
        if (detailedSpotPlans[id]!.referenceLabel != null) {
          expect(find.byKey(Key('spot-reference-$id')), findsOneWidget);
        }
        expect(
          find.byKey(Key('scene-region-${challenge.options.first.id}')),
          findsNothing,
        );
        await _tap(tester, Key('spot-open-$id'));
        if (id == 'rf_benign_schedule') {
          await _tap(tester, const Key('spot-open-calendar'));
        }
        for (var index = 0; index < challenge.surfaceLines.length; index++) {
          if (id == 'rf_qr' && index == 0) continue;
          final paragraph = tester.widget<InspectableMessage>(
            find.byKey(Key('spot-message-$id-$index')),
          );
          expect(paragraph.text, challenge.surfaceLines[index]);
        }
        for (final option in challenge.options) {
          final key = Key('scene-region-${option.id}');
          expect(find.byKey(key), findsOneWidget);
          await _tap(tester, key);
          expect(
            tester
                .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
                .selected,
            contains(option.id),
          );
          await _tap(tester, key);
          expect(
            tester
                .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
                .selected,
            isNot(contains(option.id)),
          );
        }
        for (final correct in challenge.correctOptionIds) {
          await _tap(tester, Key('scene-region-$correct'));
        }
        await _tap(tester, const Key('test-evaluate'));
        expect(find.text('Correct scene answer'), findsOneWidget);
        for (final option in challenge.options) {
          if (option.id.endsWith('_none') &&
              !challenge.correctOptionIds.contains(option.id)) {
            continue;
          }
          expect(find.text(option.detail), findsOneWidget);
          final item = tester.widget(
            find.byKey(Key('scene-region-${option.id}')),
          );
          if (item is Focus) {
            expect(item.canRequestFocus, isFalse);
          } else {
            expect((item as InkWell).onTap, isNull);
          }
        }
        expect(find.byType(TextField), findsNothing);
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets('$id stays readable at 320px and 200 percent with no motion', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(640, 1440);
      tester.view.devicePixelRatio = 2;
      addTearDown(tester.view.reset);
      final challenge = game.challenges.singleWhere((item) => item.id == id);
      await _pump(tester, challenge, accessible: true);
      await _tap(tester, Key('spot-open-$id'));
      if (id == 'rf_benign_schedule') {
        await _tap(tester, const Key('spot-open-calendar'));
      }
      for (final option in challenge.options) {
        await _tap(tester, Key('scene-region-${option.id}'));
        expect(tester.takeException(), isNull);
      }
      await _tap(tester, const Key('test-evaluate'));
      expect(find.text('Still scene · reduced motion'), findsNothing);
      expect(tester.hasRunningAnimations, isFalse);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets(
    'missed warning and unneeded selection receive different feedback',
    (tester) async {
      final challenge = game.challenges.singleWhere(
        (item) => item.id == 'rf_payment',
      );
      await _pump(tester, challenge);
      await _tap(tester, const Key('spot-open-rf_payment'));
      await _tap(tester, const Key('scene-region-rf_payment_supplier'));
      await _tap(tester, const Key('test-evaluate'));
      expect(find.text('Not a warning clue on its own here'), findsOneWidget);
      expect(find.text('Warning clue missed'), findsNWidgets(3));
      expect(find.text('Try another look'), findsOneWidget);
    },
  );

  testWidgets(
    'calendar is reached separately and retains evidence on evaluation',
    (tester) async {
      final challenge = game.challenges.singleWhere(
        (item) => item.id == 'rf_benign_schedule',
      );
      await _pump(tester, challenge);
      await _tap(tester, const Key('spot-open-rf_benign_schedule'));
      expect(find.byKey(const Key('spot-independent-calendar')), findsNothing);
      await _tap(tester, const Key('spot-open-calendar'));
      expect(
        find.byKey(const Key('spot-message-rf_benign_schedule-2')),
        findsOneWidget,
      );
      await _tap(tester, const Key('spot-open-calendar'));
      await _tap(tester, const Key('scene-region-rf_schedule_none'));
      await _tap(tester, const Key('test-evaluate'));
      expect(
        find.byKey(const Key('spot-independent-calendar')),
        findsOneWidget,
      );
      expect(find.text('Correct: no warning signs shown'), findsOneWidget);
    },
  );

  testWidgets('keyboard selects content with meaningful semantic labels', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    final challenge = game.challenges.singleWhere(
      (item) => item.id == 'rf_password',
    );
    await _pump(tester, challenge);
    await _tap(tester, const Key('spot-open-rf_password'));
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(
      tester.widget<DetailedSpotScene>(find.byType(DetailedSpotScene)).selected,
      contains('rf_password_domain'),
    );
    expect(
      tester
          .getSemantics(find.byKey(const Key('spot-message-rf_password-0')))
          .toStringDeep(),
      contains('https://security-center.invalid/login'),
    );
    semantics.dispose();
  });

  testWidgets('motion pauses, resumes and finishes without hiding content', (
    tester,
  ) async {
    await _pump(
      tester,
      game.challenges.singleWhere((item) => item.id == 'rf_bank'),
      settle: false,
    );
    await tester.pump(const Duration(milliseconds: 200));
    await tester.ensureVisible(find.byKey(const Key('spot-motion-toggle')));
    await tester.tap(find.byKey(const Key('spot-motion-toggle')));
    await tester.pump();
    expect(find.text('Replay motion'), findsOneWidget);
    await tester.tap(find.byKey(const Key('spot-motion-toggle')));
    await tester.pump();
    expect(find.text('Pause motion'), findsOneWidget);
    await tester.pumpAndSettle();
    expect(tester.hasRunningAnimations, isFalse);
    expect(find.byKey(const Key('spot-open-rf_bank')), findsOneWidget);
  });

  testWidgets(
    'optional large controls share selection with the intact message',
    (tester) async {
      final semantics = tester.ensureSemantics();
      await _pump(
        tester,
        game.challenges.singleWhere((item) => item.id == 'rf_bank'),
      );
      await _tap(tester, const Key('spot-open-rf_bank'));
      expect(find.byKey(const Key('spot-choice-rf_bank_code')), findsNothing);
      await _tap(tester, const Key('spot-phrase-list'));
      await _tap(tester, const Key('spot-choice-rf_bank_code'));
      expect(
        tester
            .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
            .selected,
        {'rf_bank_code'},
      );
      expect(
        tester
            .widget<CheckboxListTile>(
              find.byKey(const Key('spot-choice-rf_bank_code')),
            )
            .value,
        isTrue,
      );
      // Both controls change the same governed option, not separate answers.
      await _tap(tester, const Key('scene-region-rf_bank_code'));
      expect(
        tester
            .widget<CheckboxListTile>(
              find.byKey(const Key('spot-choice-rf_bank_code')),
            )
            .value,
        isFalse,
      );
      expect(
        find.bySemanticsLabel('No warning signs in this example'),
        findsOneWidget,
      );
      await _tap(tester, const Key('scene-region-rf_bank_none'));
      await _tap(tester, const Key('test-evaluate'));
      expect(find.byKey(const Key('spot-phrase-list')), findsNothing);
      expect(find.text('Warning clue missed'), findsNWidgets(2));
      expect(tester.takeException(), isNull);
      semantics.dispose();
    },
  );

  testWidgets(
    'wrapped library phrases have independent pointer targets without overlapping semantic actions',
    (tester) async {
      final semantics = tester.ensureSemantics();
      final challenge = game.challenges.singleWhere(
        (item) => item.id == 'rf_benign_library',
      );
      await _pump(tester, challenge);
      await _tap(tester, const Key('spot-open-rf_benign_library'));
      final message = find.byKey(const Key('spot-message-rf_benign_library-1'));
      final node = tester.getSemantics(message);
      expect(node.getSemanticsData().label, challenge.surfaceLines[1]);
      expect(node.getSemanticsData().hasAction(SemanticsAction.tap), isFalse);
      expect(node.childrenCount, 0);
      final rich = find
          .descendant(of: message, matching: find.byType(RichText))
          .first;
      final ids = challenge.options
          .where((o) => challenge.surfaceLines[1].contains(o.label))
          .map((o) => o.id)
          .toList();
      final expected = <String>{};
      for (final id in [...ids, ...ids.reversed]) {
        await tester.ensureVisible(message);
        await tester.pumpAndSettle();
        final paragraph = tester.renderObject<RenderParagraph>(rich);
        final label = challenge.options.singleWhere((o) => o.id == id).label;
        final offset = paragraph.text
            .toPlainText(includeSemanticsLabels: false)
            .indexOf(label);
        final box = paragraph
            .getBoxesForSelection(
              TextSelection(baseOffset: offset, extentOffset: offset + 5),
            )
            .first;
        await tester.tapAt(paragraph.localToGlobal(box.toRect().center));
        await tester.pumpAndSettle();
        if (!expected.remove(id)) expected.add(id);
        expect(
          tester
              .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
              .selected,
          expected,
        );
      }
      await _tap(tester, const Key('spot-phrase-list'));
      expect(find.byType(CheckboxListTile), findsNWidgets(4));
      semantics.dispose();
    },
  );

  testWidgets(
    'pointer highlights actual words and correct finds become green',
    (tester) async {
      final challenge = game.challenges.singleWhere(
        (item) => item.id == 'rf_bank',
      );
      await _pump(tester, challenge);
      await _tap(tester, const Key('spot-open-rf_bank'));
      final message = find.byKey(const Key('spot-message-rf_bank-1'));
      await tester.ensureVisible(message);
      await tester.pumpAndSettle();
      final rich = find
          .descendant(of: message, matching: find.byType(RichText))
          .first;
      var paragraph = tester.renderObject<RenderParagraph>(rich);
      final label = challenge.options
          .singleWhere((item) => item.id == 'rf_bank_code')
          .label;
      final offset = paragraph.text
          .toPlainText(includeSemanticsLabels: false)
          .indexOf(label);
      final box = paragraph
          .getBoxesForSelection(
            TextSelection(baseOffset: offset, extentOffset: offset + 5),
          )
          .first;
      await tester.tapAt(paragraph.localToGlobal(box.toRect().center));
      await tester.pumpAndSettle();
      expect(
        tester
            .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
            .selected,
        {'rf_bank_code'},
      );
      await _tap(tester, const Key('test-evaluate'));
      paragraph = tester.renderObject<RenderParagraph>(rich);
      final children = _spans(paragraph.text);
      final found = children.singleWhere((item) => item.text == '✓ $label');
      expect(found.style!.color, const Color(0xff226342));
      expect(found.recognizer, isNull);
      final missed = children.singleWhere(
        (item) => item.text == '! Do not call your bank',
      );
      expect(missed.style!.color, const Color(0xff9c3026));
      expect(find.text('Correctly found'), findsOneWidget);
      expect(find.text('Warning clue missed'), findsOneWidget);
    },
  );

  testWidgets(
    'Tab follows reading order and Space toggles only the focused phrase',
    (tester) async {
      await _pump(
        tester,
        game.challenges.singleWhere((item) => item.id == 'rf_bank'),
      );
      await _tap(tester, const Key('spot-open-rf_bank'));
      const order = [
        'rf_bank_claim',
        'rf_bank_money',
        'rf_bank_code',
        'rf_bank_reward',
      ];
      for (final id in order) {
        await tester.sendKeyEvent(LogicalKeyboardKey.tab);
        await tester.pumpAndSettle();
        expect(
          tester
              .widget<Focus>(find.byKey(Key('scene-region-$id')))
              .focusNode!
              .hasPrimaryFocus,
          isTrue,
        );
        await tester.sendKeyEvent(LogicalKeyboardKey.space);
        await tester.pumpAndSettle();
        expect(
          tester
              .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
              .selected,
          contains(id),
        );
      }
      expect(
        tester
            .widget<DetailedSpotScene>(find.byType(DetailedSpotScene))
            .selected,
        order.toSet(),
      );
    },
  );
}

Future<void> _tap(WidgetTester tester, Key key) async {
  final item = find.byKey(key);
  await tester.ensureVisible(item);
  await tester.pumpAndSettle();
  final widget = tester.widget(item);
  if (widget is Focus) {
    widget.focusNode!.requestFocus();
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
  } else {
    await tester.tap(item);
  }
  await tester.pumpAndSettle();
}

Iterable<TextSpan> _spans(InlineSpan root) sync* {
  if (root is TextSpan) {
    yield root;
    for (final child in root.children ?? <InlineSpan>[]) {
      yield* _spans(child);
    }
  }
}

Future<void> _pump(
  WidgetTester tester,
  LearningGameChallenge challenge, {
  bool accessible = false,
  bool settle = true,
}) async {
  final selected = <String>{};
  var evaluated = false;
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(useMaterial3: true),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          textScaler: TextScaler.linear(accessible ? 2 : 1),
          disableAnimations: accessible,
        ),
        child: child!,
      ),
      home: Scaffold(
        body: SingleChildScrollView(
          child: StatefulBuilder(
            builder: (context, update) => Column(
              children: [
                SpotRedFlagScene(
                  challenge: challenge,
                  selected: selected,
                  evaluated: evaluated,
                  onSelect: (id) => update(() {
                    if (!selected.remove(id)) selected.add(id);
                  }),
                ),
                TextButton(
                  key: const Key('test-evaluate'),
                  onPressed: () => update(() => evaluated = true),
                  child: const Text('Check scene'),
                ),
                if (evaluated)
                  Text(
                    challenge.evaluate(selected).correct
                        ? 'Correct scene answer'
                        : 'Try another look',
                  ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
  if (settle) await tester.pumpAndSettle();
}
