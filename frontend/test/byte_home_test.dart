import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/home/presentation/byte_home.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/daily_puzzle.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';

class _Offline implements LearningStudioGateway {
  @override
  dynamic noSuchMethod(Invocation invocation) => throw StateError('Unexpected network call');
}

void main() {
  test('Each day has exactly two clues and retries cannot inflate the count', () {
    for (var i = 0; i < puzzles.length; i++) {
      final today = DateTime(2027, 1, 1 + i);
      final round = DailyPuzzle(today: today);
      final clues = round.current.clues;
      expect(clues.where((c) => c.suspicious), hasLength(2));
      round.choose(clues.indexWhere((c) => !c.suspicious));
      expect(round.count, 0);
      final hit = clues.indexWhere((c) => c.suspicious);
      round.choose(hit);
      round.choose(hit);
      expect(round.count, 1);
      round.choose(clues.lastIndexWhere((c) => c.suspicious));
      expect(round.dailyDone, isTrue);
      round.another();
      expect(round.dailyDone, isTrue);
      expect(round.count, 0);
      round.newDay(DateTime(2027, 1, 2 + i));
      expect(round.dailyDone, isFalse);
      expect(round.extra, isFalse);
      round.dispose();
    }
  });

  late LearningStudioController studio;
  late List<String> paths;
  setUp(() {
    paths = [];
    studio = LearningStudioController(_Offline(), () => false, accountsAvailable: false);
  });

  Future<void> show(WidgetTester tester, double width, [double scale = 1]) async {
    tester.view.physicalSize = Size(width, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(MaterialApp(
      theme: ThemeData.dark(),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          disableAnimations: true, textScaler: TextScaler.linear(scale),
        ), child: child!,
      ),
      home: ByteHome(
        studio: studio, onNavigate: paths.add, profile: const SizedBox.square(dimension: 48), accountEnabled: false,
      ),
    ));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
  }

  Future<void> press(WidgetTester tester, String key) async {
    final findKey = find.byKey(Key(key));
    await tester.ensureVisible(findKey);
    await tester.pumpAndSettle();
    await tester.tap(findKey);
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
  }

  testWidgets('Home actions, tips and activity cards work without accounts', (tester) async {
    await show(tester, 1360);
    await press(tester, 'ask-byte');
    expect(find.textContaining('I’m Byte!'), findsOneWidget);
    await press(tester, 'home-check');
    await press(tester, 'home-learn');
    for (final index in [0, 1, 2]) {
      await press(tester, 'explore-$index');
    }
    expect(paths, ['/analyze', '/learn', '/analyze', '/learn', '/learn/games']);
  });

  testWidgets('Hints and the first selection keep every tap target in place', (tester) async {
    await show(tester, 1360);
    final clues = studio.daily.current.clues;
    List<Rect> positions() => [
      for (var i = 0; i < clues.length; i++)
        tester.getRect(find.byKey(Key('clue-$i'))),
    ];
    final initial = positions();
    for (final suspicious in [false, true]) {
      final index = clues.indexWhere((c) => c.suspicious == suspicious);
      studio.daily.choose(index);
      await tester.pumpAndSettle();
      expect(positions(), initial);
    }
  });

  testWidgets('Phone with large text can complete the challenge', (tester) async {
    await show(tester, 320, 2);
    final clues = studio.daily.current.clues;
    await press(tester, 'clue-${clues.indexWhere((c) => c.suspicious)}');
    await press(tester, 'clue-${clues.lastIndexWhere((c) => c.suspicious)}');
    expect(find.text('Both clues spotted!'), findsOneWidget);
    await press(tester, 'daily-bonus');
    expect(find.text('BONUS PRACTICE'), findsOneWidget);
  });

  testWidgets('Continue uses the actual unfinished lesson', (tester) async {
    final data = jsonDecode(File('assets/learning/v2/catalog.v2.snapshot.json').readAsStringSync());
    studio.snapshot = LearningCatalogSnapshot.fromJson((data as Map<String, dynamic>).cast<String, Object?>());
    studio.visit(studio.catalog!.lesson('phishing_basics')!);
    await show(tester, 1024);
    expect(find.text('Continue lesson'), findsOneWidget);
    await press(tester, 'home-learn');
    expect(paths.single, '/learn/lesson/phishing_basics');
  });
}
