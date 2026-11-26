import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/design_system/design_tokens.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/closure/lesson_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/lesson_heading.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/prototype_lesson_player.dart';

void main() {
  test('beginner guidance does not assume the learner is a child', () {
    for (final plan in closureLessonPlans.values) {
      final words = [
        plan.invitation,
        plan.habit,
        plan.checkWords,
        for (final chapter in plan.chapters) ...[
          chapter.title,
          ...chapter.paragraphs,
        ],
      ].join(' ').toLowerCase();
      for (final assumption in [
        'trusted adult',
        'ask an adult',
        'an adult should',
        'adult who',
        'adults face',
        'adults who',
        'a child',
        'ask a parent',
        'adult’s plan',
        'adult’s help',
        'you are not in trouble',
      ]) {
        expect(words, isNot(contains(assumption)), reason: plan.id);
      }
    }
  });

  test('recovery guidance covers personal and managed devices without blame', () {
    final plan = closureLessonPlans['incident_response_basics']!;
    final words = plan.chapters
        .expand((chapter) => chapter.paragraphs)
        .join(' ');
    expect(words, contains('school or work device'));
    expect(words, contains('For a personal device'));
    expect(words, contains('not a number from the suspicious message'));
    expect(words, contains('use the real app or website to change it'));
    expect(words, contains('contact your bank or payment service promptly'));
    expect(words, contains('Opening a link alone does not prove'));
    expect(words, contains('Do not open more files to test them'));
    expect(plan.habit, contains('contact the right support team'));
    // Preserve the concrete school story, without assuming the learner is Maya.
    expect(words, contains('Maya opens a downloaded file on a school laptop'));
  });

  test('lesson ink stays readable on cream and blue surfaces', () {
    for (final background in [AppColors.paper, AppColors.action]) {
      for (final ink in [AppColors.canvas, AppColors.surfaceRaised]) {
        final contrast =
            (background.computeLuminance() + 0.05) /
            (ink.computeLuminance() + 0.05);
        expect(contrast, greaterThanOrEqualTo(4.5));
      }
    }
  });

  test(
    'lesson explanations teach the analogy without explaining away the art',
    () {
      final words = closureLessonPlans.values
          .expand((plan) => plan.chapters)
          .expand((chapter) => chapter.paragraphs)
          .join(' ')
          .toLowerCase();
      for (final unnecessary in [
        'real websites do not have bookshelves',
        'real passwords are not metal keys',
        'this is an analogy, not a real',
        'a file is a saved',
      ]) {
        expect(words, isNot(contains(unnecessary)));
      }
      // Keep the technical lesson: removing filler must not remove the concept.
      expect(words, contains('registered domain'));
      expect(words, contains('host'));
      expect(words, contains('password'));
    },
  );

  testWidgets(
    'lesson heading wraps at 320px, 200% text and supports keyboard back',
    (tester) async {
      tester.view.physicalSize = const Size(320, 1100);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      var returned = false;
      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(useMaterial3: true),
          builder: (context, child) => MediaQuery(
            data: MediaQuery.of(context).copyWith(
              textScaler: const TextScaler.linear(2),
              disableAnimations: true,
            ),
            child: child!,
          ),
          home: Scaffold(
            body: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                LessonHeading(
                  title: 'Passwords and account security',
                  subtitle:
                      'Keep one stolen password from opening every account.',
                  progress: const Text('Step 1 of 6 · 6 min'),
                  onBack: () => returned = true,
                ),
              ],
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
      final surface = tester.widget<Container>(
        find.byKey(const Key('lesson-paper-heading')),
      );
      expect((surface.decoration! as BoxDecoration).color, AppColors.paper);
      final title = tester.widget<Text>(
        find.text('Passwords and account security'),
      );
      expect(title.maxLines, isNull);
      expect(title.style!.color, AppColors.canvas);
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.sendKeyEvent(LogicalKeyboardKey.enter);
      await tester.pump();
      expect(returned, isTrue);
    },
  );

  testWidgets(
    'pilot introduction has readable ink and still gates the activity',
    (tester) async {
      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(useMaterial3: true),
          home: const Scaffold(
            body: SingleChildScrollView(
              child: SocialEngineeringPrototype(
                onFinished: null,
                completed: false,
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      final idea = tester.widget<Text>(
        find.textContaining('Social engineering is when'),
      );
      expect(idea.style!.color, AppColors.surfaceRaised);
      expect(find.byKey(const Key('social-pressure-clue')), findsNothing);
      await tester.ensureVisible(find.byKey(const Key('primer-start-social')));
      await tester.tap(find.byKey(const Key('primer-start-social')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('social-pressure-clue')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
