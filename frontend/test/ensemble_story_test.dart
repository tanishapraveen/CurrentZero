import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/decision_story_preview.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/detailed_decision_story.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/ensemble_motion.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/ensemble_painter.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/ensemble_scripts.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/motion_study/walk_phone_motion.dart';

void main() {
  final snapshot = LearningGameCatalogSnapshot.fromJson(
    jsonDecode(
          File('assets/learning/v2/games.v1.snapshot.json').readAsStringSync(),
        )
        as Map<String, dynamic>,
  );
  final game = snapshot.catalog.game('what_would_you_do')!;
  final stories = game.challenges.where(
    (s) => ensembleScripts.containsKey(s.id),
  );

  test(
    'seven distinct casts/settings bind every governed choice and ending',
    () {
      expect(stories, hasLength(7));
      expect(ensembleScripts.containsKey('wwyd_bank'), isFalse);
      expect(ensembleScripts.values.map((s) => s.name).toSet(), hasLength(7));
      expect(ensembleScripts.values.map((s) => s.place).toSet(), hasLength(7));
      expect(
        ensembleScripts.values.map((s) => s.appearance.skin).toSet(),
        hasLength(7),
      );
      expect(
        ensembleScripts.values.map((s) => s.appearance.shirt).toSet(),
        hasLength(7),
      );
      for (final story in stories) {
        final script = ensembleScripts[story.id]!;
        expect(script.beats.keys.toSet(), {
          ...story.options.map((o) => o.id),
          ...story.decisionBranches.expand((b) => b.outcomes.map((o) => o.id)),
        });
        expect(script.opening.body.length, greaterThan(50));
        for (final beat in script.beats.values) {
          expect(beat.body.length, greaterThan(25));
        }
        expect(() => script.beat('unknown'), throwsStateError);
      }
    },
  );

  test(
    'recovery never promises to undo exposed ID, payment, or remote access',
    () {
      expect(
        ensembleScripts['wwyd_social']!.beat('wwyd_social_send_stop').detail,
        contains('not a refund'),
      );
      expect(
        ensembleScripts['wwyd_verify']!.beat('wwyd_verify_upload_stop').detail,
        contains('copy may remain'),
      );
      expect(
        ensembleScripts['wwyd_support']!
            .beat('wwyd_support_access_disconnect')
            .detail,
        contains('does not undo'),
      );
      expect(
        ensembleScripts['wwyd_support']!.beat('wwyd_support_close_scan').detail,
        contains('not a guarantee'),
      );
    },
  );

  for (final id in ['wwyd_school', 'wwyd_reset']) {
    testWidgets('$id shows its mentioned email button as inert artwork', (
      tester,
    ) async {
      final records = <String>[];
      await _mount(
        tester,
        stories.singleWhere((s) => s.id == id),
        records,
        reduced: true,
      );
      final picture = find.byKey(const Key('pictured-email-action'));
      expect(picture, findsOneWidget);
      expect(
        find.text(ensembleScripts[id]!.opening.picturedAction!),
        findsOneWidget,
      );
      expect(
        find.descendant(of: picture, matching: find.byType(EditableText)),
        findsNothing,
      );
      await tester.ensureVisible(picture);
      await tester.pump();
      await tester.tap(picture);
      await tester.pump();
      expect(records, isEmpty);
      expect(_painter(tester).beat, same(ensembleScripts[id]!.opening));
      expect(
        find.byKey(
          Key(
            'decision-opening-${id == 'wwyd_school' ? 'wwyd_school_button' : 'wwyd_reset_cancel'}',
          ),
        ),
        findsOneWidget,
      );
    });
  }

  for (final story in stories) {
    final script = ensembleScripts[story.id]!;
    if (script.desktop) {
      test(
        '${story.id}: landscape monitor, connected stand, keyboard and mouse',
        () async {
          final recorder = ui.PictureRecorder();
          EnsemblePainter(
            script: script,
            beat: script.opening,
            progress: 1,
            opening: true,
            reduced: true,
            success: null,
          ).paint(Canvas(recorder), const Size(760, 470));
          final picture = recorder.endRecording();
          final image = await picture.toImage(760, 470);
          final pixels = (await image.toByteData(
            format: ui.ImageByteFormat.rawRgba,
          ))!;
          int rgb(int x, int y) {
            final at = (y * 760 + x) * 4;
            return (pixels.getUint8(at) << 16) |
                (pixels.getUint8(at + 1) << 8) |
                pixels.getUint8(at + 2);
          }

          final bezelX = [
            for (var x = 420; x < 650; x++)
              if (rgb(x, 160) == 0x354550) x,
          ];
          final bezelY = [
            for (var y = 100; y < 236; y++)
              if (rgb(455, y) == 0x354550) y,
          ];
          expect(bezelX, isNotEmpty);
          expect(bezelY, isNotEmpty);
          final width = bezelX.last - bezelX.first + 1;
          final height = bezelY.last - bezelY.first + 1;
          expect(width, greaterThanOrEqualTo(160));
          expect(width / height, greaterThan(1.5));
          expect(
            rgb(543, 232),
            0x556671,
            reason: 'visible neck connects screen to base',
          );
          expect(rgb(555, 249), 0x4e5c67, reason: 'weighted base on the desk');
          expect(rgb(590, 246), 0x566874, reason: 'mouse beside keyboard');
          expect(
            rgb(490, 262),
            0x293943,
            reason: 'keyboard has visible case depth',
          );
          image.dispose();
          picture.dispose();
        },
      );
    }
    testWidgets(
      '${story.id}: choices arrive with motion, jump stays available',
      (tester) async {
        tester.view.physicalSize = const Size(390, 844);
        tester.view.devicePixelRatio = 1;
        addTearDown(tester.view.reset);
        await _mount(tester, story, <String>[]);
        final first = find.byKey(
          Key('decision-opening-${story.options.first.id}'),
        );
        expect(find.text('Skip to choices'), findsOneWidget);
        expect(first, findsNothing);
        final duration = (ensembleOpeningSeconds(script) * 1000).round();
        await tester.pump(Duration(milliseconds: duration - 1));
        expect(first, findsNothing);
        await tester.pump(const Duration(milliseconds: 1));
        expect(_painter(tester).progress, closeTo(1, .00001));
        // Flutter completes a finite simulation on the following display tick.
        await tester.pump(const Duration(milliseconds: 16));
        expect(first, findsOneWidget);
        expect(find.text('Go to choices'), findsOneWidget);
        await _tap(tester, 'decision-skip-scene');
        expect(tester.getRect(first).top, greaterThanOrEqualTo(0));
        expect(tester.getRect(first).bottom, lessThanOrEqualTo(844));
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      '${story.id}: skip works while paused and with reduced motion',
      (tester) async {
        await _mount(tester, story, <String>[]);
        await _tap(tester, 'decision-motion-toggle', settle: false);
        await tester.pump(const Duration(seconds: 15));
        expect(find.text('Skip to choices'), findsOneWidget);
        await _tap(tester, 'decision-skip-scene');
        expect(find.text('Go to choices'), findsOneWidget);
        expect(
          find.byKey(Key('decision-opening-${story.options.first.id}')),
          findsOneWidget,
        );
        await tester.pumpWidget(const SizedBox());
        await _mount(tester, story, <String>[], reduced: true);
        expect(find.text('Go to choices'), findsOneWidget);
        expect(find.byKey(const Key('decision-motion-toggle')), findsNothing);
        await _tap(tester, 'decision-skip-scene');
        expect(tester.takeException(), isNull);
      },
    );

    for (final branch in story.decisionBranches) {
      for (final end in branch.outcomes) {
        testWidgets(
          '${end.id}: visible full scene, fixed identity, one governed result',
          (tester) async {
            final records = <String>[];
            await _mount(tester, story, records, reduced: true);
            final openingFrame = _painter(tester).actorFrame;
            expect(_painter(tester).script.appearance, same(script.appearance));
            expect(find.text('FAIL'), findsNothing);
            expect(find.text('SUCCESS'), findsNothing);
            await _tap(tester, 'decision-opening-${branch.choiceId}');
            expect(records, isEmpty);
            expect(_painter(tester).beat, same(script.beat(branch.choiceId)));
            expect(find.text(branch.followUpPrompt), findsOneWidget);
            expect(find.text('SUCCESS'), findsNothing);
            expect(find.text('FAIL'), findsNothing);
            expect(
              _painter(tester).actorFrame.phoneGrip,
              openingFrame.phoneGrip,
            );
            await _tap(tester, 'decision-outcome-${end.id}');
            expect(records, [end.id]);
            expect(story.evaluate(records).correct, end.success);
            expect(find.text(end.success ? 'SUCCESS' : 'FAIL'), findsOneWidget);
            expect(find.text(end.explanation), findsOneWidget);
            expect(_painter(tester).script.appearance, same(script.appearance));
            expect(_painter(tester).beat, same(script.beat(end.id)));
            expect(
              _painter(tester).actorFrame.phoneGrip,
              openingFrame.phoneGrip,
            );
            expect(
              find.byKey(const Key('decision-motion-toggle')),
              findsNothing,
            );
            await tester.pump(const Duration(seconds: 20));
            expect(records, [end.id]);
            expect(tester.takeException(), isNull);
          },
        );
      }
    }
    testWidgets(
      '${story.id}: narrow 200% text, keyboard and screen-reader text',
      (tester) async {
        tester.view.physicalSize = const Size(360, 780);
        tester.view.devicePixelRatio = 1;
        addTearDown(tester.view.reset);
        final semantics = tester.ensureSemantics();
        try {
          final records = <String>[];
          await _mount(tester, story, records, reduced: true, scale: 2);
          expect(
            find.bySemanticsLabel(
              RegExp(
                script.desktop
                    ? '^Computer close-up'
                    : script.place == ScenePlace.hallway
                    ? '^Poster close-up'
                    : '^Phone close-up',
              ),
            ),
            findsOneWidget,
          );
          final art = tester.getSize(
            find.byKey(Key('ensemble-art-${story.id}')),
          );
          expect(art.width / art.height, closeTo(760 / 470, .001));
          final branch = story.decisionBranches.first;
          final button = find.byKey(Key('decision-opening-${branch.choiceId}'));
          await tester.ensureVisible(button);
          Focus.of(
            tester.element(
              find.descendant(of: button, matching: find.byType(Text)).first,
            ),
          ).requestFocus();
          await tester.pump();
          await tester.sendKeyEvent(LogicalKeyboardKey.enter);
          await tester.pumpAndSettle();
          expect(find.text(branch.followUpPrompt), findsOneWidget);
          await _tap(tester, 'decision-outcome-${branch.outcomes.first.id}');
          expect(records, [branch.outcomes.first.id]);
          expect(tester.takeException(), isNull);
        } finally {
          semantics.dispose();
        }
      },
    );

    test(
      '${story.id}: actor skin/shirt remain present in actual opening and ending rasters',
      () async {
        for (final t in [0.0, .43, .68, .76, .84, .92, 1.0]) {
          final recorder = ui.PictureRecorder();
          EnsemblePainter(
            script: script,
            beat: t == 1 ? script.beats.values.last : script.opening,
            progress: t,
            opening: t != 1,
            reduced: false,
            success: t == 1 ? false : null,
          ).paint(Canvas(recorder), const Size(760, 470));
          final picture = recorder.endRecording();
          final image = await picture.toImage(760, 470);
          final bytes = (await image.toByteData(
            format: ui.ImageByteFormat.rawRgba,
          ))!;
          if (Platform.environment['WRITE_STORY_REVIEW_FRAMES'] == '1') {
            final directory = Directory('build/ensemble-review-frames')
              ..createSync(recursive: true);
            final png = (await image.toByteData(
              format: ui.ImageByteFormat.png,
            ))!;
            File('${directory.path}/${story.id}-$t.png').writeAsBytesSync(
              png.buffer.asUint8List(png.offsetInBytes, png.lengthInBytes),
            );
          }
          var skin = 0, shirt = 0;
          final expectedSkin = script.appearance.skin.toARGB32() & 0xffffff;
          final expectedShirt = script.appearance.shirt.toARGB32() & 0xffffff;
          for (var i = 0; i < bytes.lengthInBytes; i += 4) {
            final rgb =
                (bytes.getUint8(i) << 16) |
                (bytes.getUint8(i + 1) << 8) |
                bytes.getUint8(i + 2);
            if (rgb == expectedSkin) skin++;
            if (rgb == expectedShirt) shirt++;
          }
          image.dispose();
          picture.dispose();
          expect(skin, greaterThan(100), reason: 'Missing fixed skin at $t');
          expect(shirt, greaterThan(80), reason: 'Missing fixed shirt at $t');
        }
      },
    );
  }

  test(
    'desktop reach is continuous and keeps arm lengths; phone scenes retain rigid grip',
    () {
      for (final script in ensembleScripts.values) {
        for (var i = 1; i < 980; i++) {
          final t = i / 980;
          final f = ensembleFrame(
            script,
            t,
            opening: true,
            conversation: false,
          );
          final before = ensembleFrame(
            script,
            t - .00001,
            opening: true,
            conversation: false,
          );
          expect((f.nearArm.tip - before.nearArm.tip).distance, lessThan(.05));
          expect((f.nearArm.root - f.nearArm.joint).distance, closeTo(55, .01));
          expect((f.nearArm.joint - f.nearArm.tip).distance, closeTo(58, .01));
          if (script.desktop) expect(f.phoneVisible, isFalse);
        }
      }
    },
  );

  test(
    'courtyard walks then sits with planted feet and fixed limb lengths',
    () {
      final script = ensembleScripts['wwyd_social']!;
      WalkPhoneFrame frame(double seconds) => ensembleFrame(
        script,
        seconds / 3.8,
        opening: true,
        conversation: false,
      );
      final start = frame(0);
      final standing = frame(2.6);
      final seated = frame(3.8);
      expect(standing.pelvis.dx - start.pelvis.dx, greaterThan(100));
      expect(seated.pelvis.dx, closeTo(standing.pelvis.dx - 71, .01));
      expect(seated.pelvis.dy, closeTo(standing.pelvis.dy + 64, .01));
      for (var i = 0; i <= 120; i++) {
        final f = frame(2.6 + i / 100);
        expect((f.nearLeg.tip - standing.nearLeg.tip).distance, lessThan(.01));
        expect((f.farLeg.tip - standing.farLeg.tip).distance, lessThan(.01));
        for (final leg in [f.nearLeg, f.farLeg]) {
          expect((leg.root - leg.joint).distance, closeTo(72, .01));
          expect((leg.joint - leg.tip).distance, closeTo(72, .01));
        }
        expect(f.phoneVisible, isTrue);
      }
      expect(ensembleTorsoLean(script, 0, true), 0);
      expect(ensembleTorsoLean(script, 3.2 / 3.8, true), closeTo(.15, .001));
      expect(ensembleTorsoLean(script, 1, true), closeTo(0, .001));
      expect(ensembleTorsoLean(script, .8, false), 0);
    },
  );

  testWidgets(
    'two-person conversation has sequential captions and pause freezes all motion',
    (tester) async {
      final story = game.challenges.singleWhere((s) => s.id == 'wwyd_qr');
      final records = <String>[];
      await _mount(tester, story, records);
      await _tap(tester, 'decision-skip-scene');
      await _tap(tester, 'decision-opening-wwyd_qr_staff', settle: false);
      expect(find.byKey(const Key('staff-conversation')), findsOneWidget);
      expect(find.textContaining('Eli: “Is this'), findsOneWidget);
      expect(find.textContaining('Ms. Rivera: “Let'), findsNothing);
      await _tap(tester, 'decision-motion-toggle', settle: false);
      final p = _painter(tester).progress;
      await tester.pump(const Duration(seconds: 3));
      expect(_painter(tester).progress, p);
      await _tap(tester, 'decision-skip-scene');
      expect(find.textContaining('Ms. Rivera: “Let'), findsOneWidget);
      await _tap(
        tester,
        'decision-outcome-wwyd_qr_staff_remove',
        settle: false,
      );
      expect(records, ['wwyd_qr_staff_remove']);
      expect(find.text('SUCCESS'), findsNothing);
      await tester.pumpAndSettle();
      expect(find.text('SUCCESS'), findsOneWidget);
      await _tap(tester, 'decision-motion-toggle', settle: false);
      await tester.pump(const Duration(seconds: 3));
      expect(records, ['wwyd_qr_staff_remove']);
      await tester.pumpWidget(const SizedBox());
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets(
    'gallery opens every story, back works, preview discloses no progress saving',
    (tester) async {
      await tester.pumpWidget(DecisionStoryPreviewApp(game: game));
      await tester.pumpAndSettle();
      for (final story in game.challenges) {
        await _tap(tester, 'review-${story.id}');
        expect(find.text(story.title), findsOneWidget);
        expect(
          find.text('Story review · progress is not saved here'),
          findsOneWidget,
        );
        expect(
          find.byKey(
            story.id == 'wwyd_bank'
                ? const Key('bank-approved-character')
                : Key('ensemble-art-${story.id}'),
          ),
          findsOneWidget,
        );
        await _tap(tester, 'story-gallery');
      }
      expect(find.text('Choose a story'), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}

EnsemblePainter _painter(WidgetTester tester) => tester
    .widgetList<CustomPaint>(find.byType(CustomPaint))
    .map((w) => w.painter)
    .whereType<EnsemblePainter>()
    .single;
Future<void> _mount(
  WidgetTester tester,
  LearningGameChallenge story,
  List<String> records, {
  bool reduced = false,
  double scale = 1,
}) async {
  var evaluated = false;
  await tester.pumpWidget(
    MaterialApp(
      home: MediaQuery(
        data: MediaQueryData(
          disableAnimations: reduced,
          textScaler: TextScaler.linear(scale),
        ),
        child: Scaffold(
          body: SingleChildScrollView(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: StatefulBuilder(
                builder: (context, setState) => DetailedDecisionStory(
                  challenge: story,
                  useEnsembleScene: true,
                  evaluated: evaluated,
                  onOutcome: (id) {
                    records.add(id);
                    setState(() => evaluated = true);
                  },
                  onContinue: () {},
                ),
              ),
            ),
          ),
        ),
      ),
    ),
  );
  await tester.pump();
}

Future<void> _tap(WidgetTester tester, String key, {bool settle = true}) async {
  final finder = find.byKey(Key(key));
  await tester.ensureVisible(finder);
  await tester.pump();
  await tester.tap(finder);
  if (settle) {
    await tester.pumpAndSettle();
  } else {
    await tester.pump();
  }
}
