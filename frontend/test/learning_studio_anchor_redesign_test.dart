import 'dart:convert';
import 'dart:io';
import 'dart:ui' show Tristate;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/anchor_lesson_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_studio_page.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late LearningCatalogSnapshot snapshot;

  setUpAll(() {
    final decoded = jsonDecode(
      File('assets/learning/v2/catalog.v2.snapshot.json').readAsStringSync(),
    );
    snapshot = LearningCatalogSnapshot.fromJson(
      (decoded as Map<String, dynamic>).cast<String, Object?>(),
    );
  });

  test('three anchors define short varied stage plans', () {
    expect(anchorLessonPlans.keys, {
      'social_engineering_basics',
      'suspicious_urls',
      'supply_chain_risk',
    });
    for (final plan in anchorLessonPlans.values) {
      expect(plan.stages, hasLength(8));
      expect(
        plan.stages.where((stage) => stage.choices.isNotEmpty).length,
        greaterThanOrEqualTo(4),
      );
      expect(plan.stages.where((stage) => stage.isTechnical), hasLength(1));
      expect(plan.stages.where((stage) => stage.isRemember), hasLength(1));
      expect(
        plan.stages.map((stage) => stage.scene).toSet().length,
        greaterThan(4),
      );
      expect(
        plan.stages.every(
          (stage) => stage.title.length <= 56 && stage.instruction.length <= 96,
        ),
        isTrue,
      );
    }
  });

  testWidgets('social design proof teaches before guided clue work', (
    tester,
  ) async {
    final controller = _controller(snapshot);
    await _pump(
      tester,
      controller: controller,
      location: '/learn/lesson/social_engineering_basics',
    );

    expect(
      find.byKey(const Key('prototype-lesson-social_engineering_basics')),
      findsOneWidget,
    );
    expect(find.text('A storage notice appears'), findsNothing);
    expect(find.textContaining('Social engineering is when'), findsOneWidget);
    expect(find.byKey(const Key('social-pressure-clue')), findsNothing);
    final primerStart = find.byKey(const Key('primer-start-social'));
    await _scrollTo(tester, primerStart);
    await tester.tap(primerStart);
    await tester.pumpAndSettle();
    await _scrollTo(tester, find.byKey(const Key('social-pressure-clue')));
    await tester.tap(find.byKey(const Key('social-pressure-clue')));
    await tester.pumpAndSettle();
    expect(find.text('That deadline is creating pressure.'), findsOneWidget);
    await tester.tap(find.byKey(const Key('social-action-clue')));
    await tester.pumpAndSettle();
    expect(find.text('A storage notice appears'), findsNothing);
    expect(find.text('HOOK'), findsOneWidget);
    final contrast = find.byKey(const Key('choice-independent'));
    await _scrollTo(tester, contrast);
    await tester.tap(contrast);
    await tester.pumpAndSettle();
    expect(find.text('A storage notice appears'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'every anchor stage renders and completes through its interactions',
    (tester) async {
      for (final entry in anchorLessonPlans.entries) {
        final lessonId = entry.key;
        if (lessonId == 'social_engineering_basics') {
          continue;
        }
        final controller = _controller(snapshot);
        await _pump(
          tester,
          controller: controller,
          location: '/learn/lesson/$lessonId',
        );
        expect(find.byKey(Key('anchor-player-$lessonId')), findsOneWidget);
        expect(find.text('1 of 8'), findsOneWidget);
        for (
          var stageIndex = 0;
          stageIndex < entry.value.stages.length;
          stageIndex++
        ) {
          final stage = entry.value.stages[stageIndex];
          expect(find.text(stage.title), findsOneWidget);
          if ({'url_lookalike', 'supply_transfer'}.contains(stage.id)) {
            final wrong = stage.choices.firstWhere((choice) => !choice.correct);
            final choice = find.byKey(
              Key('anchor-choice-${stage.id}-${wrong.id}'),
            );
            await _scrollTo(tester, choice);
            await tester.tap(choice);
            await tester.pumpAndSettle();
            final practice = find.byKey(const Key('lesson-follow-up-open'));
            await _scrollTo(tester, practice);
            expect(practice, findsOneWidget);
            expect(controller.completedLessonIds, isEmpty);
          }
          final ids = stage.expectedOrder.isNotEmpty
              ? stage.expectedOrder
              : stage.choices.isEmpty
              ? const <String>[]
              : stage.requiredSelections > 1
              ? stage.choices
                    .take(stage.requiredSelections)
                    .map((choice) => choice.id)
                    .toList()
              : [
                  stage.choices
                      .firstWhere(
                        (choice) => choice.correct,
                        orElse: () => stage.choices.first,
                      )
                      .id,
                ];
          for (final id in ids) {
            final choice = find.byKey(
              Key('anchor-choice-${stage.id}-$id'),
              skipOffstage: false,
            );
            await _scrollTo(tester, choice);
            await tester.tap(choice);
            await tester.pumpAndSettle();
          }
          final action = find.byKey(
            Key(stage.isRemember ? 'anchor-finish' : 'anchor-continue'),
            skipOffstage: false,
          );
          await _scrollTo(tester, action);
          await tester.tap(action);
          await tester.pumpAndSettle();
        }
        expect(find.byKey(const Key('anchor-completion')), findsOneWidget);
        expect(tester.takeException(), isNull);
      }
      expect(snapshot.catalogDigest, expectedLearningCatalogDigest);
      expect(snapshot.catalog.lessons, hasLength(24));
    },
  );

  testWidgets(
    'anchor is usable at 320px, 200 percent text, and reduced motion',
    (tester) async {
      tester.view.physicalSize = const Size(640, 1800);
      tester.view.devicePixelRatio = 2;
      addTearDown(tester.view.reset);
      final semantics = tester.ensureSemantics();
      final controller = _controller(snapshot);

      await _pump(
        tester,
        controller: controller,
        location: '/learn/lesson/suspicious_urls',
        textScale: 2,
        reducedMotion: true,
      );

      expect(
        find.byKey(const Key('anchor-player-suspicious_urls')),
        findsOneWidget,
      );
      final choice = find.byKey(
        const Key('anchor-choice-url_target-registered'),
        skipOffstage: false,
      );
      await tester.scrollUntilVisible(
        choice,
        300,
        scrollable: find.byType(Scrollable).first,
      );
      await tester.pump();
      await tester.tap(choice);
      await tester.pump();
      expect(find.textContaining('main ownership clue'), findsOneWidget);
      expect(
        tester.getSemantics(choice).flagsCollection.isSelected,
        Tristate.isTrue,
      );
      final continueButton = find.byKey(
        const Key('anchor-continue'),
        skipOffstage: false,
      );
      await _scrollTo(tester, continueButton);
      await tester.tap(continueButton);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('url-teaching-animation')), findsOneWidget);
      expect(find.textContaining('wrong owner'), findsOneWidget);
      expect(find.text('Open the real site yourself'), findsOneWidget);
      expect(tester.takeException(), isNull);

      await _pump(
        tester,
        controller: _controller(snapshot),
        location: '/learn/lesson/social_engineering_basics',
        textScale: 2,
        reducedMotion: true,
      );
      final pressureClue = find.byKey(
        const Key('social-pressure-clue'),
        skipOffstage: false,
      );
      final primerStart = find.byKey(
        const Key('primer-start-social'),
        skipOffstage: false,
      );
      await _scrollTo(tester, primerStart);
      await tester.tap(primerStart);
      await tester.pumpAndSettle();
      await _scrollTo(tester, pressureClue);
      await tester.tap(pressureClue);
      await tester.pumpAndSettle();
      final actionClue = find.byKey(
        const Key('social-action-clue'),
        skipOffstage: false,
      );
      await _scrollTo(tester, actionClue);
      await tester.tap(actionClue);
      await tester.pumpAndSettle();
      expect(
        find.byKey(const Key('prototype-social-engineering')),
        findsOneWidget,
      );
      expect(find.text('HOOK'), findsOneWidget);
      expect(tester.takeException(), isNull);

      await _pump(
        tester,
        controller: _controller(snapshot),
        location: '/learn/lesson/supply_chain_risk',
        textScale: 2,
        reducedMotion: true,
      );
      for (final id in ['vendor', 'update', 'org_a', 'org_b', 'org_c']) {
        final supplyChoice = find.byKey(
          Key('anchor-choice-supply_flow-$id'),
          skipOffstage: false,
        );
        await _scrollTo(tester, supplyChoice);
        await tester.tap(supplyChoice);
        await tester.pumpAndSettle();
      }
      final supplyContinue = find.byKey(
        const Key('anchor-continue'),
        skipOffstage: false,
      );
      await _scrollTo(tester, supplyContinue);
      await tester.tap(supplyContinue);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('supply-learner-figure')), findsOneWidget);
      expect(find.byKey(const Key('supply-story-progress')), findsOneWidget);
      expect(tester.takeException(), isNull);
      semantics.dispose();
    },
  );

  testWidgets('Learn home quick challenge gives specific visual feedback', (
    tester,
  ) async {
    final controller = _controller(snapshot);
    await _pump(tester, controller: controller, location: '/learn');

    expect(find.byKey(const Key('learning-quick-challenge')), findsOneWidget);
    await tester.tap(find.byKey(const Key('quick-choice-deadline')));
    await tester.pumpAndSettle();
    expect(find.textContaining('short deadline tries to rush'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('remaining anchors include a direct animated teaching visual', (
    tester,
  ) async {
    await _pump(
      tester,
      controller: _controller(snapshot),
      location: '/learn/lesson/suspicious_urls',
    );
    await tester.tap(
      find.byKey(const Key('anchor-choice-url_target-registered')),
    );
    await tester.pumpAndSettle();
    await _scrollTo(tester, find.byKey(const Key('anchor-continue')));
    await tester.tap(find.byKey(const Key('anchor-continue')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('url-teaching-animation')), findsOneWidget);
    expect(find.byKey(const Key('url-credential-token')), findsOneWidget);
    expect(find.byKey(const Key('url-stop-barrier')), findsOneWidget);
    expect(find.byKey(const Key('url-learner-figure')), findsOneWidget);
    expect(find.byKey(const Key('url-story-progress')), findsOneWidget);
    expect(find.textContaining('would receive anything'), findsOneWidget);

    await _pump(
      tester,
      controller: _controller(snapshot),
      location: '/learn/lesson/supply_chain_risk',
    );
    for (final id in ['vendor', 'update', 'org_a', 'org_b', 'org_c']) {
      final choice = find.byKey(Key('anchor-choice-supply_flow-$id'));
      await _scrollTo(tester, choice);
      await tester.tap(choice);
      await tester.pumpAndSettle();
    }
    await _scrollTo(tester, find.byKey(const Key('anchor-continue')));
    await tester.tap(find.byKey(const Key('anchor-continue')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('supply-impact-animation')), findsOneWidget);
    expect(find.byKey(const Key('supply-work-computer')), findsOneWidget);
    expect(find.byKey(const Key('supply-learner-figure')), findsOneWidget);
    expect(find.byKey(const Key('supply-story-progress')), findsOneWidget);
    expect(find.textContaining('several customers'), findsOneWidget);
    expect(find.textContaining('problem arrives inside'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('flow feedback stays next to the selected node on mobile', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(640, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await _pump(
      tester,
      controller: _controller(snapshot),
      location: '/learn/lesson/supply_chain_risk',
    );

    final vendor = find.byKey(
      const Key('anchor-choice-supply_flow-vendor'),
      skipOffstage: false,
    );
    await _scrollTo(tester, vendor);
    await tester.tap(vendor);
    await tester.pumpAndSettle();
    expect(
      find.byKey(const Key('network-inline-feedback-vendor')),
      findsOneWidget,
    );
    expect(find.textContaining('creates an update'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'URL visual demonstrates lure, consequence, reaction, and defense',
    (tester) async {
      await _pump(
        tester,
        controller: _controller(snapshot),
        location: '/learn/lesson/suspicious_urls',
      );
      await tester.tap(
        find.byKey(const Key('anchor-choice-url_target-registered')),
      );
      await tester.pumpAndSettle();
      await _scrollTo(
        tester,
        find.byKey(const Key('anchor-continue'), skipOffstage: false),
      );
      await tester.tap(
        find.byKey(const Key('anchor-continue'), skipOffstage: false),
      );
      await tester.pumpAndSettle();
      expect(find.text('Example Support'), findsOneWidget);
      expect(find.textContaining('security-check.invalid'), findsWidgets);
      expect(find.textContaining('wrong owner'), findsOneWidget);
      expect(find.text('Open the real site yourself'), findsOneWidget);
      expect(find.textContaining('stops the handoff'), findsOneWidget);
      expect(find.byIcon(Icons.volume_up_outlined), findsNothing);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'retired flashcard links open Learn without flashcard entry points',
    (tester) async {
      final controller = _controller(snapshot);
      final deck = snapshot.catalog.flashcardDecks.first;
      await _pump(
        tester,
        controller: controller,
        location: '/learn/flashcards/${deck.deckId}',
      );

      expect(find.byKey(const Key('learning-studio-home')), findsOneWidget);
      expect(find.byKey(const Key('learning-flashcard')), findsNothing);
      expect(find.text('Open flashcards', skipOffstage: false), findsNothing);
      expect(find.text(deck.title, skipOffstage: false), findsNothing);
      expect(tester.takeException(), isNull);
    },
  );
}

LearningStudioController _controller(LearningCatalogSnapshot snapshot) =>
    LearningStudioController(_FakeGateway(snapshot), () => false);

Future<void> _pump(
  WidgetTester tester, {
  required LearningStudioController controller,
  required String location,
  double textScale = 1,
  bool reducedMotion = false,
}) async {
  await tester.pumpWidget(const SizedBox.shrink());
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          textScaler: TextScaler.linear(textScale),
          disableAnimations: reducedMotion,
        ),
        child: child!,
      ),
      home: Scaffold(
        body: LearningStudioPage(
          controller: controller,
          initialLocation: location,
          onNavigate: (_) {},
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

Future<void> _scrollTo(WidgetTester tester, Finder finder) async {
  await tester.scrollUntilVisible(
    finder,
    240,
    scrollable: find.byType(Scrollable).first,
  );
  await tester.pumpAndSettle();
}

final class _FakeGateway implements LearningStudioGateway {
  const _FakeGateway(this.snapshot);
  final LearningCatalogSnapshot snapshot;

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async => snapshot;

  @override
  Future<LearningProgress> loadProgress() async =>
      const LearningProgress(totalXp: 0, activities: []);

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) async => LearningProgress(
    totalXp: eventKind == 'lesson_completed' ? 20 : 0,
    activities: [
      LearningActivityProgress(
        activityId: lesson.lessonId,
        status: eventKind == 'lesson_completed' ? 'completed' : 'in_progress',
        lastComponentId: component.componentId,
        earnedPoints: 0,
        availablePoints: 0,
        xpAwarded: eventKind == 'lesson_completed' ? 20 : 0,
      ),
    ],
  );
}
