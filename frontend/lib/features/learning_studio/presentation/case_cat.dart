import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';

enum CaseMood { curious, thinking, happy }

/// Entirely local artwork. Feedback is also provided in words.
class CaseCat extends StatelessWidget {
  const CaseCat({required this.mood, this.size = 104, super.key});

  final CaseMood mood;
  final double size;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      image: true,
      label: 'Byte the Cyber Cat',
      child: AnimatedRotation(
        duration: AppMotion.duration(context, AppMotion.standard),
        curve: AppMotion.curve,
        turns: switch (mood) {
          CaseMood.curious => -0.018,
          CaseMood.thinking => -0.04,
          CaseMood.happy => 0.02,
        },
        child: CustomPaint(
          size: Size.square(size),
          painter: _CatPainter(mood),
        ),
      ),
    );
  }
}

class _CatPainter extends CustomPainter {
  const _CatPainter(this.mood);

  final CaseMood mood;

  @override
  void paint(Canvas canvas, Size size) {
    const shell = Color(0xff90bfff);
    const rim = Color(0xff5683dd);
    const glow = Color(0xff9bffea);
    const highlight = Color(0xffd1e5ff);
    final brush = Paint();
    void rounded(Rect rect, double radius, Color color) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(rect, Radius.circular(radius)),
        brush..color = color,
      );
    }

    void star(double x, double y, double r, Color color) {
      final path = Path()
        ..moveTo(x, y - r)
        ..quadraticBezierTo(x, y, x + r * .8, y)
        ..quadraticBezierTo(x, y, x, y + r)
        ..quadraticBezierTo(x, y, x - r * .8, y)
        ..quadraticBezierTo(x, y, x, y - r)
        ..close();
      canvas.drawPath(path, brush..color = color);
    }

    canvas.save();
    canvas.scale(size.width / 128, size.height / 128);
    final happy = mood == CaseMood.happy;
    final thinking = mood == CaseMood.thinking;
    star(116, 20, happy ? 12 : 9, AppColors.caution);
    star(9, 43, 6, AppColors.learning);
    if (happy) star(51, 12, 6, AppColors.protective);

    for (final flip in [false, true]) {
      canvas.save();
      if (flip) {
        canvas.translate(128, 0);
        canvas.scale(-1, 1);
      }
      final ear = Path()
        ..moveTo(22, 59)
        ..lineTo(20, 27)
        ..quadraticBezierTo(21, 14, 32, 21)
        ..lineTo(57, 42)
        ..close();
      canvas.drawPath(ear, brush..color = shell);
      final inside = Path()
        ..moveTo(29, 48)
        ..lineTo(28, 29)
        ..lineTo(46, 42)
        ..close();
      canvas.drawPath(inside, brush..color = rim);
      canvas.restore();
    }
    rounded(const Rect.fromLTWH(14, 36, 100, 73), 33, rim);
    rounded(const Rect.fromLTWH(14, 34, 100, 68), 33, highlight);
    rounded(const Rect.fromLTWH(14, 38, 100, 65), 32, shell);
    rounded(const Rect.fromLTWH(24, 46, 82, 49), 23, AppColors.canvas);
    final stroke = Paint()
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..color = glow
      ..strokeWidth = 3.5;
    for (final x in [48.0, 82.0]) {
      if (happy) {
        canvas.drawPath(
          Path()
            ..moveTo(x - 7, 70)
            ..quadraticBezierTo(x, 56, x + 7, 70),
          stroke,
        );
      } else {
        final h = thinking && x == 82 ? 11.0 : 19.0;
        rounded(Rect.fromLTWH(x - 5, 67 - h / 2, 10, h), 5, glow);
      }
      final cheek = x < 60 ? x - 6 : x + 6;
      rounded(Rect.fromLTWH(cheek - 5, 80, 10, 4), 2, AppColors.learning);
    }
    if (thinking) {
      canvas.drawCircle(const Offset(65, 80), 3.5, stroke..strokeWidth = 2);
    } else {
      canvas.drawPath(
        Path()
          ..moveTo(60, 77)
          ..quadraticBezierTo(65, 86, 70, 77),
        stroke..strokeWidth = 2.5,
      );
    }
    rounded(const Rect.fromLTWH(25, 97, 26, 18), 10, highlight);
    rounded(
      happy
          ? const Rect.fromLTWH(96, 86, 24, 18)
          : const Rect.fromLTWH(78, 97, 26, 18),
      10,
      highlight,
    );
    canvas.restore();
  }

  @override
  bool shouldRepaint(_CatPainter oldDelegate) => oldDelegate.mood != mood;
}
