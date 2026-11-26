import 'dart:math' as math;

import 'package:flutter/material.dart';

/// A fictional message, not an analyzer response. Motion stops after one pass.
class HomePreviewScene extends StatefulWidget {
  const HomePreviewScene({super.key});
  @override
  State<HomePreviewScene> createState() => _HomePreviewSceneState();
}

class _HomePreviewSceneState extends State<HomePreviewScene>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 9),
  );
  bool _reduceMotion = false;
  bool _initialized = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final reduce = MediaQuery.disableAnimationsOf(context);
    if (!_initialized || reduce != _reduceMotion) {
      _reduceMotion = reduce;
      _initialized = true;
      if (reduce) {
        _motion.value = 1;
      } else {
        _motion.forward(from: 0);
      }
    }
  }

  @override
  void dispose() {
    _motion.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ConstrainedBox(
    constraints: const BoxConstraints(maxWidth: 490),
    child: AnimatedBuilder(
      animation: _motion,
      builder: (context, _) {
        final phase = _motion.value;
        final highlighted = phase >= .34;
        return Stack(
          children: [
            Positioned.fill(
              child: ExcludeSemantics(
                child: CustomPaint(painter: _OrbitPainter(phase)),
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
              child: Column(
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.end,
                    children: [
                      if (!_reduceMotion)
                        IconButton(
                          key: const Key('home-motion-control'),
                          tooltip: _motion.isCompleted
                              ? 'Replay message animation'
                              : (_motion.isAnimating
                                    ? 'Pause message animation'
                                    : 'Play message animation'),
                          onPressed: () {
                            setState(() {
                              if (_motion.isCompleted) {
                                _motion.forward(from: 0);
                              } else if (_motion.isAnimating) {
                                _motion.stop();
                              } else {
                                _motion.forward();
                              }
                            });
                          },
                          icon: Icon(
                            _motion.isCompleted
                                ? Icons.replay
                                : (_motion.isAnimating
                                      ? Icons.pause
                                      : Icons.play_arrow),
                            color: const Color(0xffb9c4d7),
                          ),
                        ),
                    ],
                  ),
                  Transform.translate(
                    offset: Offset(
                      0,
                      _reduceMotion ? 0 : -4 * math.sin(phase * math.pi),
                    ),
                    child: Semantics(
                      container: true,
                      label:
                          'A sample message: Your school account closes in 10 minutes. Send your password to keep it open.',
                      child: ExcludeSemantics(
                        child: Container(
                          key: const Key('home-message-phone'),
                          constraints: const BoxConstraints(maxWidth: 350),
                          margin: const EdgeInsets.symmetric(horizontal: 14),
                          padding: const EdgeInsets.all(8),
                          decoration: BoxDecoration(
                            color: const Color(0xff718199),
                            borderRadius: BorderRadius.circular(38),
                            boxShadow: const [
                              BoxShadow(
                                color: Color(0x44000000),
                                blurRadius: 40,
                                offset: Offset(0, 20),
                              ),
                            ],
                          ),
                          child: Container(
                            padding: const EdgeInsets.fromLTRB(22, 18, 22, 20),
                            decoration: BoxDecoration(
                              color: const Color(0xfff2f5fa),
                              borderRadius: BorderRadius.circular(30),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                ExcludeSemantics(
                                  child: Row(
                                    mainAxisAlignment:
                                        MainAxisAlignment.spaceBetween,
                                    children: [
                                      const Text(
                                        '9:41',
                                        style: TextStyle(
                                          fontSize: 16,
                                          fontWeight: FontWeight.w600,
                                          color: Color(0xff172137),
                                        ),
                                      ),
                                      Container(
                                        width: 48,
                                        height: 19,
                                        decoration: BoxDecoration(
                                          color: const Color(0xff172137),
                                          borderRadius: BorderRadius.circular(
                                            15,
                                          ),
                                        ),
                                      ),
                                      const Icon(
                                        Icons.battery_full,
                                        size: 21,
                                        color: Color(0xff172137),
                                      ),
                                    ],
                                  ),
                                ),
                                const SizedBox(height: 28),
                                const Row(
                                  children: [
                                    Icon(
                                      Icons.sms_outlined,
                                      color: Color(0xff3c5273),
                                    ),
                                    SizedBox(width: 10),
                                    Expanded(
                                      child: Text(
                                        'A message arrives',
                                        style: TextStyle(
                                          fontSize: 18,
                                          fontWeight: FontWeight.w600,
                                          color: Color(0xff172137),
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                                const SizedBox(height: 24),
                                Container(
                                  padding: const EdgeInsets.all(19),
                                  decoration: BoxDecoration(
                                    color: const Color(0xffe0e6ef),
                                    borderRadius: BorderRadius.circular(18),
                                  ),
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      const Text(
                                        'Your school account closes in 10 minutes.',
                                        style: TextStyle(
                                          fontSize: 20,
                                          height: 1.4,
                                          color: Color(0xff172137),
                                        ),
                                      ),
                                      const SizedBox(height: 12),
                                      Container(
                                        key: const Key('home-highlighted-clue'),
                                        padding: const EdgeInsets.symmetric(
                                          vertical: 5,
                                          horizontal: 6,
                                        ),
                                        decoration: BoxDecoration(
                                          color: highlighted
                                              ? const Color(0xffffd56a)
                                              : Colors.transparent,
                                          borderRadius: BorderRadius.circular(
                                            5,
                                          ),
                                        ),
                                        child: const Text(
                                          'Send your password',
                                          style: TextStyle(
                                            fontSize: 20,
                                            height: 1.3,
                                            color: Color(0xff172137),
                                            fontWeight: FontWeight.w700,
                                          ),
                                        ),
                                      ),
                                      const Text(
                                        'to keep it open.',
                                        style: TextStyle(
                                          fontSize: 20,
                                          height: 1.4,
                                          color: Color(0xff172137),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                                const SizedBox(height: 30),
                                Center(
                                  child: Container(
                                    width: 95,
                                    height: 5,
                                    decoration: BoxDecoration(
                                      color: const Color(0xff64748b),
                                      borderRadius: BorderRadius.circular(3),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 18),
                  // Keep a complete equivalent in the accessibility tree. The
                  // visual reveal never makes a screen reader chase animation.
                  Semantics(
                    label:
                        'The clue: A password request. Do not send it. Ask your school through a contact you already know.',
                    child: ExcludeSemantics(
                      child: Opacity(
                        opacity: phase >= .56 ? 1 : 0,
                        child: Container(
                          key: const Key('home-clue-explanation'),
                          padding: const EdgeInsets.all(20),
                          decoration: BoxDecoration(
                            color: const Color(0xffb7d3ff),
                            borderRadius: BorderRadius.circular(16),
                          ),
                          child: const Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Icon(
                                Icons.search,
                                color: Color(0xff132645),
                                size: 28,
                              ),
                              SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      'The clue: a password request.',
                                      style: TextStyle(
                                        fontSize: 19,
                                        fontWeight: FontWeight.w700,
                                        color: Color(0xff132645),
                                      ),
                                    ),
                                    SizedBox(height: 8),
                                    Text(
                                      'Don’t send it. Ask your school through a contact you already know.',
                                      style: TextStyle(
                                        fontSize: 18,
                                        height: 1.4,
                                        color: Color(0xff132645),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        );
      },
    ),
  );
}

class _OrbitPainter extends CustomPainter {
  const _OrbitPainter(this.phase);
  final double phase;
  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width * .5, size.height * .43);
    final radius = size.width * .53;
    canvas.drawCircle(
      center,
      radius,
      Paint()
        ..shader = const RadialGradient(
          colors: [Color(0xff264f90), Color(0x00264f90)],
        ).createShader(Rect.fromCircle(center: center, radius: radius)),
    );
    final orbit = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1
      ..color = const Color(0xff3b5271);
    for (var i = 0; i < 3; i++) {
      canvas.drawOval(
        Rect.fromCenter(
          center: center,
          width: size.width * (1.0 + i * .16),
          height: size.height * (.52 + i * .08),
        ),
        orbit,
      );
    }
    final angle = -.7 + phase * .12;
    canvas.drawCircle(
      center + Offset(math.cos(angle) * radius, math.sin(angle) * radius),
      9,
      Paint()..color = const Color(0xffffb4d6),
    );
    canvas.drawCircle(
      Offset(size.width * .06, size.height * .53),
      6,
      Paint()..color = const Color(0xffffd56a),
    );
  }

  @override
  bool shouldRepaint(_OrbitPainter oldDelegate) => phase != oldDelegate.phase;
}
