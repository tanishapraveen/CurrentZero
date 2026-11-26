import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/motion_study/walk_phone_motion.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/motion_study/walk_phone_painter.dart';
import 'package:security_analyzer_v1/motion_preview.dart';

void main() {
  WalkPhoneFrame atPose(double t) => WalkPhoneFrame.at(motionPlaybackTime(t));

  test('walk takes 2.7 seconds while later gestures retain their timing', () {
    expect(WalkPhoneFrame.at(2.6).stage, 'Walk');
    expect(WalkPhoneFrame.at(2.7).stage, 'Stop');
    expect(WalkPhoneFrame.at(2.7).pelvis.dx, closeTo(408, .001));
    expect(
      motionPlaybackTime(7.5) - motionPlaybackTime(5.7),
      closeTo(1.8, .001),
    );
    expect(motionPlaybackTime(12), closeTo(motionStudyDuration, .001));
  });

  test(
    'reading phone is at lower chest with a bent relaxed elbow and full grip',
    () {
      final f = atPose(11);
      expect(f.nearArm.tip.dx - f.pelvis.dx, closeTo(62, .001));
      expect(f.nearArm.tip.dy - f.pelvis.dy, closeTo(-66, .001));
      expect(f.nearArm.joint.dy, greaterThan(f.nearArm.tip.dy));
      expect(f.nearArm.joint.dx, lessThan(f.nearArm.tip.dx - 30));
      expect(f.handRotation, closeTo(0, .00001));
      expect(f.phoneAngle, closeTo(.65, .001));
    },
  );

  test(
    'reading shows a slim phone edge, not a screen facing the viewer',
    () async {
      final recorder = ui.PictureRecorder();
      WalkPhonePainter(
        atPose(11),
      ).paint(Canvas(recorder), const Size(760, 470));
      final picture = recorder.endRecording();
      final image = await picture.toImage(760, 470);
      final pixels = (await image.toByteData(
        format: ui.ImageByteFormat.rawRgba,
      ))!;
      var devicePixels = 0;
      var oldScreenPixels = 0;
      for (var y = 150; y < 215; y++) {
        for (var x = 462; x < 512; x++) {
          final offset = (y * 760 + x) * 4;
          final rgb =
              (pixels.getUint8(offset) << 16) |
              (pixels.getUint8(offset + 1) << 8) |
              pixels.getUint8(offset + 2);
          if (rgb == 0x1d2833) devicePixels++;
          if (rgb == 0xbad9de) oldScreenPixels++;
        }
      }
      image.dispose();
      picture.dispose();
      expect(
        devicePixels,
        greaterThan(20),
        reason: 'phone must remain visible',
      );
      expect(oldScreenPixels, 0, reason: 'screen should face the character');
    },
  );

  test('outdoor greenery never renders outside the window glass', () async {
    final recorder = ui.PictureRecorder();
    WalkPhonePainter(atPose(12)).paint(Canvas(recorder), const Size(760, 470));
    final picture = recorder.endRecording();
    final image = await picture.toImage(760, 470);
    final pixels = (await image.toByteData(
      format: ui.ImageByteFormat.rawRgba,
    ))!;
    var inside = 0;
    var outside = 0;
    for (var y = 0; y < 470; y++) {
      for (var x = 0; x < 760; x++) {
        final offset = (y * 760 + x) * 4;
        if (pixels.getUint8(offset) == 170 &&
            pixels.getUint8(offset + 1) == 194 &&
            pixels.getUint8(offset + 2) == 178) {
          if (x >= 71 && x < 235 && y >= 63 && y < 236) {
            inside++;
          } else {
            outside++;
          }
        }
      }
    }
    image.dispose();
    picture.dispose();
    expect(inside, greaterThan(300));
    expect(outside, 0, reason: 'trees must not spill onto the wall or sill');
  });

  test(
    'rendered device stays inside the same grip across the transition',
    () async {
      for (final t in [
        6.7,
        6.9,
        7.1,
        7.3,
        7.5,
        7.7,
        8.0,
        8.5,
        9.0,
        10.0,
        12.0,
      ]) {
        final frame = atPose(t);
        final recorder = ui.PictureRecorder();
        WalkPhonePainter(frame).paint(Canvas(recorder), const Size(760, 470));
        final picture = recorder.endRecording();
        final image = await picture.toImage(760, 470);
        final pixels = (await image.toByteData(
          format: ui.ImageByteFormat.rawRgba,
        ))!;
        var devicePixels = 0;
        for (var y = 0; y < 470; y++) {
          for (var x = 0; x < 760; x++) {
            final at = (y * 760 + x) * 4;
            if (pixels.getUint8(at) != 29 ||
                pixels.getUint8(at + 1) != 40 ||
                pixels.getUint8(at + 2) != 51) {
              continue;
            }
            devicePixels++;
            // Project actual case pixels back into the rigid phone coordinates.
            // An extra painter-only slide or rotation must fail this test.
            final delta = Offset(x + .5, y + .5) - frame.phoneGrip;
            final c = math.cos(-frame.phoneAngle);
            final s = math.sin(-frame.phoneAngle);
            final local = Offset(
              delta.dx * c - delta.dy * s,
              delta.dx * s + delta.dy * c,
            );
            expect(
              local.dx,
              inInclusiveRange(-3.5, 3.5),
              reason: 'case width at $t',
            );
            expect(
              local.dy,
              inInclusiveRange(-28, 9),
              reason: 'case length at $t',
            );
          }
        }
        if (t == 6.7) {
          expect(devicePixels, 0, reason: 'still inside the pocket');
        }
        if (t >= 7.5) {
          expect(devicePixels, greaterThan(20), reason: 'visible at $t');
          final palmPoint = frame.handPoint(const Offset(8, -5));
          final palmPixel =
              (palmPoint.dy.floor() * 760 + palmPoint.dx.floor()) * 4;
          expect(
            pixels.getUint8(palmPixel),
            greaterThan(120),
            reason: 'palm must cover the lower case, not be pierced at $t',
          );
        }
        image.dispose();
        picture.dispose();
      }
    },
  );
  test(
    'limbs preserve bone lengths and reachable authored foot/hand targets',
    () {
      for (var i = 0; i <= 1200; i++) {
        final frame = WalkPhoneFrame.at(i / 100);
        for (final leg in [frame.nearLeg, frame.farLeg]) {
          expect((leg.joint - leg.root).distance, closeTo(72, .00001));
          expect((leg.tip - leg.joint).distance, closeTo(72, .00001));
          expect(leg.tip.dy, inInclusiveRange(403.999, 410.001));
          // Both knees bend in the direction of travel, never flip backwards.
          final delta = leg.tip - leg.root;
          final along = (leg.joint - leg.root);
          expect(delta.dx * along.dy - delta.dy * along.dx, lessThan(0));
        }
        for (final arm in [frame.nearArm, frame.farArm]) {
          expect((arm.joint - arm.root).distance, closeTo(55, .00001));
          expect((arm.tip - arm.joint).distance, closeTo(58, .00001));
        }
      }
    },
  );

  test('support foot is planted in world space during each opposite step', () {
    for (final interval in [(.02, .83), (1.72, 2.53), (3.42, 4.23)]) {
      final first = atPose(interval.$1).nearLeg.tip;
      for (var t = interval.$1; t <= interval.$2; t += .01) {
        expect((atPose(t).nearLeg.tip - first).distance, lessThan(.00001));
      }
    }
    for (final interval in [(.87, 1.68), (2.57, 3.38), (4.27, 4.88)]) {
      final first = atPose(interval.$1).farLeg.tip;
      for (var t = interval.$1; t <= interval.$2; t += .01) {
        expect((atPose(t).farLeg.tip - first).distance, lessThan(.00001));
      }
    }
  });

  test('foot contacts and body speed have no abrupt velocity jumps', () {
    const dt = .0001;
    for (final t in [0.0, .65, .85, 1.7, 2.55, 3.4, 4.05, 4.25, 4.9]) {
      final before = atPose(t - dt);
      final current = atPose(t);
      final after = atPose(t + dt);
      for (final points in [
        (before.pelvis, current.pelvis, after.pelvis),
        (before.nearLeg.tip, current.nearLeg.tip, after.nearLeg.tip),
        (before.farLeg.tip, current.farLeg.tip, after.farLeg.tip),
      ]) {
        final incoming = (points.$2 - points.$1) / dt;
        final outgoing = (points.$3 - points.$2) / dt;
        expect(
          (outgoing - incoming).distance,
          lessThan(.25),
          reason: 'continuous velocity at authored time $t',
        );
      }
    }
  });

  test(
    'after stopping feet remain on the floor during pocket reach and reading',
    () {
      for (var t = 4.9; t <= 12; t += .01) {
        final frame = atPose(t);
        expect(frame.nearLeg.tip.dx, closeTo(399, .00001));
        expect(frame.farLeg.tip.dx, closeTo(417, .00001));
        expect(frame.nearLeg.tip.dy, closeTo(410, .00001));
        expect(frame.farLeg.tip.dy, closeTo(410, .00001));
        expect(
          frame.pelvis.dy,
          lessThan(270),
          reason: 'standing, not crouching',
        );
      }
    },
  );

  test('movement remains continuous across choreography boundaries', () {
    for (var i = 1; i <= 12000; i++) {
      final a = WalkPhoneFrame.at((i - 1) / 1000);
      final b = WalkPhoneFrame.at(i / 1000);
      for (final pair in [
        (a.pelvis, b.pelvis),
        (a.nearLeg.joint, b.nearLeg.joint),
        (a.farLeg.joint, b.farLeg.joint),
        (a.nearArm.joint, b.nearArm.joint),
        (a.nearArm.tip, b.nearArm.tip),
        (a.farArm.tip, b.farArm.tip),
      ]) {
        expect(
          (pair.$1 - pair.$2).distance,
          lessThan(.5),
          reason: 'time ${i / 1000}',
        );
      }
    }
  });

  test('phone remains rigidly held throughout extraction and reading', () {
    expect(atPose(6.69).phoneVisible, isFalse);
    for (var t = 6.7; t <= 12; t += .05) {
      final frame = atPose(t);
      expect(frame.phoneVisible, isTrue);
      // Undo only the hand transform. The device must have exactly the same
      // location/angle within the grip at EVERY sample, not only at the end.
      final delta = frame.phoneGrip - frame.nearArm.tip;
      final c = math.cos(-frame.handRotation);
      final s = math.sin(-frame.handRotation);
      final local = Offset(
        delta.dx * c - delta.dy * s,
        delta.dx * s + delta.dy * c,
      );
      expect((local - const Offset(12, -10)).distance, lessThan(.00001));
      expect(frame.phoneAngle - frame.handRotation, closeTo(.65, .00001));
      final thumb = frame.handPoint(const Offset(18, -15));
      expect(
        (thumb - frame.phoneGrip).distance,
        closeTo(math.sqrt(61), .00001),
      );
    }
    expect(atPose(8).lookDown, 0);
    expect(atPose(10).lookDown, 1);
  });

  test('grip turns continuously with the forearm, never independently', () {
    var previous = atPose(6.7);
    final offset =
        previous.handRotation -
        (previous.nearArm.tip - previous.nearArm.joint).direction;
    for (var t = 6.701; t <= 12; t += .001) {
      final current = atPose(t);
      expect(
        current.handRotation -
            (current.nearArm.tip - current.nearArm.joint).direction,
        closeTo(offset, .00001),
      );
      expect((current.phoneAngle - previous.phoneAngle).abs(), lessThan(.005));
      expect((current.phoneGrip - previous.phoneGrip).distance, lessThan(.25));
      previous = current;
    }
  });

  test(
    'time clamps to bounded finite sequence, with fixed identity constants',
    () {
      expect(WalkPhoneFrame.at(-10).seconds, 0);
      expect(WalkPhoneFrame.at(100).seconds, motionStudyDuration);
      expect(WalkPhoneFrame.skin, const Color(0xffb77956));
      expect(WalkPhoneFrame.shirt, const Color(0xff345e80));
      expect(WalkPhoneFrame.hair, const Color(0xff292323));
      expect(WalkPhoneFrame.at(1).stage, 'Walk');
      expect(atPose(5.3).stage, 'Stop');
      expect(atPose(6.5).stage, 'Take out phone');
      expect(WalkPhoneFrame.at(10).stage, 'Look at screen');
    },
  );

  testWidgets('playback pauses, seeks, changes speed, finishes and replays', (
    tester,
  ) async {
    await tester.pumpWidget(const MotionPreviewApp());
    await tester.pump(const Duration(seconds: 2));
    await tester.tap(find.byKey(const Key('motion-play')));
    await tester.pump();
    double time() =>
        (tester
                    .widget<CustomPaint>(
                      find.byKey(const Key('motion-study-canvas')),
                    )
                    .painter!
                as WalkPhonePainter)
            .frame
            .seconds;
    final paused = time();
    await tester.pump(const Duration(seconds: 1));
    expect(time(), paused);
    await tester.tap(find.text('Pocket'));
    await tester.pump();
    expect(time(), closeTo(4.3, .001));
    await tester.tap(find.text('Half speed'));
    await tester.pump();
    await tester.tap(find.byKey(const Key('motion-play')));
    await tester.pump();
    await tester.pump(const Duration(seconds: 2));
    expect(time(), closeTo(5.3, .01));
    await tester.pumpAndSettle(const Duration(milliseconds: 100));
    expect(time(), motionStudyDuration);
    expect(find.text('Replay'), findsOneWidget);
    await tester.tap(find.text('Replay'));
    await tester.pump();
    expect(time(), 0);
    await tester.pumpWidget(const SizedBox());
    expect(tester.takeException(), isNull);
  });

  testWidgets('narrow layout supports large text and reduced-motion stills', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        home: MediaQuery(
          data: const MediaQueryData(
            disableAnimations: true,
            textScaler: TextScaler.linear(2),
          ),
          child: const MotionPreviewPage(),
        ),
      ),
    );
    await tester.pump(const Duration(seconds: 2));
    expect(find.byKey(const Key('motion-play')), findsNothing);
    expect(find.text('Walk'), findsNWidgets(2));
    await tester.ensureVisible(find.text('Read'));
    await tester.tap(find.text('Read'));
    await tester.pump();
    expect(find.text('Look at screen'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
