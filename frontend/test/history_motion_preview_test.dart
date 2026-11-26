import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/history_lab/data/spike_manifest.dart';
import 'package:security_analyzer_v1/features/history_lab/presentation/history_motion_preview_page.dart';
import 'package:security_analyzer_v1/history_motion_preview.dart';
import 'package:video_player_platform_interface/video_player_platform_interface.dart';

class PreviewVideoPlatform extends VideoPlayerPlatform {
  var plays = 0;
  var pauses = 0;
  var disposed = 0;
  var fail = false;
  Duration position = Duration.zero;

  @override
  Future<void> init() async {}
  @override
  Future<int> createWithOptions(VideoCreationOptions options) async {
    expect(options.dataSource.sourceType, DataSourceType.asset);
    expect(options.dataSource.asset, SpikeManifest.videoAsset);
    if (fail) throw StateError('Synthetic decoder failure');
    return 1;
  }

  @override
  Stream<VideoEvent> videoEventsFor(int playerId) => Stream.value(
    VideoEvent(
      eventType: VideoEventType.initialized,
      duration: const Duration(seconds: 24),
      size: const Size(1920, 1080),
    ),
  );
  @override
  Future<void> play(int playerId) async {
    plays++;
  }

  @override
  Future<void> pause(int playerId) async {
    pauses++;
  }

  @override
  Future<void> dispose(int playerId) async {
    disposed++;
  }

  @override
  Future<void> setLooping(int playerId, bool looping) async {}
  @override
  Future<void> setVolume(int playerId, double volume) async {
    expect(volume, inInclusiveRange(0, 1));
  }

  @override
  Future<void> setPlaybackSpeed(int playerId, double speed) async {}
  @override
  Future<void> seekTo(int playerId, Duration position) async {
    this.position = position;
  }

  @override
  Future<Duration> getPosition(int playerId) async => position;
  @override
  Widget buildViewWithOptions(VideoViewOptions options) => const SizedBox();
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    VideoPlayerPlatform.instance = PreviewVideoPlatform();
    rootBundle.evict('${SpikeManifest.assetRoot}manifest.json');
  });

  testWidgets(
    'play, pause, replay, background pause and disposal control one local decoder',
    (tester) async {
      final platform = VideoPlayerPlatform.instance as PreviewVideoPlatform;
      await tester.pumpWidget(const HistoryMotionPreviewApp());
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(platform.plays, 1);
      expect(find.text('Pause'), findsOneWidget);
      platform.position = const Duration(seconds: 12);
      await tester.pump(const Duration(milliseconds: 200));
      await tester.pump();
      expect(find.text('The emails kept coming.'), findsOneWidget);
      await tester.ensureVisible(find.text('Pause'));
      await tester.tap(find.text('Pause'));
      await tester.pumpAndSettle();
      expect(find.text('Play'), findsOneWidget);
      await tester.ensureVisible(find.text('Replay'));
      await tester.tap(find.text('Replay'));
      await tester.pumpAndSettle();
      expect(platform.position, Duration.zero);
      expect(platform.plays, 2);
      final before = platform.pauses;
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.paused);
      await tester.pumpAndSettle();
      expect(platform.pauses, greaterThan(before));
      tester.binding.handleAppLifecycleStateChanged(AppLifecycleState.resumed);
      await tester.pump();
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 20)),
      );
      expect(platform.disposed, 1);
    },
  );

  testWidgets(
    'decoder failure is safe, retryable and leaves the transcript available',
    (tester) async {
      final platform = VideoPlayerPlatform.instance as PreviewVideoPlatform;
      platform.fail = true;
      await tester.pumpWidget(const HistoryMotionPreviewApp());
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.text('Play'));
      await tester.tap(find.text('Play'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Video playback is unavailable.'),
        findsOneWidget,
      );
      expect(find.text('Read the transcript'), findsOneWidget);
      platform.fail = false;
      await tester.ensureVisible(find.text('Retry video'));
      await tester.tap(find.text('Retry video'));
      await tester.pumpAndSettle();
      expect(platform.plays, 1);
      expect(tester.takeException(), isNull);
      await tester.pumpWidget(const SizedBox());
      await tester.pump(const Duration(seconds: 3));
      await tester.pumpAndSettle();
    },
  );

  test(
    'packaged captions are contiguous and follow exact boundary times',
    () async {
      final manifest = SpikeManifest.parse(
        File('${SpikeManifest.assetRoot}manifest.json').readAsStringSync(),
      );
      expect(manifest.cues, hasLength(6));
      expect(manifest.cueAt(3499), 0);
      expect(manifest.cueAt(3500), 1);
      expect(manifest.cueAt(7000), 2);
      expect(manifest.cueAt(11000), 3);
      expect(manifest.cueAt(15500), 4);
      expect(manifest.cueAt(19500), 5);
      expect(manifest.cueAt(24000), 5);
      expect(manifest.cues[1].description, contains('An attachment is a file'));
      expect(manifest.cues[3].description, contains('not exact places'));
    },
  );

  test(
    'rejects unsupported version, missing cues, gaps and non-local stills',
    () async {
      final source = File(
        '${SpikeManifest.assetRoot}manifest.json',
      ).readAsStringSync();
      for (final mutation in <void Function(Map<String, dynamic>)>[
        (data) => data['schema_version'] = 'unexpected',
        (data) => data['duration_ms'] = 99999,
        (data) => (data['cues'] as List<dynamic>).removeLast(),
        (data) =>
            ((data['cues'] as List<dynamic>)[0]
                    as Map<String, dynamic>)['start_ms'] =
                1,
        (data) =>
            ((data['cues'] as List<dynamic>)[0]
                    as Map<String, dynamic>)['still'] =
                '../../secret.jpg',
        (data) =>
            ((data['cues'] as List<dynamic>)[0]
                    as Map<String, dynamic>)['caption'] =
                '',
      ]) {
        final data = jsonDecode(source) as Map<String, dynamic>;
        mutation(data);
        expect(
          () => SpikeManifest.parse(jsonEncode(data)),
          throwsFormatException,
        );
      }
    },
  );

  testWidgets(
    'no autoplay; play, replay and accessible transcript are available',
    (tester) async {
      final semantics = tester.ensureSemantics();
      await tester.pumpWidget(const HistoryMotionPreviewApp());
      await tester.pumpAndSettle();
      expect(find.text('Play'), findsOneWidget);
      expect(find.text('Pause'), findsNothing);
      expect(find.text('Replay'), findsOneWidget);
      expect(
        find.bySemanticsLabel(RegExp('Historical reconstruction:')),
        findsOneWidget,
      );
      await tester.ensureVisible(find.text('Read the transcript'));
      await tester.tap(find.text('Read the transcript'));
      await tester.pumpAndSettle();
      expect(
        find.textContaining('Getting the email did not infect'),
        findsOneWidget,
      );
      semantics.dispose();
    },
  );

  testWidgets(
    'system reduced motion uses six manually selected stills at large text and narrow width',
    (tester) async {
      await tester.binding.setSurfaceSize(const Size(320, 900));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      await tester.pumpWidget(
        MaterialApp(
          home: MediaQuery(
            data: const MediaQueryData(
              size: Size(320, 900),
              disableAnimations: true,
              textScaler: TextScaler.linear(2),
            ),
            child: const HistoryMotionPreviewPage(),
          ),
        ),
      );
      await tester.pumpAndSettle();
      expect(find.text('Play'), findsNothing);
      expect(find.text('Frame 1 of 6'), findsOneWidget);
      for (var i = 2; i <= 6; i++) {
        await tester.ensureVisible(find.text('Next frame'));
        await tester.tap(find.text('Next frame'));
        await tester.pumpAndSettle();
        expect(find.text('Frame $i of 6'), findsOneWidget);
        expect(tester.takeException(), isNull);
      }
      expect(
        tester
            .widget<FilledButton>(
              find.ancestor(
                of: find.text('Next frame'),
                matching: find.byType(FilledButton),
              ),
            )
            .onPressed,
        isNull,
      );
      await tester.ensureVisible(find.text('Previous frame'));
      await tester.tap(find.text('Previous frame'));
      await tester.pumpAndSettle();
      expect(find.text('Frame 5 of 6'), findsOneWidget);
    },
  );
}
