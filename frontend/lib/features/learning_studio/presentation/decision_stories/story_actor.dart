import 'dart:math' as math;

import 'package:flutter/material.dart';

enum StoryPose {
  walking,
  reading,
  calling,
  typing,
  pointing,
  stopping,
  relieved,
}

/// Identity is independent of emotion, phase, choice and success.
const storyPalettes = [
  (skin: Color(0xffbd805e), hair: Color(0xff262124), coat: Color(0xff365f93)),
  (skin: Color(0xff865538), hair: Color(0xff211b20), coat: Color(0xff864669)),
  (skin: Color(0xffebbb98), hair: Color(0xff694125), coat: Color(0xff27796e)),
];

/// Joint-based, full-body actor. Phone, hands and limbs move together.
void paintStoryActor(
  Canvas canvas,
  Offset feet, {
  required int identity,
  required StoryPose pose,
  required double progress,
  double scale = 1,
  bool worried = false,
  bool facingLeft = false,
}) {
  final colors = storyPalettes[identity % storyPalettes.length];
  final t = Curves.easeInOut.transform(progress.clamp(0.0, 1.0));
  final stride = pose == StoryPose.walking
      ? math.sin(progress * math.pi * 8)
      : 0.0;
  final bob = stride.abs() * 2;
  canvas.save();
  canvas.translate(feet.dx, feet.dy);
  canvas.scale(facingLeft ? -scale : scale, scale);
  void line(Offset a, Offset b, Color color, double width) => canvas.drawLine(
    a,
    b,
    Paint()
      ..color = color
      ..strokeWidth = width
      ..strokeCap = StrokeCap.round,
  );
  void oval(Rect rect, Color color) =>
      canvas.drawOval(rect, Paint()..color = color);
  void path(Path shape, Color color) =>
      canvas.drawPath(shape, Paint()..color = color);
  const ink = Color(0xff272d3b);
  const pants = Color(0xff293447);
  oval(const Rect.fromLTWH(-48, -8, 96, 16), const Color(0x280b1320));
  canvas.translate(0, -bob);

  // Trousers have articulated knees and ankles, rather than a sliding silhouette.
  for (final side in [-1.0, 1.0]) {
    final hip = Offset(side * 13, -112);
    final knee = Offset(side * 13 + stride * side * 15, -63);
    final ankle = Offset(side * 13 - stride * side * 25, -14);
    line(hip, knee, ink, 25);
    line(knee, ankle, ink, 21);
    line(hip, knee, pants, 21);
    line(knee, ankle, pants, 17);
    line(
      hip + const Offset(4, 0),
      knee + const Offset(4, 0),
      const Color(0xff3a465b),
      2,
    );
    final shoe = Path()
      ..moveTo(ankle.dx - 11, -17)
      ..lineTo(ankle.dx + 9, -17)
      ..quadraticBezierTo(ankle.dx + 15, -10, ankle.dx + 25, -8)
      ..quadraticBezierTo(ankle.dx + 30, -1, ankle.dx + 22, 0)
      ..lineTo(ankle.dx - 12, 0)
      ..close();
    path(shoe, const Color(0xff192132));
    line(
      Offset(ankle.dx - 9, -3),
      Offset(ankle.dx + 23, -3),
      const Color(0xffcad0d7),
      3,
    );
    for (var i = 0; i < 3; i++) {
      line(
        Offset(ankle.dx + 5 + i * 3, -13.0 + i),
        Offset(ankle.dx + 10 + i * 3, -10.0 + i),
        const Color(0xffbcc4cc),
        1.5,
      );
    }
  }

  // Tailored jacket, visible undershirt, collar, pocket and seams.
  final torso = Path()
    ..moveTo(-15, -218)
    ..quadraticBezierTo(-33, -214, -35, -195)
    ..lineTo(-29, -119)
    ..quadraticBezierTo(0, -108, 29, -119)
    ..lineTo(35, -195)
    ..quadraticBezierTo(28, -216, 15, -218)
    ..close();
  path(torso, ink);
  canvas.save();
  canvas.clipPath(torso);
  canvas.drawRect(
    const Rect.fromLTWH(-35, -218, 70, 110),
    Paint()
      ..shader = LinearGradient(
        colors: [
          Color.lerp(colors.coat, Colors.white, .15)!,
          colors.coat,
          Color.lerp(colors.coat, Colors.black, .2)!,
        ],
      ).createShader(const Rect.fromLTWH(-35, -218, 70, 110)),
  );
  path(
    Path()
      ..moveTo(-13, -217)
      ..lineTo(14, -217)
      ..lineTo(8, -129)
      ..lineTo(-8, -129)
      ..close(),
    const Color(0xfff3ede3),
  );
  line(
    const Offset(-15, -214),
    const Offset(-9, -174),
    ink.withValues(alpha: .35),
    2,
  );
  line(
    const Offset(15, -214),
    const Offset(9, -174),
    ink.withValues(alpha: .35),
    2,
  );
  line(
    const Offset(-26, -142),
    const Offset(-12, -146),
    ink.withValues(alpha: .45),
    2,
  );
  line(
    const Offset(12, -146),
    const Offset(26, -142),
    ink.withValues(alpha: .45),
    2,
  );
  line(
    const Offset(-26, -122),
    const Offset(26, -122),
    ink.withValues(alpha: .3),
    2,
  );
  canvas.restore();

  // Left arm rests at the side or joins the phone, keyboard, or stop gesture.
  final leftElbow = pose == StoryPose.typing
      ? const Offset(-43, -165)
      : Offset(-40 - stride * 6, -165);
  final leftHand = switch (pose) {
    StoryPose.typing => Offset(28 + math.sin(progress * 24) * 2, -153),
    StoryPose.reading => Offset.lerp(
      const Offset(-35, -123),
      const Offset(25, -168),
      t,
    )!,
    StoryPose.stopping => const Offset(-59, -217),
    _ => Offset(-34 + stride * 10, -119),
  };
  final rightHand = switch (pose) {
    StoryPose.calling => Offset.lerp(
      const Offset(33, -125),
      const Offset(30, -240),
      t,
    )!,
    StoryPose.reading => Offset.lerp(
      const Offset(30, -125),
      const Offset(52, -174),
      t,
    )!,
    StoryPose.typing => Offset(60, -151 + math.sin(progress * 28) * 2),
    StoryPose.pointing => Offset.lerp(
      const Offset(34, -130),
      const Offset(96, -196),
      t,
    )!,
    StoryPose.stopping => const Offset(53, -220),
    StoryPose.relieved => Offset.lerp(
      const Offset(33, -130),
      const Offset(12, -193),
      t,
    )!,
    StoryPose.walking => Offset(33 - stride * 12, -120),
  };
  final rightElbow = switch (pose) {
    StoryPose.calling => const Offset(58, -180),
    StoryPose.pointing => const Offset(61, -181),
    StoryPose.reading || StoryPose.typing => const Offset(51, -151),
    _ => Offset(40 + stride * 6, -165),
  };
  void arm(Offset shoulder, Offset elbow, Offset hand) {
    line(shoulder, elbow, ink, 23);
    line(shoulder, elbow, colors.coat, 20);
    final cuff = Offset.lerp(elbow, hand, .70)!;
    line(elbow, cuff, colors.coat, 18);
    line(cuff, hand, colors.skin, 12);
    line(cuff, Offset.lerp(cuff, hand, .12)!, const Color(0xffdfe3e8), 13);
    oval(Rect.fromCenter(center: hand, width: 14, height: 19), colors.skin);
    for (var i = 0; i < 3; i++) {
      line(
        hand + Offset(-4 + i * 3, -2),
        hand + Offset(-4 + i * 3, 5),
        colors.skin.withValues(alpha: .6),
        1,
      );
    }
  }

  arm(const Offset(-26, -202), leftElbow, leftHand);
  arm(const Offset(26, -202), rightElbow, rightHand);

  // Neck, ears, shaded face, stable hair style and expressive eyes.
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      const Rect.fromLTWH(-9, -237, 18, 25),
      const Radius.circular(6),
    ),
    Paint()..color = colors.skin,
  );
  oval(const Rect.fromLTWH(-27, -267, 11, 21), colors.skin);
  oval(const Rect.fromLTWH(17, -267, 11, 21), colors.skin);
  oval(const Rect.fromLTWH(-23, -292, 46, 61), ink);
  canvas.drawOval(
    const Rect.fromLTWH(-22, -291, 44, 59),
    Paint()
      ..shader = LinearGradient(
        colors: [
          Color.lerp(colors.skin, Colors.white, .15)!,
          colors.skin,
          Color.lerp(colors.skin, Colors.black, .12)!,
        ],
      ).createShader(const Rect.fromLTWH(-22, -291, 44, 59)),
  );
  path(
    Path()
      ..moveTo(-23, -259)
      ..cubicTo(-33, -299, 12, -311, 24, -280)
      ..lineTo(21, -257)
      ..lineTo(17, -278)
      ..quadraticBezierTo(-2, -269, -13, -282)
      ..lineTo(-19, -257)
      ..close(),
    colors.hair,
  );
  for (var i = 0; i < 4; i++) {
    line(
      Offset(-16 + i * 7, -288),
      Offset(-8 + i * 7, -283),
      Colors.white.withValues(alpha: .10),
      1,
    );
  }
  final blink = progress > .61 && progress < .64;
  for (final side in [-1.0, 1.0]) {
    final x = side * 9;
    final browY = worried ? -273 + side * 2 : -271.0;
    line(
      Offset(x - 5, browY),
      Offset(x + 5, browY + (worried ? -side * 3 : 0)),
      colors.hair,
      2.4,
    );
    if (blink) {
      line(Offset(x - 4, -265), Offset(x + 4, -265), ink, 1.7);
    } else {
      oval(
        Rect.fromCenter(
          center: Offset(x, -264),
          width: 9,
          height: worried ? 6.5 : 5.5,
        ),
        const Color(0xfff5eee8),
      );
      oval(
        Rect.fromCircle(center: Offset(x + 1, -264), radius: 2.4),
        const Color(0xff3c302b),
      );
      oval(
        Rect.fromCircle(center: Offset(x + 1.6, -264.8), radius: .8),
        Colors.white,
      );
    }
  }
  path(
    Path()
      ..moveTo(1, -261)
      ..lineTo(4, -253)
      ..lineTo(0, -252),
    colors.skin.withValues(alpha: .6),
  );
  final mouth = Path()
    ..moveTo(-6, -245)
    ..quadraticBezierTo(
      0,
      worried
          ? -249
          : pose == StoryPose.relieved
          ? -238
          : -242,
      6,
      -245,
    );
  canvas.drawPath(
    mouth,
    Paint()
      ..color = const Color(0xff73453d)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.8
      ..strokeCap = StrokeCap.round,
  );

  if (pose == StoryPose.reading || pose == StoryPose.calling) {
    canvas.save();
    canvas.translate(rightHand.dx + 1, rightHand.dy - 8);
    canvas.rotate(pose == StoryPose.calling ? -.12 : .13);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-9, -16, 18, 33),
        const Radius.circular(4),
      ),
      Paint()..color = const Color(0xff192235),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(-6, -12, 12, 23),
        const Radius.circular(2),
      ),
      Paint()..color = const Color(0xffa9d9ea),
    );
    line(const Offset(-2, 14), const Offset(3, 14), const Color(0xff78869b), 1);
    oval(Rect.fromCircle(center: const Offset(-8, 4), radius: 3), colors.skin);
    canvas.restore();
  }
  canvas.restore();
}
