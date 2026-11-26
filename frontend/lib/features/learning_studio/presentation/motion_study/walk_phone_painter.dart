import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'walk_phone_appearance.dart';
import 'walk_phone_motion.dart';

enum WalkPhoneReaction { neutral, concerned, relieved }

/// Side-profile study: depth is expressed by occlusion, not lateral leg crossing.
class WalkPhonePainter extends CustomPainter {
  const WalkPhonePainter(
    this.frame, {
    this.reaction = WalkPhoneReaction.neutral,
    this.reactionProgress = 0,
    this.appearance = WalkPhoneAppearance.original,
    this.showRoom = true,
    this.speaking = 0,
    this.upperBodyLean = 0,
  });
  final WalkPhoneFrame frame;
  final WalkPhoneReaction reaction;
  final double reactionProgress;
  final WalkPhoneAppearance appearance;
  final bool showRoom;
  final double speaking;
  final double upperBodyLean;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    final scale = math.min(size.width / 760, size.height / 470);
    canvas.translate(
      (size.width - 760 * scale) / 2,
      (size.height - 470 * scale) / 2,
    );
    canvas.scale(scale);
    if (showRoom) _room(canvas);
    final feetCenter = (frame.nearLeg.tip + frame.farLeg.tip) / 2;
    canvas.drawOval(
      Rect.fromCenter(
        center: Offset(feetCenter.dx + 4, 423),
        width: 110,
        height: 12,
      ),
      Paint()
        ..color = const Color(0x180f2335)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 5),
    );
    void lean() {
      canvas.translate(frame.pelvis.dx, frame.pelvis.dy);
      canvas.rotate(upperBodyLean);
      canvas.translate(-frame.pelvis.dx, -frame.pelvis.dy);
    }

    canvas.save();
    lean();
    _arm(canvas, frame.farArm, far: true);
    canvas.restore();
    _leg(canvas, frame.farLeg, far: true);
    _leg(canvas, frame.nearLeg, far: false);
    canvas.save();
    lean();
    _body(canvas);
    _head(canvas);
    canvas.save();
    if (frame.poseSeconds >= 5.7 && frame.poseSeconds < 7.5) {
      // Hand passes behind the trouser pocket face, not over the fabric. The
      // same occlusion plane reveals it continuously as the phone is lifted.
      final pocket = Path()
        ..addRect(
          Rect.fromLTWH(frame.pelvis.dx + 4, frame.pelvis.dy + 4, 23, 40),
        );
      canvas.clipPath(
        Path.combine(
          PathOperation.difference,
          Path()..addRect(const Rect.fromLTWH(0, 0, 760, 470)),
          pocket,
        ),
      );
    }
    _arm(canvas, frame.nearArm, far: false);
    _handAndPhone(canvas);
    canvas.restore();
    canvas.restore();
    canvas.restore();
  }

  void _room(Canvas c) {
    c.drawRect(
      const Rect.fromLTWH(0, 0, 760, 470),
      Paint()..color = const Color(0xffe9e5dc),
    );
    c.drawRect(
      const Rect.fromLTWH(0, 0, 760, 384),
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xfff5f1e8), Color(0xffdcded8)],
        ).createShader(const Rect.fromLTWH(0, 0, 760, 384)),
    );
    // Window, sill and soft daylight: scenery stays subordinate to the actor.
    _round(
      c,
      const Rect.fromLTWH(57, 49, 192, 201),
      const Color(0xffc2c7c3),
      3,
    );
    _round(
      c,
      const Rect.fromLTWH(65, 57, 176, 185),
      const Color(0xfff9faf5),
      2,
    );
    c.drawRect(
      const Rect.fromLTWH(71, 63, 164, 173),
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xffa5c6ce), Color(0xffdfebe2)],
        ).createShader(const Rect.fromLTWH(71, 63, 164, 173)),
    );
    c.save();
    c.clipRect(const Rect.fromLTWH(71, 63, 164, 173));
    for (var i = 0; i < 5; i++) {
      c.drawOval(
        Rect.fromLTWH(75 + i * 30, 175 + (i % 2) * 12, 60, 90),
        Paint()..color = const Color(0xffaac2b2),
      );
    }
    c.restore();
    _line(
      c,
      const Offset(151, 60),
      const Offset(151, 240),
      const Color(0xfff5f3eb),
      7,
    );
    _line(
      c,
      const Offset(69, 149),
      const Offset(239, 149),
      const Color(0xfff5f3eb),
      7,
    );
    _round(
      c,
      const Rect.fromLTWH(48, 244, 210, 12),
      const Color(0xfff8f4ea),
      2,
    );
    // One framed print and a sideboard give a stable scale reference.
    _round(
      c,
      const Rect.fromLTWH(562, 73, 94, 110),
      const Color(0xff6e6256),
      2,
    );
    _round(
      c,
      const Rect.fromLTWH(567, 78, 84, 100),
      const Color(0xfff5ecdf),
      1,
    );
    c.drawCircle(
      const Offset(609, 119),
      23,
      Paint()..color = const Color(0xffbd9270),
    );
    c.drawPath(
      Path()
        ..moveTo(575, 167)
        ..lineTo(600, 126)
        ..lineTo(641, 167)
        ..close(),
      Paint()..color = const Color(0xff597c7c),
    );
    _line(
      c,
      const Offset(0, 382),
      const Offset(760, 382),
      const Color(0xffc4c4bb),
      2,
    );
    c.drawRect(
      const Rect.fromLTWH(0, 384, 760, 86),
      Paint()..color = const Color(0xffc7b296),
    );
    for (var i = 0; i < 4; i++) {
      _line(
        c,
        Offset(0, 401 + i * 24),
        Offset(760, 401 + i * 24),
        const Color(0x2878583e),
        1,
      );
    }
    for (var i = 0; i < 6; i++) {
      _line(
        c,
        Offset(i * 174 - 75, 384),
        Offset(i * 205 - 119, 470),
        const Color(0x2878583e),
        1,
      );
    }
    _round(
      c,
      const Rect.fromLTWH(548, 310, 154, 80),
      const Color(0xff8c715a),
      3,
    );
    _round(
      c,
      const Rect.fromLTWH(542, 301, 166, 12),
      const Color(0xffa48b70),
      3,
    );
    _line(
      c,
      const Offset(625, 319),
      const Offset(625, 383),
      const Color(0xff745e4c),
      1,
    );
    _line(
      c,
      const Offset(614, 343),
      const Offset(614, 355),
      const Color(0xffd5c3a2),
      3,
    );
    _line(
      c,
      const Offset(636, 343),
      const Offset(636, 355),
      const Color(0xffd5c3a2),
      3,
    );
    _line(
      c,
      const Offset(559, 389),
      const Offset(559, 407),
      const Color(0xff6e5849),
      6,
    );
    _line(
      c,
      const Offset(691, 389),
      const Offset(691, 407),
      const Color(0xff6e5849),
      6,
    );
    _round(
      c,
      const Rect.fromLTWH(651, 277, 30, 25),
      const Color(0xffd7cbb9),
      4,
    );
    for (var i = 0; i < 5; i++) {
      final tip = Offset(641 + i * 11, 243 + (i % 2) * 17);
      _line(c, const Offset(666, 284), tip, const Color(0xff536956), 2);
      c.drawOval(
        Rect.fromCenter(center: tip, width: 12, height: 25),
        Paint()..color = const Color(0xff6b8369),
      );
    }
  }

  void _leg(Canvas c, JointChain leg, {required bool far}) {
    final color = far
        ? (appearance == WalkPhoneAppearance.original
              ? const Color(0xff2c3741)
              : Color.lerp(appearance.trousers, Colors.black, .18)!)
        : appearance.trousers;
    _taper(c, leg.root, leg.joint, 16, 11.5, color);
    _taper(c, leg.joint, leg.tip, 11.5, 7, color);
    _line(
      c,
      leg.root + const Offset(5, 8),
      leg.joint + const Offset(5, 0),
      const Color(0x186f8595),
      1.5,
    );
    _line(
      c,
      leg.joint + const Offset(5, 0),
      leg.tip + const Offset(4, -7),
      const Color(0x186f8595),
      1.5,
    );
    final a = leg.tip;
    // Shoe follows the ankle, including toe clearance in the swing phase.
    c.save();
    c.translate(a.dx, a.dy);
    final shoe = Path()
      ..moveTo(-8, -4)
      ..lineTo(7, -4)
      ..quadraticBezierTo(12, 3, 24, 4)
      ..quadraticBezierTo(29, 6, 27, 11)
      ..lineTo(-9, 11)
      ..quadraticBezierTo(-12, 4, -8, -4)
      ..close();
    c.drawPath(
      shoe,
      Paint()..color = far ? const Color(0xff343c45) : const Color(0xff434c56),
    );
    _line(
      c,
      const Offset(-8, 10),
      const Offset(26, 10),
      const Color(0xffe0dbd0),
      3,
    );
    _line(
      c,
      const Offset(3, 0),
      const Offset(11, 2),
      const Color(0xffb6b7b4),
      1.2,
    );
    _line(
      c,
      const Offset(7, 2),
      const Offset(15, 4),
      const Color(0xffb6b7b4),
      1.2,
    );
    c.restore();
  }

  void _body(Canvas c) {
    c.save();
    c.translate(frame.pelvis.dx, frame.pelvis.dy);
    // A shaped side-profile torso, with shoulder, chest, waist and hip contours.
    final body = Path()
      ..moveTo(-8, -110)
      ..cubicTo(-21, -104, -25, -87, -24, -65)
      ..quadraticBezierTo(-25, -31, -23, -5)
      ..quadraticBezierTo(-3, 5, 20, -2)
      ..quadraticBezierTo(14, -21, 17, -42)
      ..cubicTo(27, -62, 25, -81, 15, -99)
      ..lineTo(9, -110)
      ..close();
    c.drawPath(
      body,
      Paint()
        ..shader = LinearGradient(
          colors: [
            appearance.shirtShade,
            appearance.shirt,
            appearance.shirtLight,
          ],
        ).createShader(const Rect.fromLTWH(-26, -110, 52, 112)),
    );
    _line(
      c,
      const Offset(-21, -7),
      const Offset(17, -5),
      const Color(0xff27465f),
      2,
    );
    _line(
      c,
      const Offset(16, -84),
      const Offset(12, -18),
      const Color(0xff7796ac),
      1,
    );
    for (var y = -76; y < -15; y += 17) {
      c.drawCircle(
        Offset(15, y.toDouble()),
        1.3,
        Paint()..color = const Color(0xffcad3d6),
      );
    }
    c.drawPath(
      Path()
        ..moveTo(-5, -108)
        ..lineTo(4, -96)
        ..lineTo(13, -105)
        ..lineTo(9, -112)
        ..close(),
      Paint()..color = const Color(0xff7090a7),
    );
    _line(
      c,
      const Offset(12, 3),
      const Offset(3, 19),
      const Color(0xff84909a),
      1.2,
    );
    // The actual pocket opening is next to the hand's authored extraction path.
    _line(
      c,
      const Offset(5, -3),
      const Offset(15, 5),
      const Color(0xff202e3c),
      2.4,
    );
    c.restore();
  }

  void _head(Canvas c) {
    c.save();
    c.translate(frame.neck.dx, frame.neck.dy);
    // Head nod and eye direction occur after the phone is lifted.
    c.rotate(.34 * frame.lookDown);
    final skin = appearance.skin;
    final emotion = reactionProgress.clamp(0.0, 1.0);
    final worried = reaction == WalkPhoneReaction.concerned ? emotion : 0.0;
    if (appearance.hairStyle == CharacterHair.ponytail ||
        appearance.hairStyle == CharacterHair.bun ||
        appearance.hairStyle == CharacterHair.bob) {
      c.drawPath(
        Path()
          ..moveTo(-13, -54)
          ..cubicTo(-32, -49, -29, -20, -23, -8)
          ..quadraticBezierTo(-7, -5, -9, -25)
          ..close(),
        Paint()..color = appearance.hair,
      );
      if (appearance.hairStyle == CharacterHair.ponytail) {
        c.drawPath(
          Path()
            ..moveTo(-18, -48)
            ..cubicTo(-43, -38, -21, -5, -35, 12)
            ..quadraticBezierTo(-13, 5, -15, -24)
            ..close(),
          Paint()..color = appearance.hair,
        );
      } else if (appearance.hairStyle == CharacterHair.bun) {
        c.drawCircle(
          const Offset(-23, -52),
          12,
          Paint()..color = appearance.hair,
        );
      }
    }
    c.drawPath(
      Path()
        ..moveTo(-7, -22)
        ..lineTo(9, -22)
        ..lineTo(10, 2)
        ..quadraticBezierTo(0, 7, -8, 0)
        ..close(),
      Paint()..color = appearance.skinShade,
    );
    final face = Path()
      ..moveTo(-14, -43)
      ..cubicTo(-13, -60, 6, -62, 16, -51)
      ..quadraticBezierTo(22, -44, 20, -35)
      ..lineTo(26, -26)
      ..quadraticBezierTo(27, -23, 20, -22)
      ..lineTo(21, -16)
      ..quadraticBezierTo(16, -7, 6, -9)
      ..quadraticBezierTo(-5, -11, -10, -23)
      ..close();
    c.drawPath(face, Paint()..color = skin);
    c.drawPath(
      appearance.hairStyle == CharacterHair.cropped
          ? (Path()
              ..moveTo(-14, -28)
              ..cubicTo(-22, -52, -6, -64, 13, -54)
              ..quadraticBezierTo(23, -49, 20, -43)
              ..lineTo(1, -45)
              ..lineTo(-5, -26)
              ..close())
          : (Path()
              ..moveTo(-14, -28)
              ..cubicTo(-25, -56, -8, -69, 13, -59)
              ..quadraticBezierTo(24, -53, 20, -43)
              ..lineTo(7, -47)
              ..quadraticBezierTo(0, -48, -2, -32)
              ..lineTo(-6, -24)
              ..lineTo(-14, -28)
              ..close()),
      Paint()..color = appearance.hair,
    );
    if (appearance.hairStyle == CharacterHair.curls) {
      for (var i = 0; i < 9; i++) {
        final a = math.pi + i * math.pi / 9;
        c.drawCircle(
          Offset(-1 + 19 * math.cos(a), -43 + 18 * math.sin(a)),
          6.5,
          Paint()..color = appearance.hair,
        );
      }
    }
    for (var i = 0; i < 3; i++) {
      c.drawPath(
        Path()
          ..moveTo(-15 + i * 4, -48)
          ..quadraticBezierTo(-5 + i * 5, -60, 12 + i * 2, -50),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1
          ..color = const Color(0xff49403a),
      );
    }
    c.drawOval(const Rect.fromLTWH(-8, -34, 12, 16), Paint()..color = skin);
    c.drawPath(
      Path()
        ..moveTo(-4, -29)
        ..quadraticBezierTo(3, -33, -1, -23),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.2
        ..color = appearance.skinShade,
    );
    _line(
      c,
      Offset(10, -37 - 2 * worried),
      Offset(18, -36 + worried),
      appearance.hair,
      1.8,
    );
    if (frame.blink) {
      _line(
        c,
        const Offset(10, -32),
        const Offset(18, -31),
        const Color(0xff443027),
        1.1,
      );
    } else {
      c.drawOval(
        const Rect.fromLTWH(10, -34, 9, 4.5),
        Paint()..color = const Color(0xfff7eee0),
      );
      c.drawCircle(
        Offset(16.5, -31.8 + frame.lookDown),
        1.8,
        Paint()..color = const Color(0xff342e28),
      );
      c.drawCircle(const Offset(17, -32.4), .5, Paint()..color = Colors.white);
    }
    if (appearance.beard) {
      c.drawPath(
        Path()
          ..moveTo(-1, -22)
          ..quadraticBezierTo(10, -10, 21, -20)
          ..lineTo(21, -15)
          ..quadraticBezierTo(9, -3, -1, -16)
          ..close(),
        Paint()..color = appearance.hair.withValues(alpha: .85),
      );
    }
    if (appearance.glasses) {
      c.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(8, -37, 14, 10),
          const Radius.circular(3),
        ),
        Paint()
          ..color = const Color(0xff293c4a)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.5,
      );
      _line(
        c,
        const Offset(8, -34),
        const Offset(-4, -32),
        const Color(0xff293c4a),
        1.5,
      );
    }
    if (speaking > 0) {
      c.drawOval(
        Rect.fromCenter(
          center: const Offset(19, -17),
          width: 5,
          height: 1 + 3 * speaking.clamp(0, 1),
        ),
        Paint()..color = const Color(0xff50392f),
      );
    } else if (reaction == WalkPhoneReaction.neutral || emotion == 0) {
      _line(
        c,
        const Offset(16, -17),
        const Offset(21, -17.5),
        const Color(0xff764f40),
        1.2,
      );
    } else {
      c.drawPath(
        Path()
          ..moveTo(16, -17)
          ..quadraticBezierTo(
            18.5,
            -17 +
                (reaction == WalkPhoneReaction.relieved
                    ? 3 * emotion
                    : -2 * worried),
            21,
            -17.5,
          ),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.2
          ..color = const Color(0xff764f40),
      );
    }
    _line(
      c,
      const Offset(11, -13),
      const Offset(16, -12),
      const Color(0xffa56c50),
      1,
    );
    c.restore();
  }

  void _arm(Canvas c, JointChain arm, {required bool far}) {
    final fabric = far
        ? (appearance == WalkPhoneAppearance.original
              ? const Color(0xff294b65)
              : appearance.shirtShade)
        : appearance.shirt;
    _taper(c, arm.root, arm.joint, 12, 8.5, fabric);
    final cuff = Offset.lerp(arm.joint, arm.tip, .32)!;
    _taper(c, arm.joint, cuff, 8.5, 7.5, fabric);
    _line(
      c,
      cuff + const Offset(-3, -1),
      cuff + const Offset(3, 1),
      const Color(0xff67889f),
      3,
    );
    _taper(
      c,
      cuff,
      arm.tip,
      6.5,
      4.3,
      far ? appearance.skinShade : appearance.skin,
    );
    if (far) {
      _taper(
        c,
        arm.tip,
        arm.tip + const Offset(1, 10),
        4.5,
        3,
        appearance.skinShade,
      );
    }
  }

  void _handAndPhone(Canvas c) {
    final wrist = frame.nearArm.tip;
    c.save();
    c.translate(wrist.dx, wrist.dy);
    if (frame.phoneVisible) {
      // Clip the WHOLE grip at the pocket opening in world-aligned coordinates,
      // before rotating. Hand and phone emerge together; neither slides through
      // the other or changes its attachment during extraction.
      if (frame.poseSeconds < 7.5) {
        c.clipRect(
          Rect.fromLTRB(-100, -200, 120, frame.pelvis.dy + 4 - wrist.dy),
        );
      }
      c.rotate(frame.handRotation);
      final skin = appearance.skin;
      final palm = Path()
        ..moveTo(-4, 3)
        ..quadraticBezierTo(-3, -4, 5, -9)
        ..quadraticBezierTo(11, -15, 17, -12)
        ..quadraticBezierTo(23, -8, 15, -2)
        ..quadraticBezierTo(8, 6, 1, 6)
        ..close();
      c.save();
      c.translate(WalkPhoneFrame.phoneOffset.dx, WalkPhoneFrame.phoneOffset.dy);
      c.rotate(WalkPhoneFrame.phoneLocalAngle);
      // Only the slim case/edge is visible. A viewer-facing screen made this
      // look like presenting a phone rather than privately reading it.
      _round(
        c,
        const Rect.fromLTWH(-2.5, -27, 5, 35),
        const Color(0xff1d2833),
        1.6,
      );
      _line(
        c,
        const Offset(-1.5, -24),
        const Offset(-1.5, 5),
        const Color(0xff89969d),
        1,
      );
      _line(
        c,
        const Offset(2.5, -14),
        const Offset(2.5, -9),
        const Color(0xff586872),
        1.2,
      );
      c.restore();
      // The near-side palm covers the lower case. Drawing the case over this
      // surface left a dark segment that looked like it pierced the hand.
      c.drawPath(palm, Paint()..color = skin);
      // Fingers curl over the near edge; the thumb rests along the other side.
      // Their coordinates are fixed in the same local grip as the phone.
      for (var i = 0; i < 3; i++) {
        final x = 12.0 + i * 3.5;
        final y = -4.0 - i * 3;
        c.drawPath(
          Path()
            ..moveTo(x - 2, y + 2)
            ..quadraticBezierTo(x + 5, y - 1, x + 1, y - 5),
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeWidth = 3
            ..strokeCap = StrokeCap.round
            ..color = skin,
        );
      }
      c.drawPath(
        Path()
          ..moveTo(2, -1)
          ..quadraticBezierTo(7, -10, 14, -12)
          ..lineTo(18, -15),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 4.5
          ..strokeCap = StrokeCap.round
          ..color = skin,
      );
      _line(
        c,
        const Offset(7, -4),
        const Offset(13, -9),
        appearance.skinShade,
        .8,
      );
    } else {
      final direction = (frame.nearArm.tip - frame.nearArm.joint).direction;
      c.rotate(direction - math.pi / 2);
      _round(c, const Rect.fromLTWH(-4, -1, 8, 12), appearance.skin, 3.5);
      for (var i = 0; i < 3; i++) {
        _line(
          c,
          Offset(-2 + i * 2, 5),
          Offset(-2 + i * 2, 11),
          const Color(0xffa66b4c),
          .6,
        );
      }
    }
    c.restore();
  }

  void _taper(Canvas c, Offset a, Offset b, double ra, double rb, Color color) {
    final d = b - a;
    if (d.distance < .0001) return;
    final normal = Offset(-d.dy, d.dx) / d.distance;
    c.drawPath(
      Path()
        ..moveTo((a + normal * ra).dx, (a + normal * ra).dy)
        ..lineTo((b + normal * rb).dx, (b + normal * rb).dy)
        ..lineTo((b - normal * rb).dx, (b - normal * rb).dy)
        ..lineTo((a - normal * ra).dx, (a - normal * ra).dy)
        ..close(),
      Paint()..color = color,
    );
    c.drawCircle(a, ra, Paint()..color = color);
    c.drawCircle(b, rb, Paint()..color = color);
  }

  void _round(Canvas c, Rect r, Color color, double radius) => c.drawRRect(
    RRect.fromRectAndRadius(r, Radius.circular(radius)),
    Paint()..color = color,
  );

  void _line(Canvas c, Offset a, Offset b, Color color, double width) =>
      c.drawLine(
        a,
        b,
        Paint()
          ..color = color
          ..strokeWidth = width
          ..strokeCap = StrokeCap.round,
      );

  @override
  bool shouldRepaint(WalkPhonePainter oldDelegate) =>
      oldDelegate.frame != frame ||
      oldDelegate.reaction != reaction ||
      oldDelegate.reactionProgress != reactionProgress ||
      oldDelegate.appearance != appearance ||
      oldDelegate.showRoom != showRoom ||
      oldDelegate.speaking != speaking ||
      oldDelegate.upperBodyLean != upperBodyLean;
}
