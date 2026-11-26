import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../../core/design_system/design_tokens.dart';
import '../professional_character.dart';

enum TeachingScene { message, parcel, code, gift, network, help }

/// Short, silent illustrations. Captions carry all meaning without motion.
/// Identity is fixed; only posture and expression may change.
class LessonMotionScene extends StatefulWidget {
  const LessonMotionScene({
    required this.scene,
    required this.changed,
    required this.description,
    super.key,
  });

  final TeachingScene scene;
  final bool changed;
  final String description;

  @override
  State<LessonMotionScene> createState() => _LessonMotionSceneState();
}

class _LessonMotionSceneState extends State<LessonMotionScene>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 5),
  );
  bool _reduced = false;
  bool _paused = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _reduced = MediaQuery.disableAnimationsOf(context);
    if (_reduced) {
      _motion.value = 1;
    } else if (!_paused && _motion.value == 0) {
      _motion.forward();
    }
  }

  @override
  void didUpdateWidget(LessonMotionScene oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.changed != widget.changed ||
        oldWidget.scene != widget.scene) {
      if (_reduced || _paused) {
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
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Semantics(
        image: true,
        label: widget.description,
        child: ExcludeSemantics(
          child: AspectRatio(
            aspectRatio: 2,
            child: RepaintBoundary(
              child: AnimatedBuilder(
                animation: _motion,
                builder: (context, _) => CustomPaint(
                  painter: _TeachingPainter(
                    scene: widget.scene,
                    changed: widget.changed,
                    progress: _motion.value,
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
      const SizedBox(height: 12),
      Text(widget.description),
      if (!_reduced)
        Wrap(
          spacing: 8,
          children: [
            TextButton.icon(
              key: const Key('closure-motion-pause'),
              onPressed: () {
                setState(() {
                  _paused = !_paused;
                  if (_paused) {
                    _motion.stop();
                  } else {
                    _motion.forward(from: _motion.isCompleted ? 0 : null);
                  }
                });
              },
              icon: Icon(_paused ? Icons.play_arrow : Icons.pause),
              label: Text(_paused ? 'Play animation' : 'Pause animation'),
            ),
            TextButton.icon(
              key: const Key('closure-motion-replay'),
              onPressed: () {
                setState(() => _paused = false);
                _motion.forward(from: 0);
              },
              icon: const Icon(Icons.replay),
              label: const Text('Replay'),
            ),
          ],
        )
      else
        const Text('Still picture · all steps are available below'),
    ],
  );
}

class _TeachingPainter extends CustomPainter {
  _TeachingPainter({
    required this.scene,
    required this.changed,
    required this.progress,
  });
  final TeachingScene scene;
  final bool changed;
  final double progress;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / 600, size.height / 300);
    final background = Paint()..color = AppColors.surfaceInset;
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(0, 0, 600, 300),
        const Radius.circular(24),
      ),
      background,
    );
    canvas.drawLine(
      const Offset(24, 266),
      const Offset(576, 266),
      Paint()
        ..color = AppColors.strongBorder
        ..strokeWidth = 2,
    );
    final t = Curves.easeInOut.transform(progress);
    if (scene == TeachingScene.network) {
      _device(canvas, const Offset(100, 95), phone: true);
      _device(canvas, const Offset(440, 85));
      canvas.drawLine(
        const Offset(180, 160),
        const Offset(440, 160),
        Paint()
          ..color = AppColors.strongBorder
          ..strokeWidth = 5,
      );
      if (changed) {
        canvas.drawRRect(
          RRect.fromRectAndRadius(
            const Rect.fromLTWH(308, 65, 15, 182),
            const Radius.circular(6),
          ),
          Paint()..color = AppColors.protective,
        );
      }
      final end = changed ? 290.0 : 450.0;
      canvas.drawCircle(
        Offset(175 + (end - 175) * t, 160),
        13,
        Paint()..color = AppColors.caution,
      );
      _symbol(
        canvas,
        const Offset(480, 131),
        changed ? Icons.lock : Icons.folder_open,
        changed ? AppColors.protective : AppColors.caution,
        35,
      );
    } else if (scene == TeachingScene.help) {
      paintProfessionalCharacter(
        canvas,
        const Offset(155, 265),
        scale: 1.13,
        variant: 1,
        pose: changed ? CharacterPose.point : CharacterPose.stop,
        emotion: changed
            ? CharacterEmotion.relieved
            : CharacterEmotion.concerned,
      );
      _device(canvas, const Offset(245, 117));
      if (changed) {
        paintProfessionalCharacter(
          canvas,
          Offset(590 - 105 * t, 265),
          variant: 0,
          scale: 1.15,
          pose: CharacterPose.point,
          emotion: CharacterEmotion.calm,
        );
      }
    } else {
      paintProfessionalCharacter(
        canvas,
        const Offset(118, 265),
        scale: 1.12,
        variant: 1,
        pose: changed ? CharacterPose.stop : CharacterPose.phone,
        emotion: changed
            ? CharacterEmotion.focused
            : CharacterEmotion.surprised,
      );
      switch (scene) {
        case TeachingScene.message:
          _device(canvas, const Offset(410, 65), phone: true);
          final x = changed ? 350.0 : 395 - 190 * t;
          _symbol(
            canvas,
            Offset(x, 117),
            changed ? Icons.pause_circle : Icons.mail,
            changed ? AppColors.protective : AppColors.learning,
            58,
          );
        case TeachingScene.parcel:
          final x = 390 - 125 * t;
          canvas.drawRRect(
            RRect.fromRectAndRadius(
              Rect.fromLTWH(x, 125, 110, 100),
              const Radius.circular(7),
            ),
            Paint()..color = AppColors.caution,
          );
          canvas.drawRect(
            Rect.fromLTWH(x + 45, 125, 20, 100),
            Paint()..color = const Color(0xffaf793d),
          );
          _symbol(
            canvas,
            Offset(x + 73, 178),
            changed ? Icons.check_circle : Icons.question_mark,
            AppColors.canvas,
            29,
          );
        case TeachingScene.code:
          _device(canvas, const Offset(435, 80));
          _symbol(
            canvas,
            Offset(185 + 205 * t, 130),
            Icons.key,
            changed ? AppColors.caution : AppColors.protective,
            54,
          );
          _symbol(
            canvas,
            const Offset(479, 128),
            changed ? Icons.lock_open : Icons.lock,
            changed ? AppColors.caution : AppColors.protective,
            34,
          );
        case TeachingScene.gift:
          canvas.drawRRect(
            RRect.fromRectAndRadius(
              const Rect.fromLTWH(270, 100, 195, 115),
              const Radius.circular(16),
            ),
            Paint()..color = AppColors.learning,
          );
          _symbol(
            canvas,
            const Offset(325, 123),
            Icons.card_giftcard,
            AppColors.canvas,
            67,
          );
          if (changed) {
            _symbol(
              canvas,
              Offset(445 + 80 * t, 146 - 35 * math.sin(t * math.pi)),
              Icons.savings,
              AppColors.caution,
              42,
            );
          }
        case TeachingScene.network || TeachingScene.help:
          break;
      }
    }
    canvas.restore();
  }

  void _device(Canvas canvas, Offset origin, {bool phone = false}) {
    final w = phone ? 83.0 : 115.0;
    final h = phone ? 163.0 : 108.0;
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(origin.dx, origin.dy, w, h),
        const Radius.circular(12),
      ),
      Paint()..color = AppColors.strongBorder,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(origin.dx + 7, origin.dy + 13, w - 14, h - 25),
        const Radius.circular(6),
      ),
      Paint()..color = AppColors.surfaceInteractive,
    );
    if (!phone) {
      canvas.drawRect(
        Rect.fromLTWH(origin.dx + 49, origin.dy + h, 17, 28),
        Paint()..color = AppColors.strongBorder,
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(origin.dx + 20, origin.dy + h + 23, 76, 8),
          const Radius.circular(4),
        ),
        Paint()..color = AppColors.strongBorder,
      );
    }
  }

  void _symbol(
    Canvas canvas,
    Offset position,
    IconData icon,
    Color color,
    double size,
  ) {
    final text = TextPainter(
      text: TextSpan(
        text: String.fromCharCode(icon.codePoint),
        style: TextStyle(
          fontFamily: icon.fontFamily,
          package: icon.fontPackage,
          fontSize: size,
          color: color,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    text.paint(canvas, position);
  }

  @override
  bool shouldRepaint(_TeachingPainter oldDelegate) =>
      progress != oldDelegate.progress ||
      changed != oldDelegate.changed ||
      scene != oldDelegate.scene;
}
