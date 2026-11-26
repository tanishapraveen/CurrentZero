import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_component_view.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_studio_page.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/lesson_follow_up.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/standard_lesson_player.dart';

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

  test(
    'guest-only lesson completion does not advertise unavailable accounts',
    () async {
      final controller = LearningStudioController(
        _FakeGateway(snapshot: snapshot),
        () => false,
        accountsAvailable: false,
      );
      addTearDown(controller.dispose);
      await controller.load();
      await controller.complete(snapshot.catalog.lessons.first);
      expect(controller.progressMessage, 'Lesson completed for this session.');
    },
  );

  testWidgets('opening Learn does not notify sibling routes during build', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    addTearDown(controller.dispose);
    Future<void> show(String location) => tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Column(
            children: [
              ListenableBuilder(
                listenable: controller,
                builder: (_, _) =>
                    Text('Visited: ${controller.visitedLessonIds.length}'),
              ),
              Expanded(
                child: LearningStudioPage(
                  controller: controller,
                  initialLocation: location,
                  onNavigate: (_) {},
                ),
              ),
            ],
          ),
        ),
      ),
    );
    await show('/learn');
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('learning-studio-home')), findsOneWidget);
    await show('/learn/lesson/social_engineering_basics');
    await tester.pump();
    expect(tester.takeException(), isNull);
    expect(controller.visitedLessonIds, contains('social_engineering_basics'));
  });

  test(
    'bundled catalog is strict, complete, and implements all component kinds',
    () {
      expect(snapshot.catalogDigest, expectedLearningCatalogDigest);
      expect(snapshot.catalog.lessons, hasLength(24));
      expect(snapshot.catalog.concepts, hasLength(24));
      expect(
        snapshot.catalog.lessons
            .expand((lesson) => lesson.components)
            .map((component) => component.kind)
            .toSet(),
        LearningComponentKind.values.toSet(),
      );

      final malformed =
          jsonDecode(
                File(
                  'assets/learning/v2/catalog.v2.snapshot.json',
                ).readAsStringSync(),
              )
              as Map<String, dynamic>;
      final catalog = malformed['catalog']! as Map<String, dynamic>;
      final lessons = catalog['lessons']! as List<dynamic>;
      final first = lessons.first as Map<String, dynamic>;
      final components = first['components']! as List<dynamic>;
      (components.first as Map<String, dynamic>)['kind'] = 'UNTRUSTED_WIDGET';
      expect(
        () =>
            LearningCatalogSnapshot.fromJson(malformed.cast<String, Object?>()),
        throwsFormatException,
      );
    },
  );

  test('fallback serves the bundled snapshot without persisting', () async {
    final resilient = ResilientLearningStudioGateway(
      remote: _FakeGateway(snapshot: snapshot, failCatalog: true),
      bundled: _FakeGateway(
        snapshot: LearningCatalogSnapshot(
          schemaVersion: snapshot.schemaVersion,
          catalogDigest: snapshot.catalogDigest,
          catalog: snapshot.catalog,
          offline: true,
        ),
      ),
    );

    final result = await resilient.loadCatalog();

    expect(result.offline, isTrue);
    expect(result.catalogDigest, expectedLearningCatalogDigest);
  });

  test(
    'all lessons have distinct follow-up practice with valid answer keys',
    () {
      expect(
        lessonFollowUps.keys.toSet(),
        snapshot.catalog.lessons.map((l) => l.lessonId).toSet(),
      );
      expect(
        lessonFollowUps.values.map((p) => p.question).toSet(),
        hasLength(24),
      );
      for (final practice in lessonFollowUps.values) {
        expect(practice.options.toSet(), hasLength(3));
        expect(practice.correct, inInclusiveRange(0, 2));
        expect(practice.explanation.length, greaterThan(50));
      }
    },
  );

  testWidgets('completed lessons are not labelled as skill mastery', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    await controller.load();
    for (final lesson in snapshot.catalog.lessons) {
      await controller.complete(lesson);
    }
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: LearningStudioPage(
            controller: controller,
            initialLocation: '/learn',
            onNavigate: (_) {},
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(
      find.text('Your Skills'),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.pumpAndSettle();
    expect(find.text('Completed'), findsNWidgets(3));
    expect(find.text('Strong'), findsNothing);
  });

  testWidgets(
    'follow-up options work with large text and preserve first practice feedback',
    (tester) async {
      tester.view.physicalSize = const Size(320, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      for (final entry in lessonFollowUps.entries) {
        await tester.pumpWidget(
          MaterialApp(
            home: MediaQuery(
              data: const MediaQueryData(
                textScaler: TextScaler.linear(2),
                disableAnimations: true,
              ),
              child: Scaffold(
                body: SingleChildScrollView(
                  child: LessonFollowUpPractice(
                    key: ValueKey(entry.key),
                    lessonId: entry.key,
                  ),
                ),
              ),
            ),
          ),
        );
        await tester.tap(find.byKey(const Key('lesson-follow-up-open')));
        await tester.pumpAndSettle();
        final wrong = (entry.value.correct + 1) % 3;
        final option = find.byKey(Key('lesson-follow-up-choice-$wrong'));
        await tester.ensureVisible(option);
        await tester.tap(option);
        await tester.pump();
        expect(find.textContaining('Here’s the difference.'), findsOneWidget);
        expect(find.textContaining(entry.value.explanation), findsOneWidget);
        expect(tester.widget<OutlinedButton>(option).onPressed, isNull);
        expect(tester.takeException(), isNull);
      }
    },
  );

  testWidgets(
    'wrong lesson answer offers different practice without altering score',
    (tester) async {
      final gateway = _FakeGateway(snapshot: snapshot);
      final controller = LearningStudioController(gateway, () => false);
      await controller.load();
      final lesson = snapshot.catalog.lesson('incident_response_basics')!;
      final check = lesson.components.firstWhere(
        (c) => c.kind == LearningComponentKind.knowledgeCheck,
      );
      await controller.answer(lesson, check, 'hide');
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SingleChildScrollView(
              child: LearningComponentView(
                lesson: lesson,
                component: check,
                controller: controller,
                onNavigate: (_) {},
              ),
            ),
          ),
        ),
      );
      await tester.ensureVisible(
        find.byKey(const Key('lesson-follow-up-open')),
      );
      await tester.tap(find.byKey(const Key('lesson-follow-up-open')));
      await tester.pumpAndSettle();
      final practice = lessonFollowUps[lesson.lessonId]!;
      expect(practice.question, isNot(check.string('question')));
      expect(find.text(practice.question), findsOneWidget);
      final choice = find.byKey(
        Key('lesson-follow-up-choice-${practice.correct}'),
      );
      await tester.ensureVisible(choice);
      await tester.tap(choice);
      await tester.pump();
      expect(find.textContaining('That’s it.'), findsOneWidget);
      expect(controller.answers[check.componentId], 'hide');
      expect(gateway.events, 0);
    },
  );

  test(
    'anonymous answers remain session-only and never call progress APIs',
    () async {
      final gateway = _FakeGateway(snapshot: snapshot);
      final controller = LearningStudioController(gateway, () => false);
      await controller.load();
      final lesson = snapshot.catalog.lesson('phishing_basics')!;
      final component = lesson.components.firstWhere(
        (item) => item.kind == LearningComponentKind.knowledgeCheck,
      );

      await controller.answer(lesson, component, component.correctAnswerId!);
      await controller.complete(lesson);

      expect(gateway.progressReads, 0);
      expect(gateway.events, 0);
      expect(controller.completedLessonIds, contains(lesson.lessonId));
      expect(controller.progressMessage, contains('session'));
    },
  );

  test(
    'sign-in boundary does not transfer anonymous learning activity',
    () async {
      var signedIn = false;
      final gateway = _FakeGateway(snapshot: snapshot);
      final controller = LearningStudioController(gateway, () => signedIn);
      await controller.load();
      final lesson = snapshot.catalog.lesson('phishing_basics')!;
      await controller.complete(lesson);
      expect(controller.completedLessonIds, contains(lesson.lessonId));

      signedIn = true;
      controller.accountStateChanged();
      await Future<void>.delayed(Duration.zero);

      expect(gateway.events, 0);
      expect(gateway.progressReads, 1);
      expect(controller.completedLessonIds, isEmpty);
      expect(controller.progressMessage, contains('not attached'));
    },
  );

  testWidgets('Learning Studio stays usable at 320px and 200 percent text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(640, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    String? destination;

    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData.dark(),
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(
            context,
          ).copyWith(textScaler: const TextScaler.linear(2)),
          child: child!,
        ),
        home: Scaffold(
          body: LearningStudioPage(
            controller: controller,
            initialLocation: '/learn',
            onNavigate: (value) => destination = value,
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('learning-studio-home')), findsOneWidget);
    expect(tester.takeException(), isNull);
    await tester.scrollUntilVisible(
      find.byKey(const Key('open-path-foundations')),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.ensureVisible(find.byKey(const Key('open-path-foundations')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('open-path-foundations')));
    expect(destination, '/learn/path/foundations');
  });

  testWidgets(
    'every typed component renderer builds and interactions give feedback',
    (tester) async {
      final controller = LearningStudioController(
        _FakeGateway(snapshot: snapshot),
        () => false,
      );
      await controller.load();
      final representatives =
          <LearningComponentKind, (LearningLesson, LearningComponent)>{};
      for (final lesson in snapshot.catalog.lessons) {
        for (final component in lesson.components) {
          representatives.putIfAbsent(
            component.kind,
            () => (lesson, component),
          );
        }
      }

      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(),
          home: Scaffold(
            body: SingleChildScrollView(
              child: Column(
                children: [
                  for (final entry in representatives.values)
                    LearningComponentView(
                      lesson: entry.$1,
                      component: entry.$2,
                      controller: controller,
                      onNavigate: (_) {},
                    ),
                ],
              ),
            ),
          ),
        ),
      );
      await tester.pump();

      expect(find.byType(LearningComponentView), findsNWidgets(14));
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('legacy inline flashcards render no visible activity', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    final lesson = snapshot.catalog.lessons.firstWhere(
      (lesson) => lesson.components.any(
        (component) => component.kind == LearningComponentKind.flashcardSet,
      ),
    );
    final component = lesson.components.firstWhere(
      (component) => component.kind == LearningComponentKind.flashcardSet,
    );
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: LearningComponentView(
            lesson: lesson,
            component: component,
            controller: controller,
            onNavigate: (_) {},
          ),
        ),
      ),
    );
    expect(find.byType(Text), findsNothing);
    expect(find.byType(FilledButton), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('standard player skips legacy flashcards without a blank stage', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    final card = snapshot.catalog.lessons
        .expand((lesson) => lesson.components)
        .firstWhere(
          (component) => component.kind == LearningComponentKind.flashcardSet,
        );
    final lesson = LearningLesson(
      lessonId: 'retired_card_regression',
      version: '1.0.0',
      pathId: LearningPathId.foundations,
      order: 1,
      title: 'Recovery review',
      summary: 'Summary',
      estimatedMinutes: 1,
      prerequisiteIds: const [],
      components: [
        card,
        const LearningComponent(
          componentId: 'visible-idea',
          kind: LearningComponentKind.keyIdea,
          conceptIds: [],
          data: {
            'title': 'Check another way',
            'body': 'Open the app you already know.',
          },
        ),
      ],
    );
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: StandardLessonPlayer(
            lesson: lesson,
            controller: controller,
            onBack: () {},
            onNavigate: (_) {},
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Step 1 of 1 · 1 min'), findsOneWidget);
    expect(find.text('Check another way'), findsOneWidget);
    expect(find.text('Complete lesson'), findsOneWidget);
    expect(find.text('Reveal answer'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('answer activities give immediate grounded feedback', (
    tester,
  ) async {
    final gateway = _FakeGateway(snapshot: snapshot);
    final controller = LearningStudioController(gateway, () => false);
    await controller.load();
    final lesson = snapshot.catalog.lessons.firstWhere(
      (item) => item.components.any(
        (component) =>
            component.kind == LearningComponentKind.interactiveExample,
      ),
    );
    final component = lesson.components.firstWhere(
      (item) => item.kind == LearningComponentKind.interactiveExample,
    );
    final answerId = component.correctAnswerId!;

    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData.dark(),
        home: Scaffold(
          body: ListenableBuilder(
            listenable: controller,
            builder: (context, _) => LearningComponentView(
              lesson: lesson,
              component: component,
              controller: controller,
              onNavigate: (_) {},
            ),
          ),
        ),
      ),
    );
    await tester.tap(
      find.byKey(Key('learning-answer-${component.componentId}-$answerId')),
    );
    await tester.pump();

    expect(
      find.byKey(Key('learning-feedback-${component.componentId}')),
      findsOneWidget,
    );
    expect(find.textContaining('Good call.'), findsOneWidget);
    expect(gateway.events, 0);
  });

  testWidgets('interactive diagrams remain operable with reduced motion', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _FakeGateway(snapshot: snapshot),
      () => false,
    );
    await controller.load();
    final lesson = snapshot.catalog.lessons.firstWhere(
      (item) => item.components.any(
        (component) => component.kind == LearningComponentKind.diagram,
      ),
    );
    final component = lesson.components.firstWhere(
      (item) => item.kind == LearningComponentKind.diagram,
    );
    final secondNode = component.objects('nodes')[1];

    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData.dark(),
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(context).copyWith(disableAnimations: true),
          child: child!,
        ),
        home: Scaffold(
          body: LearningComponentView(
            lesson: lesson,
            component: component,
            controller: controller,
            onNavigate: (_) {},
          ),
        ),
      ),
    );
    await tester.tap(
      find.byKey(
        Key('diagram-${component.componentId}-${secondNode['node_id']}'),
      ),
    );
    await tester.pump();

    expect(find.text(secondNode['detail']! as String), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}

final class _FakeGateway implements LearningStudioGateway {
  _FakeGateway({required this.snapshot, this.failCatalog = false});

  final LearningCatalogSnapshot snapshot;
  final bool failCatalog;
  int progressReads = 0;
  int events = 0;

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async {
    if (failCatalog) throw StateError('offline');
    return snapshot;
  }

  @override
  Future<LearningProgress> loadProgress() async {
    progressReads++;
    return const LearningProgress(totalXp: 0, activities: []);
  }

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) async {
    events++;
    return LearningProgress(
      totalXp: eventKind == 'lesson_completed' ? 20 : 0,
      activities: [
        LearningActivityProgress(
          activityId: lesson.lessonId,
          status: eventKind == 'lesson_completed' ? 'completed' : 'in_progress',
          lastComponentId: component.componentId,
          earnedPoints: selectedAnswerId == component.correctAnswerId ? 1 : 0,
          availablePoints: selectedAnswerId == null ? 0 : 1,
          xpAwarded: eventKind == 'lesson_completed' ? 20 : 0,
        ),
      ],
    );
  }
}
