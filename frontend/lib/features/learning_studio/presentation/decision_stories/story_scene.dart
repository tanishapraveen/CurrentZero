import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'story_actor.dart';
import 'story_plans.dart';

const _ink = Color(0xff263247);
const _blue = Color(0xff34648d);

/// A local illustration, never an interactive browser, phone, QR, or upload.
class DecisionScenePainter extends CustomPainter {
  const DecisionScenePainter({
    required this.plan,
    required this.shot,
    required this.progress,
    required this.opening,
    this.success,
  });
  final DecisionStoryPlan plan;
  final StoryShot shot;
  final double progress;
  final bool opening;
  final bool? success;

  @override
  void paint(Canvas canvas, Size size) {
    final narrow = size.width < 560;
    final width = narrow ? 610.0 : 900.0;
    final height = narrow ? 470.0 : 420.0;
    canvas.save();
    canvas.scale(size.width / width, size.height / height);
    final floor = height - 45;
    final deviceX = narrow ? 380.0 : 626.0;
    final computer = {
      StorySetting.study,
      StorySetting.workstation,
      StorySetting.dining,
    }.contains(plan.setting);
    final actorX = computer
        ? deviceX - 75
        : narrow
        ? 175.0
        : 338.0;
    final t = Curves.easeInOut.transform(progress.clamp(0.0, 1.0));
    _room(canvas, width, height, floor, deviceX);
    final walkingIn = opening && progress < .30;
    final leaving = shot.action == StoryAction.walkAway;
    final pose = walkingIn || leaving ? StoryPose.walking : _pose(shot.action);
    final movement = walkingIn
        ? -125 * (1 - progress / .30)
        : leaving
        ? -100 * t
        : 0.0;
    paintStoryActor(
      canvas,
      Offset(actorX + movement, floor),
      identity: plan.character,
      pose: pose,
      progress: walkingIn
          ? progress / .30
          : (opening ? ((progress - .3) / .7).clamp(0.0, 1.0) : progress),
      worried: success == false || _worried(shot.action),
      scale: narrow ? 1.03 : 1.06,
    );
    if (shot.action == StoryAction.askStaff ||
        shot.action == StoryAction.coverPoster) {
      paintStoryActor(
        canvas,
        Offset(narrow ? 307 : 470, floor - 5),
        identity: (plan.character + 1) % 3,
        pose: shot.action == StoryAction.coverPoster
            ? StoryPose.pointing
            : StoryPose.reading,
        progress: progress,
        scale: 1.02,
        facingLeft: shot.action == StoryAction.askStaff,
      );
      _label(
        canvas,
        'STAFF',
        Offset(narrow ? 277 : 440, floor - 170),
        11,
        _ink,
        maxWidth: 65,
      );
    }
    _device(canvas, deviceX, floor, narrow);
    _action(canvas, actorX, deviceX, floor, t);
    // Success is revealed only at the terminal. Confetti settles, never loops.
    if (success == true && progress > .35 && progress < 1) {
      final fall = (progress - .35) / .65;
      for (var i = 0; i < 28; i++) {
        final x = (i * 83.0 + math.sin(i + fall * 4) * 24) % width;
        final y = -40 + fall * (height + 80) - (i % 4) * 24;
        canvas.save();
        canvas.translate(x, y);
        canvas.rotate(fall * 6 + i);
        canvas.drawRect(
          const Rect.fromLTWH(-3, -5, 6, 10),
          Paint()
            ..color = [
              const Color(0xfff2c968),
              const Color(0xff69cbb5),
              const Color(0xff90b6f4),
            ][i % 3].withValues(alpha: 1 - fall * .5),
        );
        canvas.restore();
      }
    }
    canvas.restore();
  }

  void _room(Canvas c, double w, double h, double floor, double dx) {
    final outdoor = plan.setting == StorySetting.courtyard;
    final wall = switch (plan.setting) {
      StorySetting.kitchen => const Color(0xffe7ddd0),
      StorySetting.study => const Color(0xffcbd4e0),
      StorySetting.hallway => const Color(0xffe5e4d9),
      StorySetting.workstation => const Color(0xffd6e0e0),
      StorySetting.courtyard => const Color(0xffcde6ef),
      StorySetting.dining => const Color(0xffe6ddd3),
    };
    _box(c, Rect.fromLTWH(0, 0, w, h), wall);
    _box(
      c,
      Rect.fromLTWH(0, floor - 20, w, h - floor + 20),
      outdoor ? const Color(0xffb9bbaa) : const Color(0xffb19e86),
    );
    _line(
      c,
      Offset(0, floor - 20),
      Offset(w, floor - 20),
      const Color(0xff8a8b86),
      4,
    );
    for (var i = 0; i < 12; i++) {
      _line(
        c,
        Offset(i * 90, h),
        Offset(w / 2 + (i * 90 - w / 2) * .8, floor - 20),
        const Color(0xff9c927f),
        1,
      );
    }
    switch (plan.setting) {
      case StorySetting.kitchen:
        _window(c, const Rect.fromLTWH(32, 33, 190, 157), false);
        _box(c, Rect.fromLTWH(w - 220, 20, 190, 110), const Color(0xff779294));
        for (var i = 0; i < 3; i++) {
          _line(
            c,
            Offset(w - 220 + i * 64, 20),
            Offset(w - 220 + i * 64, 130),
            const Color(0xff59787d),
            2,
          );
          _line(
            c,
            Offset(w - 205 + i * 64, 95),
            Offset(w - 205 + i * 64, 108),
            const Color(0xffdce2df),
            3,
          );
        }
        _table(c, dx - 95, floor - 77, 290, legHeight: 77);
        _mug(c, dx - 57, floor - 84);
        _box(
          c,
          Rect.fromLTWH(dx - 64, floor - 73, 52, 30),
          const Color(0xff46637f),
          radius: 4,
        );
        _label(c, 'BANK', Offset(dx - 58, floor - 69), 9, Colors.white);
      case StorySetting.study:
        _window(c, const Rect.fromLTWH(30, 26, 182, 153), true);
        _shelf(c, w - 178, 35);
        _table(c, dx - 92, floor - 148, 290);
        _lamp(c, dx + 170, floor - 153);
      case StorySetting.hallway:
        for (var i = 0; i < 5; i++) {
          final x = 12.0 + i * 63;
          _box(
            c,
            Rect.fromLTWH(x, 45, 56, floor - 70),
            i.isEven ? const Color(0xff708f9b) : const Color(0xff7999a2),
            radius: 3,
          );
          _line(
            c,
            Offset(x + 42, 174),
            Offset(x + 42, 189),
            const Color(0xffd9dfde),
            4,
          );
          for (var j = 0; j < 3; j++) {
            _line(
              c,
              Offset(x + 13, 61.0 + j * 6),
              Offset(x + 43, 61.0 + j * 6),
              const Color(0xff4f6c78),
              2,
            );
          }
        }
        _label(c, 'SCHOOL OFFICE', Offset(w - 210, 18), 14, _ink);
      case StorySetting.workstation:
        _shelf(c, 40, 30);
        _box(
          c,
          Rect.fromLTWH(w - 202, 24, 144, 63),
          const Color(0xfff6f0df),
          radius: 4,
        );
        _label(
          c,
          'MAKE SOMETHING',
          Offset(w - 190, 40),
          12,
          _blue,
          maxWidth: 120,
        );
        _table(c, dx - 105, floor - 148, 310);
        _plant(c, 105, floor);
      case StorySetting.courtyard:
        _box(c, Rect.fromLTWH(0, 120, w, 190), const Color(0xffd2b49a));
        for (var i = 0; i < 5; i++) {
          _window(c, Rect.fromLTWH(i * 185 + 25, 144, 80, 94), false);
        }
        _line(
          c,
          const Offset(30, 322),
          const Offset(280, 322),
          const Color(0xff6b5747),
          14,
        );
        _line(c, const Offset(46, 334), Offset(46, floor), _ink, 9);
        _line(c, const Offset(260, 334), Offset(260, floor), _ink, 9);
        _plant(c, w - 45, floor);
      case StorySetting.dining:
        _window(c, const Rect.fromLTWH(27, 26, 184, 151), false);
        _box(
          c,
          Rect.fromLTWH(w - 155, 40, 90, 70),
          const Color(0xff857c71),
          radius: 3,
        );
        _box(c, Rect.fromLTWH(w - 148, 47, 76, 56), const Color(0xffbfd1ca));
        _plant(c, 83, floor);
        _table(c, dx - 105, floor - 148, 310);
        // An inert photo-ID prop with no personal details.
        _box(
          c,
          Rect.fromLTWH(dx - 84, floor - 172, 52, 24),
          const Color(0xffe9eee9),
          radius: 3,
        );
        _box(
          c,
          Rect.fromLTWH(dx - 79, floor - 168, 14, 16),
          const Color(0xff8fabb4),
          radius: 2,
        );
        _line(
          c,
          Offset(dx - 61, floor - 161),
          Offset(dx - 38, floor - 161),
          _blue,
          2,
        );
    }
  }

  void _device(Canvas c, double x, double floor, bool narrow) {
    final poster = plan.setting == StorySetting.hallway;
    final phone =
        plan.setting == StorySetting.kitchen ||
        plan.setting == StorySetting.courtyard;
    final y = poster
        ? 90.0
        : phone
        ? floor - 280
        : floor - 326;
    final w = phone
        ? 152.0
        : narrow
        ? 194.0
        : 226.0;
    final h = phone
        ? 259.0
        : poster
        ? 236.0
        : 178.0;
    _box(
      c,
      Rect.fromLTWH(x - 6, y + 5, w + 13, h + 13),
      const Color(0x230d1c28),
      radius: 16,
    );
    _box(
      c,
      Rect.fromLTWH(x, y, w, h),
      poster ? const Color(0xffae8157) : _ink,
      radius: phone ? 19 : 7,
    );
    final screen = Rect.fromLTWH(x + 8, y + 13, w - 16, h - 27);
    _box(c, screen, const Color(0xfff6f7f9), radius: phone ? 12 : 2);
    _box(
      c,
      Rect.fromLTWH(screen.left, screen.top, screen.width, 30),
      const Color(0xffdce6ef),
      radius: 4,
    );
    _label(
      c,
      poster
          ? 'CAMPUS NOTICE'
          : phone
          ? '9:41'
          : 'Account / Messages',
      Offset(x + 18, y + 22),
      11,
      _ink,
      maxWidth: w - 30,
    );
    final action = shot.action;
    if (poster &&
        (opening ||
            action == StoryAction.coverPoster ||
            action == StoryAction.revisitPoster)) {
      _label(
        c,
        'FREE HOODIE',
        Offset(x + 20, y + 60),
        18,
        _ink,
        maxWidth: w - 30,
      );
      // Deliberately non-scannable visual mark, not a real QR payload.
      _box(c, Rect.fromLTWH(x + 48, y + 99, 85, 85), Colors.white);
      for (var row = 0; row < 7; row++) {
        for (var col = 0; col < 7; col++) {
          if ((row * 5 + col * 3) % 4 < 2) {
            _box(
              c,
              Rect.fromLTWH(x + 53 + col * 10, y + 104 + row * 10, 7, 7),
              _ink,
            );
          }
        }
      }
      _box(c, Rect.fromLTWH(x + 39, y + 94, 9, 100), const Color(0xffcac9bb));
      if (action == StoryAction.coverPoster && progress > .45) {
        _box(
          c,
          Rect.fromLTWH(x + 28, y + 96, w - 56, 91),
          const Color(0xfff0dfab),
        );
        _label(
          c,
          'DO NOT SCAN\nReported to staff',
          Offset(x + 39, y + 116),
          13,
          _ink,
          maxWidth: w - 73,
        );
      }
    } else {
      _label(
        c,
        shot.screenTitle,
        Offset(x + 18, y + 58),
        14,
        _ink,
        maxWidth: w - 34,
      );
      for (var i = 0; i < shot.screenLines.length; i++) {
        _box(
          c,
          Rect.fromLTWH(x + 17, y + 94 + i * 43, w - 34, 33),
          const Color(0xffe6edf3),
          radius: 5,
        );
        _label(
          c,
          shot.screenLines[i],
          Offset(x + 24, y + 101 + i * 43),
          phone ? 10 : 11,
          _ink,
          maxWidth: w - 49,
        );
      }
    }
    if (!phone && !poster) {
      _box(
        c,
        Rect.fromLTWH(x - 10, y + h, w + 20, 8),
        const Color(0xff83909c),
        radius: 3,
      );
      for (var i = 0; i < 12; i++) {
        _line(
          c,
          Offset(x + 12 + i * 16, y + h + 2),
          Offset(x + 22 + i * 16, y + h + 2),
          const Color(0xffbdc7cf),
          2,
        );
      }
    }
  }

  void _action(Canvas c, double actor, double device, double floor, double t) {
    final a = shot.action;
    const outbound = {
      StoryAction.shareCode,
      StoryAction.approveRequest,
      StoryAction.exposePassword,
      StoryAction.friendExposed,
      StoryAction.sendMoney,
      StoryAction.sendMore,
      StoryAction.payCaller,
      StoryAction.uploadId,
      StoryAction.uploadMore,
      StoryAction.shareScreenshot,
      StoryAction.sharePoster,
    };
    if (outbound.contains(a)) {
      final p = Offset.lerp(
        Offset(actor + 63, floor - 173),
        Offset(device + 75, floor - 280),
        t,
      )!;
      _box(
        c,
        Rect.fromCenter(center: p, width: 50, height: 34),
        const Color(0xfff5dfac),
        radius: 5,
      );
      final mark = switch (a) {
        StoryAction.sendMoney ||
        StoryAction.sendMore ||
        StoryAction.payCaller => '\$',
        StoryAction.uploadId || StoryAction.uploadMore => 'ID',
        StoryAction.exposePassword => '••••',
        StoryAction.shareScreenshot || StoryAction.sharePoster => 'PHOTO',
        _ => 'CODE',
      };
      _label(c, mark, p - const Offset(20, 9), 12, _ink, maxWidth: 43);
      _line(
        c,
        Offset(actor + 75, floor - 190),
        Offset(device + 20, floor - 220),
        const Color(0x60547fa3),
        2,
      );
    }
    if (a == StoryAction.remoteCursor ||
        a == StoryAction.payCaller ||
        a == StoryAction.disconnect) {
      final moving = a == StoryAction.disconnect
          ? 0.0
          : math.sin(progress * 8) * 37;
      final cursor = Offset(device + 103 + moving, floor - 180);
      if (a != StoryAction.disconnect || progress < .5) {
        _box(
          c,
          Rect.fromLTWH(device + 40, floor - 203, 120, 65),
          const Color(0xffccd8e5),
          radius: 3,
        );
        _label(c, 'Files opened', Offset(device + 51, floor - 185), 12, _ink);
        final p = Path()
          ..moveTo(cursor.dx, cursor.dy)
          ..lineTo(cursor.dx + 7, cursor.dy + 24)
          ..lineTo(cursor.dx + 12, cursor.dy + 14)
          ..lineTo(cursor.dx + 23, cursor.dy + 13)
          ..close();
        c.drawPath(p, Paint()..color = _ink);
      }
      final gap = a == StoryAction.disconnect ? 18 * t : 0.0;
      _line(
        c,
        Offset(device - 70, floor - 35),
        Offset(device - 30 - gap, floor - 35),
        _ink,
        5,
      );
      _line(
        c,
        Offset(device - 18 + gap, floor - 35),
        Offset(device + 10, floor - 35),
        _ink,
        5,
      );
      _box(
        c,
        Rect.fromLTWH(device - 32 - gap, floor - 42, 13, 14),
        const Color(0xff617890),
        radius: 2,
      );
      _box(
        c,
        Rect.fromLTWH(device - 19 + gap, floor - 42, 13, 14),
        const Color(0xff617890),
        radius: 2,
      );
    }
    if ({
      StoryAction.knownCall,
      StoryAction.friendCall,
      StoryAction.receiveCall,
      StoryAction.pressuredCall,
      StoryAction.reconnectCaller,
      StoryAction.callerInstructions,
    }.contains(a)) {
      for (var i = 0; i < 3; i++) {
        c.drawArc(
          Rect.fromCircle(
            center: Offset(actor + 39, floor - 242),
            radius: 17.0 + i * 11,
          ),
          -1,
          1.6,
          false,
          Paint()
            ..color = _blue.withValues(
              alpha: .25 + .3 * math.sin(progress * 8 + i).abs(),
            )
            ..style = PaintingStyle.stroke
            ..strokeWidth = 2,
        );
      }
    }
    if ({
      StoryAction.trustedScan,
      StoryAction.secureAccount,
      StoryAction.accountSettings,
      StoryAction.checkAccount,
    }.contains(a)) {
      final x = device + 54 + t * 102;
      _line(
        c,
        Offset(x, floor - 250),
        Offset(x, floor - 162),
        const Color(0xff5d9caf),
        3,
      );
    }
    if ({
          StoryAction.warnFriends,
          StoryAction.report,
          StoryAction.reportExposure,
        }.contains(a) &&
        progress > .4) {
      for (var i = 0; i < 3; i++) {
        final x = actor + 32.0 + i * 48;
        _box(
          c,
          Rect.fromLTWH(x, 34 + i * 7, 36, 25),
          const Color(0xffe7f0f5),
          radius: 5,
        );
        _line(
          c,
          Offset(x + 7, 43 + i * 7),
          Offset(x + 29, 43 + i * 7),
          _blue,
          2,
        );
        _line(
          c,
          Offset(x + 7, 50 + i * 7),
          Offset(x + 21, 50 + i * 7),
          _blue,
          2,
        );
      }
    }
  }

  @override
  bool shouldRepaint(covariant DecisionScenePainter old) =>
      old.progress != progress ||
      old.shot != shot ||
      old.success != success ||
      old.plan != plan ||
      old.opening != opening;
}

StoryPose _pose(StoryAction action) => switch (action) {
  StoryAction.receiveCall ||
  StoryAction.knownCall ||
  StoryAction.pressuredCall ||
  StoryAction.friendCall ||
  StoryAction.reconnectCaller ||
  StoryAction.callerInstructions => StoryPose.calling,
  StoryAction.inspectPoster => StoryPose.pointing,
  StoryAction.endCall ||
  StoryAction.disconnect ||
  StoryAction.closeForm => StoryPose.stopping,
  StoryAction.secureAccount ||
  StoryAction.report ||
  StoryAction.reportExposure => StoryPose.relieved,
  StoryAction.readMail ||
  StoryAction.passwordForm ||
  StoryAction.accountSettings ||
  StoryAction.trustedScan ||
  StoryAction.remoteCursor ||
  StoryAction.exposePassword ||
  StoryAction.checkAccount ||
  StoryAction.uploadId ||
  StoryAction.uploadMore ||
  StoryAction.inspectId ||
  StoryAction.payCaller => StoryPose.typing,
  _ => StoryPose.reading,
};

bool _worried(StoryAction a) => {
  StoryAction.remoteCursor,
  StoryAction.pressuredCall,
  StoryAction.friendExposed,
  StoryAction.sendMore,
  StoryAction.dismissAlert,
  StoryAction.confrontChat,
}.contains(a);

void _box(Canvas c, Rect r, Color color, {double radius = 0}) => c.drawRRect(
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
void _label(
  Canvas c,
  String s,
  Offset p,
  double size,
  Color color, {
  double maxWidth = 180,
}) {
  final text = TextPainter(
    text: TextSpan(
      text: s,
      style: TextStyle(
        fontSize: size,
        color: color,
        fontWeight: FontWeight.w600,
        fontFamily: 'sans-serif',
      ),
    ),
    textDirection: TextDirection.ltr,
    maxLines: 3,
  );
  text.layout(maxWidth: maxWidth);
  text.paint(c, p);
}

void _window(Canvas c, Rect r, bool night) {
  _box(c, r.inflate(5), const Color(0xfff2ede4), radius: 2);
  _box(c, r, night ? const Color(0xff394e70) : const Color(0xffacd3df));
  c.drawCircle(
    Offset(r.right - 27, r.top + 29),
    13,
    Paint()..color = const Color(0xfff9e9b7),
  );
  _line(
    c,
    Offset(r.center.dx, r.top),
    Offset(r.center.dx, r.bottom),
    const Color(0xfff2ede4),
    5,
  );
  _line(
    c,
    Offset(r.left, r.center.dy),
    Offset(r.right, r.center.dy),
    const Color(0xfff2ede4),
    5,
  );
}

void _table(
  Canvas c,
  double x,
  double y,
  double width, {
  double legHeight = 148,
}) {
  _box(c, Rect.fromLTWH(x + 13, y, 10, legHeight), const Color(0xff605850));
  _box(
    c,
    Rect.fromLTWH(x + width - 23, y, 10, legHeight),
    const Color(0xff605850),
  );
  _box(
    c,
    Rect.fromLTWH(x, y - 5, width, 14),
    const Color(0xff907359),
    radius: 3,
  );
  _line(
    c,
    Offset(x + 10, y - 2),
    Offset(x + width - 10, y - 2),
    const Color(0xffb59a7c),
    2,
  );
}

void _plant(Canvas c, double x, double y) {
  _box(
    c,
    Rect.fromLTWH(x - 19, y - 42, 38, 42),
    const Color(0xffb77c60),
    radius: 7,
  );
  _line(c, Offset(x, y - 42), Offset(x, y - 115), const Color(0xff497759), 4);
  for (var i = 0; i < 5; i++) {
    c.drawOval(
      Rect.fromLTWH(x + (i.isEven ? -31 : 0), y - 114 + i * 12, 32, 15),
      Paint()..color = const Color(0xff63866b),
    );
  }
}

void _shelf(Canvas c, double x, double y) {
  _box(c, Rect.fromLTWH(x, y, 130, 108), const Color(0xff817465));
  for (var i = 0; i < 9; i++) {
    _box(
      c,
      Rect.fromLTWH(x + 8 + i * 12, y + 17 + (i % 3) * 5, 9, 65 - (i % 3) * 5),
      [
        const Color(0xff6f8599),
        const Color(0xffb9a077),
        const Color(0xff7d956f),
      ][i % 3],
    );
  }
  _box(c, Rect.fromLTWH(x, y + 84, 130, 8), const Color(0xff605a53));
}

void _lamp(Canvas c, double x, double y) {
  _line(c, Offset(x, y), Offset(x, y - 120), _ink, 5);
  _line(c, Offset(x, y - 120), Offset(x - 22, y - 136), _ink, 5);
  c.drawPath(
    Path()
      ..moveTo(x - 33, y - 151)
      ..lineTo(x - 6, y - 126)
      ..lineTo(x - 51, y - 109)
      ..close(),
    Paint()..color = const Color(0xffc09551),
  );
  _box(c, Rect.fromLTWH(x - 18, y - 4, 36, 5), _ink, radius: 3);
}

void _mug(Canvas c, double x, double y) {
  c.drawCircle(
    Offset(x + 17, y - 11),
    8,
    Paint()
      ..color = Colors.white
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4,
  );
  _box(
    c,
    Rect.fromLTWH(x - 12, y - 28, 28, 29),
    const Color(0xfff5eee4),
    radius: 5,
  );
}
