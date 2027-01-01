import 'dart:math' as math;

import 'package:flutter/material.dart';

/// Byte's idle flight is local. Tap, hover or use the keyboard to get a tip.
class ByteHero extends StatefulWidget {
  const ByteHero({super.key});

  @override
  State<ByteHero> createState() => _ByteHeroState();
}

class _ByteHeroState extends State<ByteHero> with SingleTickerProviderStateMixin {
  late final AnimationController _flight = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 4800),
  );
  static const tips = [
    'Hi, I’m Byte! Try the daily challenge below.',
    'A familiar logo can be copied. Check the sender.',
    'Open your usual app to check an unexpected alert.',
    'Keep sign-in codes to yourself.',
  ];
  int _tip = -1;
  bool _hover = false;
  bool _focused = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _flight.reset();
    } else if (!_flight.isAnimating) {
      _flight.repeat();
    }
  }

  @override
  void dispose() {
    _flight.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final still = MediaQuery.disableAnimationsOf(context);
    final time = still ? Duration.zero : const Duration(milliseconds: 250);
    return Semantics(
      button: true,
      label: 'Ask Byte the Cyber Cat for a tip',
      child: InkWell(
        key: const Key('ask-byte'),
        hoverColor: Colors.transparent,
        splashColor: Colors.transparent,
        highlightColor: Colors.transparent,
        focusColor: Colors.transparent,
        borderRadius: BorderRadius.circular(40),
        onTap: () => setState(() {
          _tip = _tip == tips.length - 1 ? -1 : _tip + 1;
        }),
        onHover: (value) => setState(() => _hover = value),
        onFocusChange: (value) => setState(() => _focused = value),
        child: DecoratedBox(
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(40),
            border: _focused ? Border.all(color: const Color(0xffffd56a)) : null,
          ),
          child: Stack(
            alignment: Alignment.center,
            clipBehavior: Clip.none,
            children: [
              const Positioned.fill(child: CustomPaint(painter: _Orbit())),
              FractionallySizedBox(
                widthFactor: .87,
                child: AnimatedRotation(
                  turns: !still && (_hover || _tip >= 0) ? .014 : 0,
                  duration: time,
                  child: AnimatedBuilder(
                    animation: _flight,
                    child: const Image(
                      image: ExactAssetImage('assets/home/byte.webp'),
                      fit: BoxFit.contain,
                      excludeFromSemantics: true,
                      filterQuality: FilterQuality.medium,
                    ),
                    builder: (context, child) {
                      final t = _flight.value;
                      final blink = (1 - (t - .66).abs() * 42).clamp(0.0, 1.0);
                      return Transform.translate(
                        offset: Offset(0, math.sin(t * 2 * math.pi) * 5),
                        child: AspectRatio(
                          aspectRatio: 4 / 3,
                          child: CustomPaint(
                            foregroundPainter: blink > 0 ? _Blink(blink) : null,
                            child: child,
                          ),
                        ),
                      );
                    },
                  ),
                ),
              ),
              if (_tip >= 0)
                Align(
                  alignment: Alignment.bottomCenter,
                  child: Semantics(
                    liveRegion: true,
                    child: Container(
                      constraints: const BoxConstraints(maxWidth: 350),
                      decoration: BoxDecoration(
                        color: const Color(0xffe3f2ff),
                        borderRadius: BorderRadius.circular(18),
                        boxShadow: const [BoxShadow(blurRadius: 16, color: Colors.black38)],
                      ),
                      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 11),
                      child: Text(
                        tips[_tip],
                        textAlign: TextAlign.center,
                        style: const TextStyle(color: Color(0xff101c33), fontSize: 16, fontWeight: FontWeight.w600),
                      ),
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _Blink extends CustomPainter {
  const _Blink(this.amount);
  final double amount;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.scale(size.width / 1448, size.height / 1086);
    for (final eye in const [Offset(734, 543), Offset(953, 474)]) {
      canvas.save();
      canvas.translate(eye.dx, eye.dy);
      canvas.rotate(-.32);
      final height = 94 * amount;
      final paint = Paint()..color = const Color(0xff05132b);
      for (final side in [-1, 1]) {
        canvas.drawRRect(
          RRect.fromRectAndRadius(
            Rect.fromCenter(center: Offset(0, side * (98 - height / 2)), width: 102, height: height),
            const Radius.circular(15),
          ),
          paint,
        );
      }
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_Blink oldDelegate) => amount != oldDelegate.amount;
}

class _Orbit extends CustomPainter {
  const _Orbit();
  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width, h = size.height;
    final center = Offset(w * .52, h * .5);
    final ring = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1
      ..color = const Color(0x332e8cfd);
    canvas.save();
    canvas.translate(center.dx, center.dy);
    canvas.rotate(-.33);
    canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: w * 1.09, height: h * .62), ring);
    ring.color = const Color(0x183492ff);
    canvas.drawOval(Rect.fromCenter(center: Offset.zero, width: w * 1.18, height: h * .74), ring);
    canvas.restore();
    void glint(double x, double y, double r, int color) {
      final p = Path()
        ..moveTo(0, -r)
        ..quadraticBezierTo(r * .11, -r * .12, r * .82, 0)
        ..quadraticBezierTo(r * .11, r * .12, 0, r)
        ..quadraticBezierTo(-r * .11, r * .12, -r * .82, 0)
        ..quadraticBezierTo(-r * .11, -r * .12, 0, -r);
      canvas.drawPath(p.shift(Offset(w * x, h * y)), Paint()..color = Color(color));
    }
    glint(.21, .22, 12, 0xffffda78);
    glint(.915, .285, 15, 0xff7bcdff);
    glint(.46, .86, 9, 0xff7caeff);
    glint(.07, .48, 6, 0xff94abff);
    glint(.345, .135, 6, 0xff82eafe);
    glint(.96, .735, 7, 0xffff9bcb);
    for (final p in const [Offset(.115,.35), Offset(.27,.115), Offset(.87,.15),
      Offset(.34,.91), Offset(.99,.5), Offset(.89,.85), Offset(.5,.15)]) {
      canvas.drawCircle(Offset(w * p.dx, h * p.dy), 2, Paint()..color = const Color(0xff629dff));
    }
  }

  @override
  bool shouldRepaint(_Orbit oldDelegate) => false;
}
