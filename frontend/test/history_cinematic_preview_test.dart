import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/history_lab/data/cinematic_review_manifest.dart';
import 'package:security_analyzer_v1/history_cinematic_preview.dart';
import 'package:video_player_platform_interface/video_player_platform_interface.dart';
import 'history_motion_preview_test.dart' show PreviewVideoPlatform;

Map<String, dynamic> fixture() => {
  'schema_version': 'history-cinematic-review-1.0.0',
  'duration_seconds': 252,
  'chapters': List.generate(
    19,
    (i) => {
      'start': i * 13,
      'end': i == 18 ? 252 : (i + 1) * 13,
      'title': 'Scene ${i + 1}',
      'description': 'Historical visual description ${i + 1}.',
      'still_file': 'still-${(i + 1).toString().padLeft(2, '0')}.jpg',
      'beats': List.generate(
        i < 5 ? 3 : 2,
        (j) => {'text': 'Approved scene ${i + 1} beat ${j + 1}.'},
      ),
    },
  ),
};

class CinematicPlatform extends PreviewVideoPlatform {
  @override
  Future<int> createWithOptions(VideoCreationOptions options) async {
    expect(options.dataSource.sourceType, DataSourceType.network);
    expect(
      options.dataSource.uri,
      'http://127.0.0.1:7386/iloveyou-cinematic-web.mp4',
    );
    if (this.fail) throw StateError('Synthetic decoder failure');
    return 1;
  }

  @override
  Stream<VideoEvent> videoEventsFor(int playerId) => Stream.value(
    VideoEvent(
      eventType: VideoEventType.initialized,
      duration: const Duration(seconds: 252),
      size: const Size(1920, 1080),
    ),
  );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => VideoPlayerPlatform.instance = CinematicPlatform());
  test(
    'full film manifest boundaries, exact text count, and local-only media',
    () {
      final m = CinematicReviewManifest.parse(jsonEncode(fixture()));
      expect(m.chapters.length, 19);
      expect(m.chapterAt(0), 0);
      expect(m.chapterAt(13), 1);
      expect(m.chapterAt(252), 18);
      expect(m.chapters.fold<int>(0, (sum, c) => sum + c.copy.length), 43);
      for (final name in [
        '../secret.json',
        'https://example.com/movie.mp4',
        'film.mp4?x=y',
        'still-01.jpg#x',
      ]) {
        expect(
          () => CinematicReviewManifest.resource(name),
          throwsFormatException,
        );
      }
    },
  );
  test('reject missing chapters, missing copy, path escapes and time gaps', () {
    for (final mutate in <void Function(Map<String, dynamic>)>[
      (m) => m['duration_seconds'] = 24,
      (m) => (m['chapters'] as List).removeLast(),
      (m) =>
          ((m['chapters'] as List<dynamic>)[0]
                  as Map<String, dynamic>)['start'] =
              1,
      (m) =>
          ((m['chapters'] as List<dynamic>)[0]
                  as Map<String, dynamic>)['still_file'] =
              '../other.jpg',
      (m) =>
          ((m['chapters'] as List<dynamic>)[0]
                  as Map<String, dynamic>)['beats'] =
              <dynamic>[],
    ]) {
      final data = fixture();
      mutate(data);
      expect(
        () => CinematicReviewManifest.parse(jsonEncode(data)),
        throwsFormatException,
      );
    }
  });
  testWidgets(
    'no autoplay; actual controller play pause replay lifecycle disposal',
    (tester) async {
      final p = VideoPlayerPlatform.instance as CinematicPlatform;
      await tester.pumpWidget(
        MaterialApp(
          home: CinematicReviewPage(
            initialManifest: CinematicReviewManifest.parse(
              jsonEncode(fixture()),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(p.plays, 0);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(p.plays, 1);
      await tester.tap(find.text('Pause'));
      await tester.pumpAndSettle();
      expect(p.pauses, greaterThan(0));
      p.position = const Duration(seconds: 120);
      await tester.tap(find.text('Replay'));
      await tester.pumpAndSettle();
      expect(p.position, Duration.zero);
      final count = p.pauses;
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.paused);
      await tester.pumpAndSettle();
      expect(p.pauses, greaterThan(count));
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 20)),
      );
      expect(p.disposed, 1);
    },
  );
  testWidgets(
    'reduced motion has complete text with 200 percent scaling and no overflow',
    (tester) async {
      await tester.binding.setSurfaceSize(const Size(390, 900));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      await tester.pumpWidget(
        MaterialApp(
          home: MediaQuery(
            data: const MediaQueryData(
              size: Size(390, 900),
              disableAnimations: true,
              textScaler: TextScaler.linear(2),
            ),
            child: CinematicReviewPage(
              initialManifest: CinematicReviewManifest.parse(
                jsonEncode(fixture()),
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Play'), findsNothing);
      expect(find.text('Approved scene 1 beat 3.'), findsOneWidget);
      for (var i = 2; i <= 19; i++) {
        await tester.ensureVisible(find.text('Next scene'));
        await tester.tap(find.text('Next scene'));
        await tester.pumpAndSettle();
        expect(find.text('$i of 19'), findsOneWidget);
        expect(tester.takeException(), isNull);
      }
      expect((VideoPlayerPlatform.instance as CinematicPlatform).plays, 0);
    },
  );
  testWidgets('decoder failure leaves transcript and retry available', (
    tester,
  ) async {
    final p = VideoPlayerPlatform.instance as CinematicPlatform;
    p.fail = true;
    await tester.pumpWidget(
      MaterialApp(
        home: CinematicReviewPage(
          initialManifest: CinematicReviewManifest.parse(jsonEncode(fixture())),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Play'));
    await tester.tap(find.text('Play'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Video is unavailable.'), findsOneWidget);
    expect(
      find.text('Full transcript and visual descriptions'),
      findsOneWidget,
    );
    p.fail = false;
    await tester.tap(find.text('Play'));
    await tester.pumpAndSettle();
    expect(p.plays, 1);
    await tester.pumpWidget(const SizedBox());
    await tester.pump(const Duration(seconds: 3));
    await tester.pumpAndSettle();
  });
}
