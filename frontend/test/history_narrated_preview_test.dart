import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/history_lab/data/narrated_manifest.dart';
import 'package:security_analyzer_v1/history_narrated_preview.dart';
import 'package:video_player_platform_interface/video_player_platform_interface.dart';
import 'history_motion_preview_test.dart' show PreviewVideoPlatform;

Map<String, dynamic> fixture() {
  var line = 0;
  final chapters = List.generate(
    19,
    (i) => {
      'start': i * 13,
      'end': i == 18 ? 251 : (i + 1) * 13,
      'title': 'Chapter ${i + 1}',
      'description': 'Visual context ${i + 1}',
      'narration': List.generate(
        i < 10 ? 3 : 2,
        (_) => 'Approved line ${line++}.',
      ),
    },
  );
  return {
    'schema_version': 'history-narrated-review-1.0.0',
    'film_version': 'iloveyou-narrated-1.0.0',
    'duration_seconds': 251,
    'chapters': chapters,
    'captions': List.generate(
      48,
      (i) => {'start': i * 2, 'end': i * 2 + 1.5, 'text': 'Approved line $i.'},
    ),
  };
}

class NarrationPlatform extends PreviewVideoPlatform {
  final assets = <String>[], volumes = <double>[];
  @override
  Future<int> createWithOptions(VideoCreationOptions options) async {
    expect(options.dataSource.sourceType, DataSourceType.asset);
    assets.add(options.dataSource.asset!);
    if (this.fail) throw StateError('Synthetic decoder failure');
    return assets.length;
  }

  @override
  Stream<VideoEvent> videoEventsFor(int playerId) => Stream.value(
    VideoEvent(
      eventType: VideoEventType.initialized,
      duration: const Duration(seconds: 251),
      size: const Size(1920, 1080),
    ),
  );
  @override
  Future<void> setVolume(int playerId, double volume) async {
    volumes.add(volume);
  }
}

class DeferredNarrationPlatform extends NarrationPlatform {
  final initialized = Completer<void>();
  @override
  Stream<VideoEvent> videoEventsFor(int playerId) async* {
    await initialized.future;
    yield VideoEvent(
      eventType: VideoEventType.initialized,
      duration: const Duration(seconds: 251),
      size: const Size(1920, 1080),
    );
  }
}

Future<void> disposeReview(WidgetTester tester) async {
  await tester.pumpWidget(const SizedBox());
  await tester.pump(const Duration(seconds: 3));
  await tester.pumpAndSettle();
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => VideoPlayerPlatform.instance = NarrationPlatform());
  final m = NarratedManifest.parse(jsonEncode(fixture()));
  testWidgets(
    'leaving during decoder initialization cannot start hidden audio',
    (tester) async {
      final p = DeferredNarrationPlatform();
      VideoPlayerPlatform.instance = p;
      final nav = GlobalKey<NavigatorState>();
      await tester.pumpWidget(
        MaterialApp(
          navigatorKey: nav,
          home: NarratedReviewPage(initialManifest: m),
        ),
      );
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pump();
      expect(p.assets, hasLength(1));
      unawaited(
        nav.currentState!.push(
          MaterialPageRoute<void>(
            builder: (_) => const Scaffold(body: Text('Another page')),
          ),
        ),
      );
      await tester.pumpAndSettle();
      p.initialized.complete();
      await tester.pumpAndSettle();
      expect(p.plays, 0);
      nav.currentState!.pop();
      await tester.pumpAndSettle();
      expect(p.plays, 0);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(p.plays, 1);
      await disposeReview(tester);
    },
  );
  test(
    'bundled manifest keeps exact caption text, chapter order and bounded time',
    () {
      expect(m.chapters.length, 19);
      expect(m.cues.length, 48);
      expect(m.captionAt(0), 'Approved line 0.');
      expect(m.captionAt(1.7), '');
      for (final mutate in <void Function(Map<String, dynamic>)>[
        (d) => d['duration_seconds'] = 252,
        (d) => (d['chapters'] as List).removeLast(),
        (d) => ((d['captions'] as List)[0] as Map)['text'] = 'Invented text.',
        (d) => ((d['captions'] as List)[1] as Map)['start'] = 0,
        (d) => ((d['chapters'] as List)[1] as Map)['start'] = 0,
      ]) {
        final data = fixture();
        mutate(data);
        expect(
          () => NarratedManifest.parse(jsonEncode(data)),
          throwsFormatException,
        );
      }
    },
  );
  testWidgets(
    'explicit play enables sound; mute, replay and background pause work',
    (tester) async {
      final p = VideoPlayerPlatform.instance as NarrationPlatform;
      await tester.pumpWidget(
        MaterialApp(home: NarratedReviewPage(initialManifest: m)),
      );
      await tester.pumpAndSettle();
      expect(p.plays, 0);
      expect(p.assets, isEmpty);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(
        p.assets.single,
        '${NarratedManifest.root}iloveyou-narrated-web.mp4',
      );
      expect(p.volumes.last, 1);
      await tester.tap(find.text('Sound on'));
      await tester.pumpAndSettle();
      expect(p.volumes.last, 0);
      await tester.tap(find.text('Captions off'));
      await tester.pumpAndSettle();
      expect(find.text('Approved line 0.'), findsOneWidget);
      p.position = const Duration(seconds: 50);
      await tester.tap(find.text('Replay'));
      await tester.pumpAndSettle();
      expect(p.position, Duration.zero);
      final pauses = p.pauses;
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.paused);
      await tester.pumpAndSettle();
      expect(p.pauses, greaterThan(pauses));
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
    'OS reduced motion chooses narrated still movie only after Play',
    (tester) async {
      final p = VideoPlayerPlatform.instance as NarrationPlatform;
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
            child: NarratedReviewPage(initialManifest: m),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(p.plays, 0);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(
        p.assets.single,
        '${NarratedManifest.root}iloveyou-narrated-reduced.mp4',
      );
      expect(p.volumes.last, 1);
      expect(tester.takeException(), isNull);
      await disposeReview(tester);
    },
  );
  testWidgets(
    'switching mode stops sound and never auto-plays the replacement',
    (tester) async {
      final p = VideoPlayerPlatform.instance as NarrationPlatform;
      await tester.pumpWidget(
        MaterialApp(home: NarratedReviewPage(initialManifest: m)),
      );
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      final plays = p.plays;
      await tester.ensureVisible(find.text('Reduced motion'));
      await tester.tap(find.text('Reduced motion'));
      await tester.pump(const Duration(seconds: 3));
      await tester.pumpAndSettle();
      expect(p.plays, plays);
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(
        p.assets.last,
        '${NarratedManifest.root}iloveyou-narrated-reduced.mp4',
      );
      await disposeReview(tester);
    },
  );
  testWidgets('failed media retains full transcript and supports retry', (
    tester,
  ) async {
    final p = VideoPlayerPlatform.instance as NarrationPlatform;
    p.fail = true;
    await tester.pumpWidget(
      MaterialApp(home: NarratedReviewPage(initialManifest: m)),
    );
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.text('Play'));
    await tester.tap(find.text('Play'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Video is unavailable.'), findsOneWidget);
    await tester.ensureVisible(
      find.text('Full transcript and visual descriptions'),
    );
    await tester.tap(find.text('Full transcript and visual descriptions'));
    await tester.pumpAndSettle();
    expect(find.text('Approved line 47.'), findsOneWidget);
    p.fail = false;
    await tester.ensureVisible(find.text('Play'));
    await tester.tap(find.text('Play'));
    await tester.pumpAndSettle();
    expect(p.plays, 1);
    await disposeReview(tester);
  });
}
