import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/standard_lesson_visual_story.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late LearningCatalog catalog;

  setUpAll(() {
    final decoded =
        jsonDecode(
              File(
                'assets/learning/v2/catalog.v2.snapshot.json',
              ).readAsStringSync(),
            )
            as Map<String, dynamic>;
    catalog = LearningCatalogSnapshot.fromJson(
      decoded.cast<String, Object?>(),
    ).catalog;
  });

  test('all twenty-one non-anchor lessons have an authored visual story', () {
    const anchors = {
      'social_engineering_basics',
      'suspicious_urls',
      'supply_chain_risk',
    };
    final standardLessons = catalog.lessons
        .where((lesson) => !anchors.contains(lesson.lessonId))
        .toList();

    expect(standardLessons, hasLength(21));
    for (final lesson in standardLessons) {
      expect(
        StandardLessonVisualStory.supports(lesson.lessonId),
        isTrue,
        reason: lesson.lessonId,
      );
    }
    for (final anchor in anchors) {
      expect(StandardLessonVisualStory.supports(anchor), isFalse);
    }
  });

  testWidgets(
    'visual lesson is accessible at 320px, 200 percent, and reduced motion',
    (tester) async {
      tester.view.physicalSize = const Size(640, 1800);
      tester.view.devicePixelRatio = 2;
      addTearDown(tester.view.reset);
      var completed = 0;
      final lesson = catalog.lesson('phishing_basics')!;

      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(),
          builder: (context, child) => MediaQuery(
            data: MediaQuery.of(context).copyWith(
              textScaler: const TextScaler.linear(2),
              disableAnimations: true,
            ),
            child: child!,
          ),
          home: Scaffold(
            body: SingleChildScrollView(
              child: StandardLessonVisualStory(
                lesson: lesson,
                onCompleted: () => completed += 1,
              ),
            ),
          ),
        ),
      );
      await tester.pump();

      expect(
        find.byKey(const Key('lesson-visual-phishing_basics')),
        findsOneWidget,
      );
      for (var index = 0; index < 3; index++) {
        final beat = find.byKey(Key('lesson-visual-beat-$index'));
        await tester.scrollUntilVisible(
          beat,
          240,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.tap(beat);
        await tester.pump();
      }
      expect(completed, 1);
      expect(find.textContaining('believable story'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
