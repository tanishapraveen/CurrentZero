import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/closure/closure_lesson_player.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/closure/lesson_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/closure/lesson_scenes.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/closure/lesson_workshops.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_studio_page.dart';

const _steps = <String, List<String>>{
  'phishing_basics': ['bait', 'button', 'secret'],
  'risk_vs_confidence': ['covered', 'clear'],
  'safe_verification': ['message', 'known'],
  'password_account_security': ['same', 'different'],
  'personal_information_safety': ['name', 'activity', 'address', 'alone'],
  'lookalike_domains': ['known', 'disguise', 'page'],
  'urgency_and_pressure': ['pause', 'inspect'],
  'credential_requests': ['own', 'chat'],
  'payment_scams': ['flip', 'send'],
  'delivery_scams': ['text', 'order', 'parcel'],
  'message_impersonation': ['first', 'second', 'call'],
  'screenshot_scams': ['edit', 'account'],
  'domain_structure': ['connection', 'room', 'building', 'shelf'],
  'homoglyphs_idn': ['latin', 'cyrillic', 'international'],
  'redirect_concepts': ['next-stop', 'next-stop', 'unknown'],
  'network_security': ['shared', 'guest'],
  'incident_response_basics': ['stop', 'tell', 'follow'],
};

void main() {
  late LearningCatalogSnapshot snapshot;
  setUpAll(() {
    snapshot = LearningCatalogSnapshot.fromJson(
      (jsonDecode(
                File(
                  'assets/learning/v2/catalog.v2.snapshot.json',
                ).readAsStringSync(),
              )
              as Map<String, dynamic>)
          .cast<String, Object?>(),
    );
  });

  test(
    'closure covers exactly the 17 remaining catalog IDs and preserves seven approvals',
    () {
      const approved = {
        'social_engineering_basics',
        'suspicious_urls',
        'supply_chain_risk',
        'url_encoding',
        'mfa_basics',
        'qr_phishing',
        'malware_vs_phishing',
      };
      expect(closureLessonPlans.keys.toSet().intersection(approved), isEmpty);
      expect({
        ...closureLessonPlans.keys,
        ...approved,
      }, snapshot.catalog.lessons.map((x) => x.lessonId).toSet());
      expect(_steps.keys.toSet(), closureLessonPlans.keys.toSet());
      for (final plan in closureLessonPlans.values) {
        expect(plan.chapters.first.kind, isNot(LessonPanel.workshop));
        expect(
          plan.chapters.where((x) => x.kind == LessonPanel.workshop),
          hasLength(1),
        );
        expect(
          plan.chapters.any((x) => x.kind == LessonPanel.contrast),
          isTrue,
        );
        final governed = snapshot.catalog.lesson(plan.id)!;
        expect(
          governed.components.where(
            (x) => x.kind == LearningComponentKind.knowledgeCheck,
          ),
          hasLength(1),
        );
      }
    },
  );

  for (final id in closureLessonPlans.keys) {
    testWidgets(
      '$id: complete teaching, exploration, scored answer and anonymous completion',
      (tester) async {
        final gateway = _Gateway(snapshot);
        final controller = LearningStudioController(gateway, () => false);
        await controller.load();
        await _pumpLesson(tester, snapshot, controller, id);
        expect(find.byKey(const Key('lesson-paper-heading')), findsOneWidget);
        final plan = closureLessonPlans[id]!;
        for (var i = 0; i < plan.chapters.length; i++) {
          expect(
            tester
                .widget<Text>(find.byKey(const Key('closure-chapter-title')))
                .data,
            plan.chapters[i].title,
          );
          if (plan.chapters[i].kind == LessonPanel.workshop) {
            expect(
              tester
                  .widget<FilledButton>(find.byKey(const Key('closure-next')))
                  .onPressed,
              isNull,
            );
            for (final step in _steps[id]!) {
              await _tap(tester, 'explore-$step');
            }
            expect(
              tester
                  .widget<FilledButton>(find.byKey(const Key('closure-next')))
                  .onPressed,
              isNotNull,
            );
          }
          await _tap(tester, 'closure-next');
          expect(tester.takeException(), isNull);
        }
        final check = snapshot.catalog
            .lesson(id)!
            .components
            .firstWhere((x) => x.kind == LearningComponentKind.knowledgeCheck);
        expect(find.text(plan.checkWords), findsNothing);
        await _tap(tester, 'lesson-reminder-$id');
        expect(find.text(plan.checkWords), findsOneWidget);
        expect(
          tester
              .widget<FilledButton>(find.byKey(const Key('closure-next')))
              .onPressed,
          isNull,
        );
        await _tap(
          tester,
          'learning-answer-${check.componentId}-${check.correctAnswerId}',
        );
        expect(find.textContaining('Good call.'), findsOneWidget);
        await _tap(tester, 'closure-next');
        expect(controller.completedLessonIds, contains(id));
        expect(gateway.events, isEmpty);
        await _tap(tester, 'closure-review');
        expect(find.text(plan.chapters.first.title), findsOneWidget);
        expect(
          tester
              .widget<FilledButton>(find.byKey(const Key('closure-next')))
              .onPressed,
          isNotNull,
        );
      },
    );

    testWidgets(
      '$id: every chapter and activity fits 320px with double text and reduced motion',
      (tester) async {
        tester.view.physicalSize = const Size(640, 1800);
        tester.view.devicePixelRatio = 2;
        addTearDown(tester.view.reset);
        final controller = LearningStudioController(
          _Gateway(snapshot),
          () => false,
        );
        await controller.load();
        await _pumpLesson(tester, snapshot, controller, id, enlarged: true);
        for (final chapter in closureLessonPlans[id]!.chapters) {
          expect(
            tester.takeException(),
            isNull,
            reason: '$id ${chapter.title}',
          );
          if (chapter.kind == LessonPanel.workshop) {
            for (final step in _steps[id]!) {
              await _tap(tester, 'explore-$step');
              expect(tester.takeException(), isNull, reason: '$id $step');
            }
          }
          await _tap(tester, 'closure-next');
        }
        final check = snapshot.catalog
            .lesson(id)!
            .components
            .firstWhere((x) => x.kind == LearningComponentKind.knowledgeCheck);
        await _tap(
          tester,
          'learning-answer-${check.componentId}-${check.correctAnswerId}',
        );
        await _tap(tester, 'closure-next');
        expect(tester.takeException(), isNull);
      },
    );
  }

  testWidgets(
    'password comparison limits which doors a copied password opens',
    (tester) async {
      await _pumpWorkshop(tester, 'password_account_security');
      expect(find.text('Ready to try the key'), findsNWidgets(3));
      expect(find.text('Copied key does not fit'), findsNothing);
      await _tap(tester, 'explore-same');
      expect(find.text('Copied key fits'), findsNWidgets(3));
      await _tap(tester, 'explore-different');
      expect(find.text('Copied key fits'), findsOneWidget);
      expect(find.text('Copied key does not fit'), findsNWidgets(2));
    },
  );

  testWidgets(
    'editing a payment image never changes the pretend account balance',
    (tester) async {
      await _pumpWorkshop(tester, 'screenshot_scams');
      await _tap(tester, 'explore-edit');
      expect(find.text('PAID ✓'), findsOneWidget);
      expect(find.text('Money received: 0 coins'), findsOneWidget);
      await _tap(tester, 'explore-account');
      expect(
        find.textContaining('Changing a screenshot did not make a payment'),
        findsOneWidget,
      );
    },
  );

  testWidgets(
    'more visible evidence never changes the risk teaching card into a safety promise',
    (tester) async {
      await _pumpWorkshop(tester, 'risk_vs_confidence');
      const risk =
          'Sending money to the wrong person could cause a loss. The payment request still needs checking.';
      await _tap(tester, 'explore-covered');
      expect(find.text(risk), findsOneWidget);
      await _tap(tester, 'explore-clear');
      expect(find.text(risk), findsOneWidget);
      expect(
        find.textContaining('still do not know who posted it'),
        findsOneWidget,
      );
    },
  );

  testWidgets(
    'incident sequence explains an out-of-order choice and permits correction',
    (tester) async {
      var completed = 0;
      await _pumpWorkshop(
        tester,
        'incident_response_basics',
        onExplored: () => completed++,
      );
      expect(find.text('Tell the support team what happened'), findsOneWidget);
      expect(find.text('Follow their recovery steps'), findsOneWidget);
      expect(find.textContaining('adult'), findsNothing);
      await _tap(tester, 'explore-follow');
      expect(completed, 0);
      expect(find.textContaining('First stop interacting'), findsOneWidget);
      await _tap(tester, 'explore-stop');
      await _tap(tester, 'explore-follow');
      expect(completed, 0);
      expect(
        find.textContaining('Tell the support team what happened first'),
        findsOneWidget,
      );
      await _tap(tester, 'explore-tell');
      expect(
        find.textContaining('A staff member comes to help'),
        findsOneWidget,
      );
      await _tap(tester, 'explore-follow');
      expect(
        find.textContaining(
          'Follow the school technology team’s recovery steps',
        ),
        findsOneWidget,
      );
      expect(completed, 1);
      await _tap(tester, 'explore-follow');
      expect(completed, 1);
    },
  );

  testWidgets(
    'the routed lesson is the new player and preserves real completion events',
    (tester) async {
      final gateway = _Gateway(snapshot);
      final controller = LearningStudioController(gateway, () => true);
      await controller.load();
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: LearningStudioPage(
              controller: controller,
              initialLocation: '/learn/lesson/phishing_basics',
              onNavigate: (_) {},
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.byType(ClosureLessonPlayer), findsOneWidget);
      for (final chapter in closureLessonPlans['phishing_basics']!.chapters) {
        if (chapter.kind == LessonPanel.workshop) {
          for (final step in _steps['phishing_basics']!) {
            await _tap(tester, 'explore-$step');
          }
        }
        await _tap(tester, 'closure-next');
      }
      await _tap(tester, 'learning-answer-phishing_basics_check-button');
      expect(find.textContaining('Not quite.'), findsOneWidget);
      expect(controller.completedLessonIds, isEmpty);
      expect(gateway.events, [
        'lesson_interaction_answered:phishing_basics_check:button',
      ]);
      await _tap(tester, 'closure-next');
      expect(
        gateway.events.last,
        'lesson_completed:phishing_basics_summary:null',
      );
    },
  );

  testWidgets(
    'sign-in clears current anonymous lesson navigation without transferring activity',
    (tester) async {
      var signedIn = false;
      final gateway = _Gateway(snapshot);
      final controller = LearningStudioController(gateway, () => signedIn);
      await controller.load();
      await _pumpLesson(tester, snapshot, controller, 'phishing_basics');
      await _tap(tester, 'closure-next');
      expect(find.text('A trick with a believable story'), findsOneWidget);
      signedIn = true;
      controller.accountStateChanged();
      await tester.pumpAndSettle();
      expect(find.text('Maya gets a surprise'), findsOneWidget);
      expect(gateway.events, isEmpty);
    },
  );

  test(
    'old completion does not mark revised lessons complete or hide current progress',
    () async {
      final gateway = _Gateway(snapshot);
      gateway.stored = [
        const LearningActivityProgress(
          activityId: 'phishing_basics',
          contentVersion: '1.0.0',
          status: 'completed',
          lastComponentId: 'phishing_basics_summary',
          earnedPoints: 2,
          availablePoints: 2,
          xpAwarded: 20,
        ),
      ];
      final controller = LearningStudioController(gateway, () => true);
      await controller.load();
      expect(controller.completedLessonIds, isEmpty);
      expect(controller.recommendation()?.lessonId, 'phishing_basics');
      final lesson = snapshot.catalog.lesson('phishing_basics')!;
      final check = lesson.components.firstWhere(
        (x) => x.kind == LearningComponentKind.knowledgeCheck,
      );
      await controller.answer(lesson, check, check.correctAnswerId!);
      expect(controller.serverProgress!.activities, hasLength(2));
      expect(controller.completedLessonIds, isEmpty);
      await controller.complete(lesson);
      expect(controller.serverProgress!.activities, hasLength(2));
      expect(controller.completedLessonIds, contains('phishing_basics'));
      expect(
        controller.serverProgress!.activities
            .map((x) => x.contentVersion)
            .toSet(),
        {'1.0.0', '1.1.0'},
      );
    },
  );

  testWidgets(
    'scene can pause, replay, and present its complete reduced-motion caption',
    (tester) async {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: LessonMotionScene(
              scene: TeachingScene.help,
              changed: true,
              description: 'A support team member comes to help Maya.',
            ),
          ),
        ),
      );
      await tester.pump(const Duration(milliseconds: 300));
      await tester.tap(find.byKey(const Key('closure-motion-pause')));
      await tester.pump();
      expect(find.text('Play animation'), findsOneWidget);
      await tester.tap(find.byKey(const Key('closure-motion-replay')));
      await tester.pump();
      expect(find.text('Pause animation'), findsOneWidget);
      await tester.pumpAndSettle();
      expect(tester.hasRunningAnimations, isFalse);
    },
  );

  testWidgets(
    'keyboard can activate workshop buttons and receives explained feedback',
    (tester) async {
      final semantics = tester.ensureSemantics();
      await _pumpWorkshop(tester, 'risk_vs_confidence');
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Cover part of it · explored'),
        findsOneWidget,
      );
      expect(
        find.bySemanticsLabel(RegExp('Reveal the whole poster')),
        findsWidgets,
      );
      semantics.dispose();
    },
  );
}

Future<void> _tap(WidgetTester tester, String key) async {
  final finder = find.byKey(Key(key));
  await tester.ensureVisible(finder);
  await tester.pumpAndSettle();
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

Future<void> _pumpLesson(
  WidgetTester tester,
  LearningCatalogSnapshot snapshot,
  LearningStudioController controller,
  String id, {
  bool enlarged = false,
}) async {
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(useMaterial3: true),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          textScaler: TextScaler.linear(enlarged ? 2 : 1),
          disableAnimations: enlarged,
        ),
        child: child!,
      ),
      home: Scaffold(
        body: ClosureLessonPlayer(
          key: ValueKey(id),
          lesson: snapshot.catalog.lesson(id)!,
          controller: controller,
          onBack: () {},
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

Future<void> _pumpWorkshop(
  WidgetTester tester,
  String id, {
  VoidCallback? onExplored,
}) async {
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(),
      home: Scaffold(
        body: SingleChildScrollView(
          child: LessonWorkshop(lessonId: id, onExplored: onExplored ?? () {}),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

class _Gateway implements LearningStudioGateway {
  _Gateway(this.snapshot);
  final LearningCatalogSnapshot snapshot;
  final List<String> events = [];
  List<LearningActivityProgress> stored = [];
  @override
  Future<LearningCatalogSnapshot> loadCatalog() async => snapshot;
  @override
  Future<LearningProgress> loadProgress() async =>
      LearningProgress(totalXp: 0, activities: stored);
  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) async {
    events.add('$eventKind:${component.componentId}:$selectedAnswerId');
    return LearningProgress(
      totalXp: 0,
      activities: [
        LearningActivityProgress(
          activityId: lesson.lessonId,
          contentVersion: lesson.version,
          status: eventKind == 'lesson_completed' ? 'completed' : 'in_progress',
          lastComponentId: component.componentId,
          earnedPoints: 0,
          availablePoints: 1,
          xpAwarded: eventKind == 'lesson_completed' ? 20 : 0,
        ),
      ],
    );
  }
}
