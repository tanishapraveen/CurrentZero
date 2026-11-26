import 'dart:math' as math;

import 'package:flutter/material.dart';

/// Review-only choreography. Coordinates are world-space, not independent limb
/// oscillators: a supporting foot is stationary while the pelvis passes over it.
const motionStudyDuration = 9.8;
const motionWalkingDuration = 2.7;
// The gaze is settled here; stories can omit the motion study's idle tail.
const motionReadingReadyTime = 7.3;

/// Only the walk is faster; reaching and reading keep their original duration.
double motionPlaybackTime(double poseSeconds) => poseSeconds < 4.9
    ? poseSeconds * motionWalkingDuration / 4.9
    : poseSeconds - 2.2;

double _smoother(double t) {
  final v = t.clamp(0.0, 1.0);
  return v * v * v * (v * (v * 6 - 15) + 10);
}

/// Integrate a smooth velocity ramp: no speed jump after acceleration or at the
/// start of braking. Earlier independent position eases caused stop/start jerks.
double _walkingTravel(double t) {
  const ramp = .65;
  const brake = 4.05;
  const end = 4.9;
  const speed = 193 / (brake - ramp / 2 + (end - brake) / 2);
  if (t < ramp) {
    final u = t / ramp;
    return speed * ramp * (u * u * u - .5 * u * u * u * u);
  }
  if (t < brake) return speed * (t - ramp / 2);
  final u = ((t - brake) / (end - brake)).clamp(0.0, 1.0);
  return speed * (brake - ramp / 2) +
      speed * (end - brake) * (u - u * u * u + .5 * u * u * u * u);
}

double _ease(double t) {
  final v = t.clamp(0.0, 1.0);
  return v * v * (3 - 2 * v);
}

double _between(double t, double start, double end) =>
    _ease((t - start) / (end - start));

@immutable
class JointChain {
  const JointChain(this.root, this.joint, this.tip);
  final Offset root;
  final Offset joint;
  final Offset tip;
}

/// Two-bone inverse kinematics keeps limbs at their authored lengths. The bend
/// sign is fixed per limb; elbows cannot suddenly flip sides during a reach.
JointChain solveLimb(
  Offset root,
  Offset target,
  double upper,
  double lower, {
  required double bend,
}) {
  final delta = target - root;
  final distance = delta.distance.clamp(
    (upper - lower).abs() + .001,
    upper + lower - .001,
  );
  final direction = delta.distance < .000001
      ? const Offset(0, 1)
      : delta / delta.distance;
  final along =
      (upper * upper - lower * lower + distance * distance) / (2 * distance);
  final across = math.sqrt(math.max(0, upper * upper - along * along));
  return JointChain(
    root,
    root +
        direction * along +
        Offset(-direction.dy, direction.dx) * across * bend,
    root + direction * distance,
  );
}

@immutable
class WalkPhoneFrame {
  const WalkPhoneFrame({
    required this.seconds,
    required this.poseSeconds,
    required this.pelvis,
    required this.nearLeg,
    required this.farLeg,
    required this.nearArm,
    required this.farArm,
    required this.phoneVisible,
    required this.lookDown,
    required this.blink,
  });

  final double seconds, poseSeconds;
  final Offset pelvis;
  final JointChain nearLeg, farLeg, nearArm, farArm;
  final bool phoneVisible;
  final double lookDown;
  final bool blink;

  // Identity is never selected by time, pose, outcome, or animation state.
  static const skin = Color(0xffb77956);
  static const skinShade = Color(0xff956045);
  static const shirt = Color(0xff345e80);
  static const hair = Color(0xff292323);
  static const trousers = Color(0xff374350);

  // One rigid grip, expressed in the final reading pose's local coordinates.
  // Neither the device nor the fingers may translate/rotate within this grip.
  static const phoneOffset = Offset(12, -10);
  static const phoneLocalAngle = .65;
  static final _readingArm = solveLimb(
    const Offset(0, -88),
    const Offset(62, -66),
    55,
    58,
    bend: 1,
  );
  static final _readingForearmAngle =
      (_readingArm.tip - _readingArm.joint).direction;

  double get handRotation =>
      (nearArm.tip - nearArm.joint).direction - _readingForearmAngle;
  Offset handPoint(Offset local) {
    final c = math.cos(handRotation);
    final s = math.sin(handRotation);
    return nearArm.tip +
        Offset(local.dx * c - local.dy * s, local.dx * s + local.dy * c);
  }

  Offset get phoneGrip => handPoint(phoneOffset);
  double get phoneAngle => handRotation + phoneLocalAngle;
  Offset get neck => pelvis + const Offset(1, -108);
  String get stage => poseSeconds < 4.9
      ? 'Walk'
      : poseSeconds < 5.7
      ? 'Stop'
      : poseSeconds < 7.5
      ? 'Take out phone'
      : 'Look at screen';

  String get description => poseSeconds < 4.9
      ? 'A person walks to the right, taking alternating steps.'
      : poseSeconds < 5.7
      ? 'They stop with both feet on the floor.'
      : poseSeconds < 7.5
      ? 'Their right hand reaches into their trouser pocket and takes out a phone.'
      : 'They lift the phone in front of them, lower their gaze, and read the screen.';

  static WalkPhoneFrame at(double seconds) {
    final elapsed = seconds.clamp(0.0, motionStudyDuration);
    final t = elapsed < motionWalkingDuration
        ? elapsed * 4.9 / motionWalkingDuration
        : elapsed + 2.2;
    final stepping = t < 4.9;
    final settle = _between(t, 4.15, 4.9);
    final bodyX = 215 + _walkingTravel(t);

    Offset foot(double initial, List<(double, double, double)> steps) {
      var x = initial;
      for (final (start, end, target) in steps) {
        if (t < start) break;
        if (t < end) {
          final p = (t - start) / (end - start);
          return Offset(
            x + (target - x) * _smoother(p),
            // Low clearance, with zero vertical speed/acceleration at contact.
            410 - 6 * math.pow(math.sin(math.pi * p), 4).toDouble(),
          );
        }
        x = target;
      }
      return Offset(x, 410);
    }

    final farFoot = foot(195, [
      (0, .85, 267),
      (1.7, 2.55, 345),
      (3.4, 4.25, 417),
    ]);
    final nearFoot = foot(229, [
      (.85, 1.7, 306),
      (2.55, 3.4, 384),
      (4.25, 4.9, 399),
    ]);
    // Supporting legs determine standing height. A fixed low pelvis made the
    // knees stay bent at rest instead of letting the person stand upright.
    double hipHeight(Offset ankle, double hipX) =>
        ankle.dy - math.sqrt(143 * 143 - math.pow(ankle.dx - hipX, 2));
    final nearHeight = hipHeight(nearFoot, bodyX);
    final farHeight = hipHeight(farFoot, bodyX - 5) + 1;
    final difference = nearHeight - farHeight;
    // Smooth maximum transfers support without a sharp change in body velocity.
    final pelvis = Offset(
      bodyX,
      (nearHeight + farHeight + math.sqrt(difference * difference + .36)) / 2,
    );
    final shoulder = pelvis + const Offset(0, -88);
    final swing = stepping
        ? math.sin((t / .85 - .5) * math.pi) * 13 * (1 - settle)
        : 0.0;
    final rest = pelvis + Offset(-2 + swing, 20);
    final pocket = pelvis + const Offset(10, 24);
    final extracted = pelvis + const Offset(20, -34);
    // Reference pose: elbow down, forearm forward/up, phone facing the person.
    final reading = pelvis + const Offset(62, -66);
    Offset hand;
    if (t < 6.3) {
      hand = Offset.lerp(rest, pocket, _between(t, 5.7, 6.3))!;
    } else if (t < 7.5) {
      hand = Offset.lerp(pocket, extracted, _between(t, 6.7, 7.5))!;
    } else {
      // Smooth arc clears the torso; phone remains rigidly attached to the hand.
      final p = _between(t, 7.5, 9.0);
      hand =
          Offset.lerp(extracted, reading, p)! +
          Offset(8 * math.sin(p * math.pi), 0);
    }
    return WalkPhoneFrame(
      seconds: elapsed,
      poseSeconds: t,
      pelvis: pelvis,
      nearLeg: solveLimb(pelvis, nearFoot, 72, 72, bend: -1),
      farLeg: solveLimb(
        pelvis + const Offset(-5, -1),
        farFoot,
        72,
        72,
        bend: -1,
      ),
      nearArm: solveLimb(shoulder, hand, 55, 58, bend: 1),
      farArm: solveLimb(
        shoulder + const Offset(-7, -1),
        pelvis + Offset(-13 - swing, 19),
        55,
        58,
        bend: 1,
      ),
      phoneVisible: t >= 6.7,
      lookDown: _between(t, 8.3, 9.5),
      blink: (t > 3.05 && t < 3.18) || (t > 9.8 && t < 9.94),
    );
  }
}
