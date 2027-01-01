import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/case_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_studio_page.dart';

void main() {
  late LearningCatalogSnapshot snapshot;
  late _Gateway gateway;
  late LearningStudioController controller;
  late bool signedIn;
  late List<String> routes;

  setUpAll(() {
    final data = jsonDecode(
      File('assets/learning/v2/catalog.v2.snapshot.json').readAsStringSync(),
    );
    snapshot = LearningCatalogSnapshot.fromJson(
      (data as Map<String, dynamic>).cast<String, Object?>(),
    );
  });

  setUp(() async {
    signedIn = false;
    routes = [];
    gateway = _Gateway(snapshot);
    controller = LearningStudioController(gateway, () => signedIn);
    await controller.load();
  });

  Future<void> start(
    WidgetTester tester, {
    String id = 'phishing_basics',
    bool preview = true,
    bool enabled = false,
    bool classic = false,
    bool studio = false,
    double scale = 1,
  }) async {
    final mode = classic ? '?mode=classic' : preview ? '?mode=case' : '';
    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData.dark(),
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(context).copyWith(
            textScaler: TextScaler.linear(scale),
            disableAnimations: true,
          ),
          child: child!,
        ),
        home: Scaffold(
          body: LearningStudioPage(
            controller: controller,
            byteLessonsEnabled: enabled,
            initialLocation: studio ? '/learn$mode' : '/learn/lesson/$id$mode',
            onNavigate: routes.add,
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
  }

  Future<void> solve(WidgetTester tester, List<String> ids) async {
    for (final id in ids) {
      await _tap(tester, 'case-choice-$id');
      await _tap(tester, 'case-next');
      expect(tester.takeException(), isNull);
    }
  }

  testWidgets('default route stays on the original lesson', (tester) async {
    await start(tester, preview: false);
    expect(find.byKey(const Key('case-lesson')), findsNothing);
    expect(find.byKey(const Key('closure-next')), findsOneWidget);
  });

  testWidgets('Byte is on the regular Learn and lesson URLs when enabled', (
    tester,
  ) async {
    await start(tester, preview: false, enabled: true, studio: true);
    expect(find.text('Byte’s Learning Studio'), findsOneWidget);
    await _tap(tester, 'case-studio-primary');
    expect(routes.last, '/learn/lesson/phishing_basics');
    await start(tester, preview: false, enabled: true);
    expect(find.text('Byte'), findsOneWidget);
    expect(find.text('Pixel Park Rewards'), findsOneWidget);
    await tester.tap(find.byTooltip('Back to Learning Studio'));
    expect(routes.last, '/learn');
    await start(tester, preview: false, enabled: true, classic: true);
    expect(find.byKey(const Key('closure-next')), findsOneWidget);
    expect(find.byKey(const Key('case-lesson')), findsNothing);
  });

  testWidgets('studio opens a case and resumes its current step', (tester) async {
    await start(tester, studio: true);
    expect(find.text('Start learning'), findsOneWidget);
    expect(find.text('Continue lesson'), findsNothing);
    await _tap(tester, 'case-studio-primary');
    expect(routes.last, '/learn/lesson/phishing_basics?mode=case');
    await start(tester);
    await solve(tester, ['c']);
    await start(tester, studio: true);
    expect(find.text('Continue lesson'), findsOneWidget);
    await start(tester);
    expect(find.text('How can Maya check the prize?'), findsOneWidget);
    await solve(tester, ['b', 'a', 'service']);
    await start(tester, studio: true);
    expect(find.text('Start next lesson'), findsOneWidget);
    expect(controller.casePositions, isEmpty);
    await _tap(tester, 'case-studio-primary');
    expect(routes.last, '/learn/lesson/social_engineering_basics?mode=case');
    expect(gateway.events, isEmpty);
  });

  testWidgets('all lessons done offers practice', (tester) async {
    controller.completedLessonIds.addAll(
      snapshot.catalog.lessons.map((lesson) => lesson.lessonId),
    );
    await start(tester, studio: true);
    expect(find.text('Practice with a game'), findsOneWidget);
    await _tap(tester, 'case-studio-primary');
    expect(routes.last, '/learn/games');
  });

  testWidgets('practice stays local and skips empty completion states', (
    tester,
  ) async {
    await start(tester);
    await _tap(tester, 'case-choice-b');
    expect(find.textContaining('coins are the bait'), findsOneWidget);
    expect(find.byKey(const Key('case-next')), findsNothing);
    await solve(tester, ['c', 'b', 'a']);
    expect(controller.answers, isEmpty);
    await solve(tester, ['service']);
    expect(controller.completedLessonIds, contains('phishing_basics'));
    expect(gateway.events, isEmpty);
    expect(find.textContaining('20 XP'), findsNothing);
    await _tap(tester, 'case-forward');
    expect(routes, ['/learn/lesson/social_engineering_basics?mode=case']);
  });

  testWidgets('one graded attempt, fresh practice after a miss, no repeat XP', (
    tester,
  ) async {
    signedIn = true;
    controller.accountStateChanged();
    await start(tester);
    await solve(tester, ['c', 'b', 'a']);
    expect(gateway.events, isEmpty);
    await _tap(tester, 'case-choice-reply');
    expect(find.byKey(const Key('case-next')), findsNothing);
    expect(controller.completedLessonIds, isEmpty);
    await solve(tester, ['service']);
    expect(find.text('Where would you check your seats?'), findsOneWidget);
    await _tap(tester, 'case-choice-a');
    expect(find.byKey(const Key('case-next')), findsNothing);
    expect(controller.completedLessonIds, isEmpty);
    await solve(tester, ['c']);
    expect(gateway.events, [
      'lesson_interaction_answered:phishing_basics_check:reply',
      'lesson_completed:phishing_basics_summary:null',
    ]);
    await _tap(tester, 'case-replay');
    await solve(tester, ['c', 'b', 'a', 'service']);
    expect(find.text('Practice complete'), findsOneWidget);
    expect(gateway.events, hasLength(2));
  });

  testWidgets('changing the account resets local steps', (tester) async {
    await start(tester);
    await solve(tester, ['c']);
    expect(find.text('How can Maya check the prize?'), findsOneWidget);
    signedIn = true;
    controller.accountStateChanged();
    await tester.pumpAndSettle();
    expect(find.textContaining('Tap the line'), findsOneWidget);
    expect(gateway.events, isEmpty);
  });

  testWidgets('pressure case fits narrow screens with enlarged copy', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(640, 1800);
    tester.view.devicePixelRatio = 2;
    addTearDown(tester.view.reset);
    await start(tester, id: 'social_engineering_basics', scale: 2);
    await solve(tester, ['b']);
    expect(
      find.text('Is it safe to reply now that the deadline is gone?'),
      findsOneWidget,
    );
    expect(find.text('No. It still asks for your password.'), findsOneWidget);
    await _tap(tester, 'case-choice-b');
    expect(find.byKey(const Key('case-next')), findsNothing);
    await solve(tester, ['a', 'b']);
    await _tap(tester, 'case-choice-buy');
    expect(find.byKey(const Key('case-next')), findsNothing);
    await solve(tester, ['verify', 'a']);
    expect(controller.completedLessonIds, contains('social_engineering_basics'));
    expect(gateway.events, isEmpty);
  });
  testWidgets('Three chapters expose 24 lessons and all three cases', (tester) async {
    tester.view.physicalSize = const Size(1360, 940);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await start(tester, studio: true, enabled: true, preview: false);
    await _tap(tester, 'edit-goal');
    await _tap(tester, 'daily-goal-3');
    expect(controller.goal, 3);
    int count = 0;
    for (final chapter in snapshot.catalog.paths) {
      await _tap(tester, 'chapter-${chapter.wireId}');
      for (final id in chapter.lessonIds) {
        expect(find.byKey(Key('case-node-$id')), findsOneWidget);
        count++;
      }
      await _tap(tester, 'trail-byte');
      expect(find.text(snapshot.catalog.lesson(chapter.lessonIds.first)!.summary), findsOneWidget);
      await _tap(tester, 'chapter-challenge');
      final i = chapter.pathId.index;
      const picks = [[1,2],[0,2],[0,1]];
      const responses = [[2,1],[0,2],[1,0]];
      final firstChoice = find.byKey(const Key('evidence-0'));
      final bounds = tester.getRect(firstChoice);
      await _tap(tester, 'evidence-${[0,1,2][i]}');
      expect(tester.getRect(firstChoice), bounds);
      expect(find.byKey(const Key('challenge-next')),findsNothing);
      for (final n in picks[i]) {
        await _tap(tester, 'evidence-$n');
      }
      expect(tester.getRect(firstChoice), bounds);
      await _tap(tester, 'challenge-next');
      await _tap(tester, 'action-${responses[i][1]}');
      expect(controller.checkpoints, isNot(contains(chapter.pathId)));
      for (final n in responses[i]) {
        await _tap(tester, 'action-$n');
      }
      expect(find.text('Case closed!'),findsOneWidget);
      expect(controller.checkpoints,contains(chapter.pathId));
      await _tap(tester, 'challenge-next');
      expect(tester.takeException(),isNull);
    }
    expect(count,24);
    expect(controller.goalCount,3);
    expect(controller.completedLessonIds,isEmpty);
    expect(gateway.events,isEmpty);
  });

  testWidgets('Compact chapter chooser and goal work with large text', (tester) async {
    tester.view.physicalSize = const Size(320, 780);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await start(tester, studio: true, scale: 2);
    expect(tester.takeException(),isNull);
    await _tap(tester, 'pick-chapter');
    await _tap(tester, 'chapter-advanced');
    expect(find.byKey(const Key('case-node-domain_structure')),findsOneWidget);
    await _tap(tester, 'edit-goal');
    await _tap(tester, 'daily-goal-1');
    expect(controller.goal, 1);
    expect(tester.takeException(), isNull);
    await _tap(tester,'case-studio-primary');
    expect(routes.last, '/learn/lesson/domain_structure');
  });

  test('Only unique activities count toward the goal and sign-out clears it', () async {
    final one = snapshot.catalog.lessons[0];
    final two = snapshot.catalog.lessons[1];
    controller.visit(one);
    controller.visit(two);
    controller.visit(one);
    expect(controller.continueLesson(),one);
    controller.rememberPage(one,1);
    expect(controller.lessonPages[one.lessonId],1);
    await controller.complete(one);
    expect(controller.continueLesson(),two);
    expect(controller.lessonPages,isEmpty);
    controller.solveCheckpoint(one.pathId);
    controller.solveCheckpoint(one.pathId);
    expect(controller.goalCount,2);
    controller.refreshDay(DateTime.now().add(const Duration(days: 1)));
    expect(controller.goalCount,0);
    expect(controller.checkpoints,contains(one.pathId));
    signedIn = true;
    controller.accountStateChanged();
    expect(controller.checkpoints,isEmpty);
  });
  test('Every Foundations check has feedback for its incorrect answers', () {
    for (final id in snapshot.catalog.paths.first.lessonIds) {
      final plan = casePlans[id]!;
      final check = snapshot.catalog.lesson(id)!.components.singleWhere(
        (part) => part.kind == LearningComponentKind.knowledgeCheck,
      );
      final choices = plan.check(check).choices;
      expect(
        plan.hints.keys,
        unorderedEquals(choices.where((choice) => choice.id != check.correctAnswerId).map((c) => c.id)),
        reason: id,
      );
    }
  });

  // Exercise the actual catalog and the same transition keys as the guest app.
  const exercises = {
    'risk_vs_confidence': [
      'reveal-1 reveal-0', 'call', 'meter-0-1 meter-1-0 check', '>separate',
    ],
    'safe_verification':[
      'link exit parcel orders',
      'left-0 right-1 left-1 right-2 left-2 right-0', '>saved', '>saved',
    ],
    'password_account_security':[
      'test key-1 key-2 key-0 retest',
      'order-0 order-2 order-1 order-0', '>unique', '>email',
    ],
    'mfa_basics':[
      'left-2 right-0 left-1 right-2 left-0 right-1',
      'deny approve approve deny', '>private', '>deny',
    ],
    'personal_information_safety':[
      'hide-0 preview hide-0 hide-1 hide-2 preview',
      'submit inspect continue form directory forward report', '>name', '>known',
    ],
  };

  Future<void> play(WidgetTester tester, List<String> steps) async {
    for (final step in steps) {
      for (final action in step.split(' ')) {
        await _tap(tester,action.startsWith('>') ?
          'case-choice-${action.substring(1)}' : 'lab-$action');
        expect(tester.takeException(),isNull,reason:action);
      }
      await _tap(tester,'case-next');
      expect(tester.takeException(),isNull,reason:step);
    }
  }

  for (final entry in exercises.entries) {
    testWidgets('Complete ${entry.key} without sending practice events', (tester) async {
      tester.view.physicalSize = const Size(1320,870);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      await start(tester,id:entry.key,enabled:true,preview:false);
      await _tap(tester,'guide-open');
      await _tap(tester,'guide-return');
      await play(tester,entry.value);
      expect(controller.completedLessonIds,contains(entry.key));
      expect(controller.practiceDrafts,isEmpty);
      expect(gateway.events,isEmpty);
      expect(controller.goalCount,1);
    });
  }

  testWidgets('Delivery can be checked without interacting with the link', (tester) async {
    await start(tester,id:'safe_verification');
    await _tap(tester,'lab-exit');
    await _tap(tester,'lab-parcel');
    await _tap(tester,'lab-orders');
    expect(find.text('Arriving today · No payment due'),findsOneWidget);
    expect(controller.goalCount,0);
    await _tap(tester,'case-next');
    expect(find.text('0 of 3 matched'),findsOneWidget);
  });

  testWidgets('Match in progress survives leaving the lesson and guide', (tester) async {
    const id = 'mfa_basics';
    await start(tester,id:id);
    await _tap(tester,'lab-left-0');
    await _tap(tester,'lab-right-1');
    await _tap(tester,'lab-left-2');
    await start(tester,studio:true);
    await _tap(tester,'case-studio-primary');
    expect(routes.last,'/learn/lesson/mfa_basics?mode=case');
    await start(tester,id:id);
    expect(find.text('1 of 3 matched'),findsOneWidget);
    await _tap(tester,'guide-open');
    await _tap(tester,'guide-return');
    await _tap(tester,'lab-right-0');
    expect(find.text('2 of 3 matched'),findsOneWidget);
    await _tap(tester,'lab-left-1');
    await _tap(tester,'lab-right-2');
    await start(tester,studio:true);
    await start(tester,id:id);
    await _tap(tester,'case-next');
    expect(find.byKey(const Key('lab-approve')),findsOneWidget);
  });

  testWidgets('Finish the chapter with a review and the school investigation', (tester) async {
    const id='personal_information_safety';
    controller.completedLessonIds.addAll(snapshot.catalog.paths.first.lessonIds.where((v)=>v!=id));
    await start(tester,id:id);
    await play(tester,exercises[id]!.take(3).toList());
    await _tap(tester,'case-choice-form');
    expect(controller.goalCount,0);
    await solve(tester,['known','ask']);
    expect(find.text('Try the chapter challenge'),findsOneWidget);
    await _tap(tester,'case-forward');
    for(final k in ['evidence-1','evidence-2','challenge-next','action-2','action-1','challenge-next']) {
      await _tap(tester,k);
    }
    expect(controller.goalCount,2);
    expect(routes.last,'/learn?mode=case');
  });

  testWidgets('Small phone with large text supports field edits and password recovery', (tester) async {
    tester.view.physicalSize = const Size(320,830);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    for (final id in ['password_account_security','personal_information_safety']) {
      await start(tester,id:id,scale:1.5);
      expect(tester.takeException(),isNull);
      await play(tester,exercises[id]!);
      expect(controller.completedLessonIds,contains(id));
    }
  });
}

Future<void> _tap(WidgetTester tester, String key) async {
  final finder = find.byKey(Key(key));
  expect(finder,findsOneWidget,reason:'Expected $key in ${tester.widgetList<Text>(find.byType(Text)).map((w)=>w.data).join(" / ")}');
  await tester.ensureVisible(finder);
  await tester.pumpAndSettle();
  await tester.tap(finder);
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
