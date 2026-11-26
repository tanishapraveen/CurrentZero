import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../motion_study/walk_phone_motion.dart';
import 'ensemble_scripts.dart';

double sceneEase(double value) {
  final t = value.clamp(0.0, 1.0);
  return t * t * (3 - 2 * t);
}

double ensembleOpeningSeconds(EnsembleScript script) => script.desktop
    ? 5.5
    : script.place == ScenePlace.courtyard
    ? 3.8
    : motionReadingReadyTime;

double ensembleTorsoLean(EnsembleScript script, double p, bool opening) {
  if (script.place != ScenePlace.courtyard || !opening) return 0;
  final sit = ((p * 3.8 - 2.6) / 1.2).clamp(0.0, 1.0);
  return .15 * math.pow(math.sin(math.pi * sit), 2);
}

/// The courtyard's feet stay planted while the hips move back onto the seat.
/// Its phone is already held on arrival; it never slides inside the rigid grip.
WalkPhoneFrame ensembleFrame(
  EnsembleScript script,
  double progress, {
  required bool opening,
  required bool conversation,
}) {
  if (script.place == ScenePlace.courtyard) {
    final seconds = opening ? progress * 3.8 : 3.8;
    final walk = WalkPhoneFrame.at(
      (seconds / 2.3).clamp(0.0, 1.0) * motionWalkingDuration,
    );
    final sit = sceneEase((seconds - 2.6) / 1.2);
    final pelvis = walk.pelvis + Offset(-71 * sit, 64 * sit);
    final shoulder = pelvis + const Offset(0, -88);
    final hand =
        pelvis +
        Offset.lerp(const Offset(32, -28), const Offset(62, -66), sit)!;
    return WalkPhoneFrame(
      seconds: seconds,
      poseSeconds: 12,
      pelvis: pelvis,
      nearLeg: solveLimb(pelvis, walk.nearLeg.tip, 72, 72, bend: -1),
      farLeg: solveLimb(
        pelvis + const Offset(-5, -1),
        walk.farLeg.tip,
        72,
        72,
        bend: -1,
      ),
      nearArm: solveLimb(shoulder, hand, 55, 58, bend: 1),
      farArm: solveLimb(
        shoulder + const Offset(-7, -1),
        pelvis + Offset.lerp(const Offset(-13, 19), const Offset(-25, 0), sit)!,
        55,
        58,
        bend: 1,
      ),
      phoneVisible: true,
      lookDown: sit,
      blink: seconds > 1.4 && seconds < 1.49,
    );
  }
  final elapsed = opening
      ? progress * ensembleOpeningSeconds(script)
      : motionReadingReadyTime;
  final base = WalkPhoneFrame.at(elapsed);
  if (elapsed < motionWalkingDuration || (!script.desktop && !conversation)) {
    return base;
  }
  final reach = sceneEase((elapsed - motionWalkingDuration) / 2.8);
  final wrist = script.desktop
      ? Offset.lerp(
          base.pelvis + const Offset(-2, 20),
          base.pelvis + const Offset(68, -32),
          reach,
        )!
      : base.nearArm.tip;
  return WalkPhoneFrame(
    seconds: base.seconds,
    poseSeconds: script.desktop ? 12 : base.poseSeconds,
    pelvis: base.pelvis,
    nearLeg: base.nearLeg,
    farLeg: base.farLeg,
    nearArm: script.desktop
        ? solveLimb(base.pelvis + const Offset(0, -88), wrist, 55, 58, bend: 1)
        : base.nearArm,
    farArm: base.farArm,
    phoneVisible: !script.desktop && base.phoneVisible,
    lookDown: script.desktop ? .2 * reach : 1 - .85 * sceneEase(progress / .45),
    blink: base.blink,
  );
}
