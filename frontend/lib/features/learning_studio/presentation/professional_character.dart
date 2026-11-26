import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';

enum CharacterEmotion { calm, focused, concerned, surprised, relieved }

enum CharacterPose { standing, phone, stop, celebrate, point }

/// A reusable, scalable character for Learning Studio scenes.
///
/// The figure intentionally includes readable eyes, brows, hair, clothing,
/// hands, shoes, and bent limbs so it feels like a person rather than a
/// diagram symbol. The renderer is vector-only and remains crisp at zoom.
void paintProfessionalCharacter(
  Canvas canvas,
  Offset groundCenter, {
  double scale = 1,
  CharacterEmotion emotion = CharacterEmotion.calm,
  CharacterPose pose = CharacterPose.standing,
  int variant = 0,
  Color? accent,
}) {
  final styles =
      <({Color skin, Color hair, Color jacket, Color shirt, Color pants})>[
        (
          skin: const Color(0xffd79a76),
          hair: const Color(0xff2a1b18),
          jacket: const Color(0xff315ea8),
          shirt: const Color(0xfff4f6fb),
          pants: const Color(0xff202a3d),
        ),
        (
          skin: const Color(0xff8d5a3b),
          hair: const Color(0xff17131a),
          jacket: const Color(0xff8f3c72),
          shirt: const Color(0xfffff4d8),
          pants: const Color(0xff293249),
        ),
        (
          skin: const Color(0xfff0c3a3),
          hair: const Color(0xff6a3d20),
          jacket: const Color(0xff247b70),
          shirt: const Color(0xfff7f7fa),
          pants: const Color(0xff25283a),
        ),
      ];
  final style = styles[variant.abs() % styles.length];
  final jacketColor = accent == null
      ? style.jacket
      : Color.lerp(style.jacket, accent, 0.42)!;

  canvas.save();
  canvas.translate(groundCenter.dx, groundCenter.dy);
  canvas.scale(scale);

  final outline = Paint()
    ..color = AppColors.textPrimary
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2.5
    ..strokeCap = StrokeCap.round
    ..strokeJoin = StrokeJoin.round;
  final skin = Paint()..color = style.skin;
  final hair = Paint()..color = style.hair;
  final pants = Paint()..color = style.pants;

  canvas.drawOval(
    const Rect.fromLTWH(-30, -4, 60, 9),
    Paint()..color = Colors.black.withValues(alpha: 0.22),
  );

  // Legs and shoes use filled shapes instead of stick lines.
  final leftLeg = Path()
    ..moveTo(-20, -53)
    ..lineTo(-3, -53)
    ..lineTo(-8, -6)
    ..lineTo(-24, -6)
    ..close();
  final rightLeg = Path()
    ..moveTo(3, -53)
    ..lineTo(20, -53)
    ..lineTo(24, -6)
    ..lineTo(8, -6)
    ..close();
  canvas.drawPath(leftLeg, pants);
  canvas.drawPath(rightLeg, pants);
  canvas.drawPath(leftLeg, outline);
  canvas.drawPath(rightLeg, outline);
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(-29, -10, 23, 9),
      const Radius.circular(4),
    ),
    Paint()..color = const Color(0xff111522),
  );
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(7, -10, 23, 9),
      const Radius.circular(4),
    ),
    Paint()..color = const Color(0xff111522),
  );

  // Jacket, shirt, collar, and neck give the figure a professional silhouette.
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(-30, -113, 60, 66),
      const Radius.circular(17),
    ),
    Paint()..color = jacketColor,
  );
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(-30, -113, 60, 66),
      const Radius.circular(17),
    ),
    outline,
  );
  final shirtPath = Path()
    ..moveTo(-10, -112)
    ..lineTo(0, -91)
    ..lineTo(10, -112)
    ..close();
  canvas.drawPath(shirtPath, Paint()..color = style.shirt);
  canvas.drawLine(const Offset(-10, -112), const Offset(0, -91), outline);
  canvas.drawLine(const Offset(10, -112), const Offset(0, -91), outline);
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(-9, -127, 18, 18),
      const Radius.circular(7),
    ),
    skin,
  );

  final leftShoulder = const Offset(-25, -104);
  final rightShoulder = const Offset(25, -104);
  final leftHand = switch (pose) {
    CharacterPose.celebrate => const Offset(-57, -153),
    CharacterPose.stop => const Offset(-48, -105),
    CharacterPose.point => const Offset(-39, -79),
    _ => const Offset(-42, -67),
  };
  final rightHand = switch (pose) {
    CharacterPose.celebrate => const Offset(57, -153),
    CharacterPose.stop => const Offset(54, -151),
    CharacterPose.point => const Offset(60, -123),
    CharacterPose.phone => const Offset(43, -91),
    _ => const Offset(42, -67),
  };
  _paintBentArm(
    canvas,
    leftShoulder,
    leftHand,
    jacketColor,
    style.skin,
    outline,
  );
  _paintBentArm(
    canvas,
    rightShoulder,
    rightHand,
    jacketColor,
    style.skin,
    outline,
  );

  if (pose == CharacterPose.phone) {
    canvas.save();
    canvas.translate(rightHand.dx + 3, rightHand.dy - 4);
    canvas.rotate(-0.08);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-10, -18, 20, 36),
        const Radius.circular(5),
      ),
      Paint()..color = const Color(0xff0e1320),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-7, -14, 14, 25),
        const Radius.circular(2),
      ),
      Paint()..color = AppColors.learning.withValues(alpha: 0.72),
    );
    canvas.restore();
  } else if (pose == CharacterPose.stop) {
    canvas.drawCircle(rightHand, 7, skin);
    for (var index = 0; index < 4; index++) {
      final x = rightHand.dx - 5 + index * 3.2;
      canvas.drawLine(
        Offset(x, rightHand.dy - 2),
        Offset(x - 1, rightHand.dy - 12 - index.isEven.toDouble() * 2),
        Paint()
          ..color = style.skin
          ..strokeWidth = 3
          ..strokeCap = StrokeCap.round,
      );
    }
  }

  // Head, ears, hair, and face.
  const faceCenter = Offset(0, -149);
  canvas.drawCircle(const Offset(-22, -149), 6, skin);
  canvas.drawCircle(const Offset(22, -149), 6, skin);
  canvas.drawOval(
    Rect.fromCenter(center: faceCenter, width: 47, height: 55),
    skin,
  );
  canvas.drawOval(
    Rect.fromCenter(center: faceCenter, width: 47, height: 55),
    outline,
  );
  final hairPath = Path()
    ..moveTo(-23, -155)
    ..quadraticBezierTo(-18, -181, 6, -178)
    ..quadraticBezierTo(25, -175, 24, -151)
    ..quadraticBezierTo(13, -166, 2, -162)
    ..quadraticBezierTo(-9, -174, -23, -155)
    ..close();
  canvas.drawPath(hairPath, hair);

  final eyeY = emotion == CharacterEmotion.surprised ? -151.5 : -150.0;
  final eyeHeight = emotion == CharacterEmotion.concerned ? 4.6 : 5.5;
  for (final x in [-9.0, 9.0]) {
    canvas.drawOval(
      Rect.fromCenter(center: Offset(x, eyeY), width: 8, height: eyeHeight),
      Paint()..color = Colors.white,
    );
    canvas.drawCircle(
      Offset(x + (pose == CharacterPose.point ? 1.2 : 0), eyeY),
      2.2,
      Paint()..color = const Color(0xff26334a),
    );
    canvas.drawCircle(
      Offset(x + 0.6, eyeY - 0.7),
      0.7,
      Paint()..color = Colors.white,
    );
  }
  final browTilt = emotion == CharacterEmotion.concerned ? 3.0 : 0.0;
  canvas.drawLine(
    Offset(-14, -158 + browTilt),
    const Offset(-5, -159),
    outline,
  );
  canvas.drawLine(const Offset(5, -159), Offset(14, -158 + browTilt), outline);
  canvas.drawLine(const Offset(0, -148), const Offset(-1, -141), outline);
  final mouth = Paint()
    ..color = const Color(0xff5b2730)
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2.2
    ..strokeCap = StrokeCap.round;
  if (emotion == CharacterEmotion.surprised) {
    canvas.drawOval(
      Rect.fromCenter(center: const Offset(0, -134), width: 7, height: 10),
      mouth,
    );
  } else {
    final isConcerned = emotion == CharacterEmotion.concerned;
    canvas.drawArc(
      Rect.fromCenter(center: const Offset(0, -134), width: 17, height: 9),
      isConcerned ? math.pi : 0,
      math.pi,
      false,
      mouth,
    );
  }

  canvas.restore();
}

void _paintBentArm(
  Canvas canvas,
  Offset shoulder,
  Offset hand,
  Color sleeveColor,
  Color skinColor,
  Paint outline,
) {
  final elbow = Offset(
    (shoulder.dx + hand.dx) / 2 + (hand.dx < 0 ? -5 : 5),
    (shoulder.dy + hand.dy) / 2 + 7,
  );
  final sleeve = Paint()
    ..color = sleeveColor
    ..style = PaintingStyle.stroke
    ..strokeWidth = 13
    ..strokeCap = StrokeCap.round
    ..strokeJoin = StrokeJoin.round;
  final path = Path()
    ..moveTo(shoulder.dx, shoulder.dy)
    ..lineTo(elbow.dx, elbow.dy)
    ..lineTo(hand.dx, hand.dy);
  canvas.drawPath(path, sleeve);
  canvas.drawPath(path, outline);
  canvas.drawCircle(hand, 5.5, Paint()..color = skinColor);
  canvas.drawCircle(hand, 5.5, outline);
}

extension on bool {
  double toDouble() => this ? 1 : 0;
}
