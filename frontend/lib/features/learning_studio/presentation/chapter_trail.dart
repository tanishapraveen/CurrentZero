import 'package:flutter/material.dart';

import '../domain/learning_studio_models.dart';
import 'case_plans.dart';

const _gold = Color(0xffffd46e);
const _mint = Color(0xff78ebc3);
const _light = Color(0xffc1d0e7);

class ChapterTrail extends StatelessWidget {
  const ChapterTrail({
    required this.lessons, required this.done, required this.nextId,
    required this.accent, required this.checkpointTitle, required this.solved,
    required this.open, required this.play, super.key,
  });
  final List<LearningLesson> lessons;
  final Set<String> done;
  final String? nextId;
  final Color accent;
  final String checkpointTitle;
  final bool solved;
  final ValueChanged<String> open;
  final VoidCallback play;

  static const _icons = [
    Icons.mail_rounded, Icons.forum_rounded, Icons.balance_rounded,
    Icons.verified_user_rounded, Icons.key_rounded, Icons.phonelink_lock_rounded,
    Icons.person_rounded, Icons.message_rounded, Icons.image_rounded,
  ];

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 18),
    child: Column(children: [
      for (int i = 0; i <= lessons.length; i++) _stop(i),
    ]),
  );

  Widget _stop(int i) {
    final last = i == lessons.length;
    final lesson = last ? null : lessons[i];
    final active = last ? nextId == null && !solved : lesson!.lessonId == nextId;
    final complete = last ? solved : done.contains(lesson!.lessonId);
    final title = lesson == null ? checkpointTitle : casePlans[lesson.lessonId]?.name ?? lesson.title;
    final hint = lesson == null ? 'Use what you learned to solve one last case.'
        : lesson.summary;
    return _Stop(
      index: i, active: active, complete: complete, finalStop: last, title: title,
      accent: last ? _gold : accent,
      hint: hint, icon: last ? Icons.emoji_events_rounded : _icons[i % _icons.length],
      nodeKey: Key(lesson == null ? 'chapter-challenge' : 'case-node-${lesson.lessonId}'),
      onPressed: lesson == null ? play : () => open(lesson.lessonId),
      previousDone: i > 0 && done.contains(lessons[i-1].lessonId),
    );
  }
}

class _Stop extends StatefulWidget {
  const _Stop({
    required this.index, required this.active, required this.complete,
    required this.finalStop, required this.title, required this.hint,
    required this.accent, required this.icon, required this.nodeKey,
    required this.onPressed, required this.previousDone,
  });
  final int index;
  final bool active, complete, finalStop, previousDone;
  final String title, hint;
  final Color accent;
  final IconData icon;
  final Key nodeKey;
  final VoidCallback onPressed;

  @override
  State<_Stop> createState() => _StopState();
}

class _StopState extends State<_Stop> {
  bool _hover = false;
  bool _focus = false;
  bool _tip = false;

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, box) {
    final width = box.maxWidth;
    final scale = MediaQuery.textScalerOf(context).scale(16)/16;
    final compact = width < 535 * scale;
    final left = widget.index.isOdd && !compact;
    final mid = compact ? (width < 325 ? 41.0 : 58.0) : width/2;
    final swing = compact ? (width < 325 ? 4.0 : 13.0) : width*.097;
    final x = mid + (widget.index.isOdd ? swing : -swing);
    final size = compact ? 62.0 : 78.0;
    final lit = widget.active || widget.finalStop || _hover || _focus;
    final accent = widget.complete ? _mint : widget.accent;
    final status = widget.complete ? 'Completed' : widget.finalStop ? 'Chapter challenge'
        : widget.active ? 'Up next' : 'Lesson ${widget.index + 1}';
    final duration = MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 240);
    final label = Column(
      crossAxisAlignment: left ? CrossAxisAlignment.end : CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        Text(status, textAlign: left ? TextAlign.right : TextAlign.left,
          style: TextStyle(color: lit || widget.complete ? accent : const Color(0xff9aaecb),
            fontSize: 15, fontWeight: FontWeight.w600)),
        const SizedBox(height: 4),
        Text(widget.title, textAlign: left ? TextAlign.right : TextAlign.left,
          style: TextStyle(color: lit ? Colors.white : _light, fontSize: compact ? 18 : 21,
            height: 1.2, fontWeight: FontWeight.w700, letterSpacing: -.35)),
        if (widget.active && _tip) ...[
          const SizedBox(height: 9),
          Semantics(liveRegion: true, child: Text(widget.hint,
            textAlign: left ? TextAlign.right : TextAlign.left,
            style: const TextStyle(color: _light, fontSize: 16, height: 1.35))),
        ],
      ],
    );
    final medallion = AnimatedScale(
      duration: duration, scale: _hover || _focus ? 1.075 : 1,
      child: Container(
        width: size, height: size, padding: const EdgeInsets.all(6),
        decoration: BoxDecoration(
          shape: BoxShape.circle, color: const Color(0xff0b1323),
          border: Border.all(width: 2, color: widget.active || _focus ? accent :
              widget.complete ? _mint : const Color(0xff334563)),
          boxShadow: [
            if (lit) BoxShadow(color: accent.withValues(alpha: .23), blurRadius: 30, spreadRadius: 2),
          ],
        ),
        child: DecoratedBox(
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            gradient: LinearGradient(begin: Alignment.topCenter, end: Alignment.bottomCenter, colors:
              lit || widget.complete
                ? [Color.lerp(accent, Colors.white, .30)!, accent]
                : const [Color(0xff344966), Color(0xff243650)]),
            boxShadow: [
              BoxShadow(offset: const Offset(0,4), color: lit || widget.complete
                ? Color.lerp(accent, Colors.black, .38)! : const Color(0xff14233c)),
            ],
          ),
          child: Icon(widget.complete ? Icons.done_rounded :
              widget.active && !widget.finalStop ? Icons.play_arrow_rounded : widget.icon,
            size: size * (widget.active ? .51 : .40),
            color: lit || widget.complete ? const Color(0xff09203b) : _light),
        ),
      ),
    );
    final byteSize = compact ? 78.0 : (width*.21).clamp(103.0,158.0);
    final byte = Tooltip(
      message: 'Ask Byte for a hint',
      child: InkWell(
        key: const Key('trail-byte'), onTap: () => setState(() => _tip = !_tip),
        borderRadius: BorderRadius.circular(30),
        child: TweenAnimationBuilder<double>(
          duration: duration * 2, tween: Tween(begin: 0, end: 1),
          curve: Curves.easeOutCubic,
          builder: (context, value, child) => Transform.translate(
            offset: Offset(0, (1-value)*-30), child: Opacity(opacity: value, child: child)),
          child: AnimatedRotation(
            turns: _tip ? -.025 : .017, duration: duration,
            child: Image(
              image: const ExactAssetImage('assets/home/byte.webp'),
              width: byteSize, height: byteSize*.75, fit: BoxFit.contain,
              semanticLabel: 'Byte the Cyber Cat',
            ),
          ),
        ),
      ),
    );
    final gap = compact ? 15.0 : 23.0;
    final hasCat = widget.active;
    final inset = left ? width - x + size/2 + gap : x + size/2 + gap;
    return CustomPaint(
      painter: _Connection(
        center: mid, x: x, first: widget.index == 0, last: widget.finalStop,
        before: widget.previousDone, after: widget.complete, accent: accent,
        stars: !compact,
      ),
      child: Stack(alignment: Alignment.center, children: [
        Semantics(
          button: true,
          child: InkWell(
            key: widget.nodeKey,
            borderRadius: BorderRadius.circular(22),
            hoverColor: Colors.transparent,
            onTap: widget.onPressed, onHover: (v) => setState(() => _hover = v),
            onFocusChange: (v) => setState(() => _focus = v),
            child: Container(
              alignment: left ? Alignment.centerRight : Alignment.centerLeft,
              constraints: BoxConstraints(minHeight: compact ? 110 : 134),
              padding: EdgeInsets.fromLTRB(left ? 8 : inset, 18, left ? inset : 8, 18),
              child: compact && hasCat
                  ? Wrap(spacing: 10, runSpacing: 4, crossAxisAlignment: WrapCrossAlignment.center,
                    children: [label, byte])
                  : label,
            ),
          ),
        ),
        Positioned(left: x-size/2, child: IgnorePointer(child: medallion)),
        if (hasCat && !compact) Positioned(
          left: left ? x + size/2 + 20 : x - size/2 - byteSize - 20, child: byte,
        ),
      ]),
    );
  });
}

/// Each tile owns both halves of its bend. Their endpoints stay aligned
/// when a long title wraps or a learner opens a hint.
class _Connection extends CustomPainter {
  const _Connection({required this.center, required this.x, required this.first,
    required this.last, required this.before, required this.after,
    required this.accent, required this.stars});
  final double center, x;
  final bool first, last, before, after, stars;
  final Color accent;

  @override
  void paint(Canvas canvas, Size size) {
    final h = size.height;
    final brush = Paint()..style = PaintingStyle.stroke..strokeWidth = 7..strokeCap = StrokeCap.round;
    if (!first) {
      brush.color = before ? _mint : const Color(0xff2b4265);
      canvas.drawPath(Path()..moveTo(center,0)..cubicTo(
        center + (x-center)*.56,h*.14,x,h*.22,x,h*.50),brush);
    }
    if (!last) {
      brush.color = after ? _mint : const Color(0xff2b4265);
      canvas.drawPath(Path()..moveTo(x,h*.50)..cubicTo(
        x,h*.78,center + (x-center)*.56,h*.86,center,h),brush);
    }
    if (stars) {
      final pen = Paint()..color = accent.withValues(alpha: .40);
      final side = x < center ? .07 : .93;
      canvas.drawCircle(Offset(side*size.width,h*.25),2,pen);
      final star = Offset((side < .5 ? .13 : .87)*size.width,h*.74);
      canvas.drawPath((Path()..moveTo(0,-8)..quadraticBezierTo(1,-1,6,0)
        ..quadraticBezierTo(1,1,0,8)..quadraticBezierTo(-1,1,-6,0)
        ..quadraticBezierTo(-1,-1,0,-8)).shift(star),pen);
    }
  }

  @override
  bool shouldRepaint(_Connection old) => center != old.center || x != old.x ||
      before != old.before || after != old.after || accent != old.accent ||
      first != old.first || last != old.last || stars != old.stars;
}
