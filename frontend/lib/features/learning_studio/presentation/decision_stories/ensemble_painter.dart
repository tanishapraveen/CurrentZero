import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../motion_study/walk_phone_appearance.dart';
import '../motion_study/walk_phone_motion.dart';
import '../motion_study/walk_phone_painter.dart';
import 'ensemble_motion.dart';
import 'ensemble_scripts.dart';

export 'ensemble_motion.dart' show ensembleFrame, sceneEase;

class EnsemblePainter extends CustomPainter {
  const EnsemblePainter({
    required this.script,
    required this.beat,
    required this.progress,
    required this.opening,
    required this.reduced,
    required this.success,
  });
  final EnsembleScript script;
  final StoryBeat beat;
  final double progress;
  final bool opening, reduced;
  final bool? success;

  WalkPhoneFrame get actorFrame => ensembleFrame(
    script,
    progress,
    opening: opening,
    conversation: beat.staffConversation,
  );

  @override
  void paint(Canvas c, Size size) {
    c.save();
    c.scale(size.width / 760, size.height / 470);
    _setting(c);
    final conversation = beat.staffConversation;
    if (script.place == ScenePlace.hallway) {
      _person(
        c,
        WalkPhoneFrame.at(motionWalkingDuration + .1),
        schoolStaff,
        x: 625,
        scale: .88,
        mirror: true,
        speaking: conversation && progress > .45 && progress < .9 && !reduced
            ? _speech(progress)
            : 0,
      );
    }
    _person(
      c,
      actorFrame,
      script.appearance,
      x: script.desktop
          ? 375
          : script.place == ScenePlace.courtyard
          ? 430
          : 360,
      scale: .93,
      lean: ensembleTorsoLean(script, progress, opening),
      speaking: conversation && progress > .05 && progress < .4 && !reduced
          ? _speech(progress)
          : 0,
    );
    if (script.desktop) _deskFront(c);
    if (beat.effect == SceneEffect.coverSticker && progress > .45) {
      final amount = reduced ? 1.0 : sceneEase((progress - .45) / .4);
      c.save();
      c.clipRect(Rect.fromLTWH(480, 114, 114, 157 * amount));
      _box(
        c,
        const Rect.fromLTWH(480, 114, 114, 157),
        const Color(0xfff0d79c),
        4,
      );
      _icon(
        c,
        Icons.do_not_disturb_on_outlined,
        const Offset(519, 159),
        36,
        const Color(0xff534e43),
      );
      c.restore();
    }
    if (success == true && !reduced && progress > .64 && progress < 1) {
      final t = (progress - .64) / .36;
      for (var i = 0; i < 26; i++) {
        final x = 380 + math.sin(i * 2.4) * 330 * t;
        final y = 40 + t * t * 360 + i % 4 * 8;
        c.save();
        c.translate(x, y);
        c.rotate(i + t * 4);
        c.drawRect(
          const Rect.fromLTWH(-3, -2, 6, 4),
          Paint()
            ..color = [
              const Color(0xffd8b956),
              const Color(0xff81b7c2),
              const Color(0xff91b08b),
            ][i % 3].withValues(alpha: 1 - t),
        );
        c.restore();
      }
    }
    c.restore();
  }

  double _speech(double t) =>
      .25 + .5 * math.pow(math.sin(t * math.pi * 12), 2).toDouble();

  void _person(
    Canvas c,
    WalkPhoneFrame frame,
    WalkPhoneAppearance appearance, {
    required double x,
    required double scale,
    bool mirror = false,
    double speaking = 0,
    double lean = 0,
  }) {
    c.save();
    c.translate(x + (mirror ? 408 : -408) * scale, 421 - 421 * scale);
    c.scale(mirror ? -scale : scale, scale);
    WalkPhonePainter(
      frame,
      appearance: appearance,
      showRoom: false,
      speaking: speaking,
      upperBodyLean: lean,
      reaction: success == null
          ? WalkPhoneReaction.neutral
          : success!
          ? WalkPhoneReaction.relieved
          : WalkPhoneReaction.concerned,
      reactionProgress: sceneEase(progress),
    ).paint(c, const Size(760, 470));
    c.restore();
  }

  void _setting(Canvas c) {
    final outdoor = script.place == ScenePlace.courtyard;
    c.drawRect(
      const Rect.fromLTWH(0, 0, 760, 470),
      Paint()
        ..color = outdoor ? const Color(0xffdbe6dc) : const Color(0xffede7de),
    );
    c.drawRect(
      const Rect.fromLTWH(0, 0, 760, 382),
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: outdoor
              ? [const Color(0xffcee0e7), const Color(0xffeef1df)]
              : [const Color(0xfff2eee6), const Color(0xffd7d7d0)],
        ).createShader(const Rect.fromLTWH(0, 0, 760, 382)),
    );
    c.drawRect(
      const Rect.fromLTWH(0, 382, 760, 88),
      Paint()
        ..color = outdoor ? const Color(0xffc7c4b6) : const Color(0xffc4ac90),
    );
    _line(
      c,
      const Offset(0, 382),
      const Offset(760, 382),
      const Color(0xffa59d8c),
      2,
    );
    for (var i = 0; i < 7; i++) {
      _line(
        c,
        Offset(i * 132.0 - 30, 382),
        Offset(i * 151.0 - 85, 470),
        const Color(0x26775941),
        1,
      );
    }
    switch (script.place) {
      case ScenePlace.entryway:
        _box(
          c,
          const Rect.fromLTWH(48, 39, 162, 343),
          const Color(0xff776954),
          5,
        );
        _box(
          c,
          const Rect.fromLTWH(58, 49, 142, 333),
          const Color(0xff88958a),
          3,
        );
        for (var y in [78.0, 220.0]) {
          _box(c, Rect.fromLTWH(74, y, 110, 116), const Color(0xff76877b), 3);
        }
        c.drawCircle(
          const Offset(177, 230),
          5,
          Paint()..color = const Color(0xffd0b477),
        );
        _box(
          c,
          const Rect.fromLTWH(19, 396, 220, 23),
          const Color(0xff8b7962),
          8,
        );
        _coatRack(c);
        _parcel(c, const Offset(559, 316));
        _plant(c, const Offset(701, 396), .85);
      case ScenePlace.library:
        _bookcase(c, const Rect.fromLTWH(22, 34, 195, 366));
        _desktop(c);
      case ScenePlace.study:
        _window(c, const Rect.fromLTWH(32, 40, 190, 174), sunset: true);
        _bookcase(c, const Rect.fromLTWH(32, 252, 175, 148));
        _landscape(c);
        _desktop(c);
        _deskLamp(c);
      case ScenePlace.hallway:
        for (var i = 0; i < 4; i++) {
          final x = 14.0 + i * 54;
          _box(c, Rect.fromLTWH(x, 45, 49, 321), const Color(0xff819aa0), 3);
          for (var j = 0; j < 4; j++) {
            _line(
              c,
              Offset(x + 10, 65 + j * 6.0),
              Offset(x + 37, 65 + j * 6.0),
              const Color(0xff526f78),
              2,
            );
          }
          _line(
            c,
            Offset(x + 36, 193),
            Offset(x + 36, 210),
            const Color(0xffd9dfd6),
            3,
          );
        }
        _box(
          c,
          const Rect.fromLTWH(620, 36, 117, 346),
          const Color(0xff887760),
          3,
        );
        _box(
          c,
          const Rect.fromLTWH(630, 48, 97, 165),
          const Color(0xffbacdcb),
          2,
        );
        _box(
          c,
          const Rect.fromLTWH(635, 238, 86, 26),
          const Color(0xfff0e8d8),
          2,
        );
        _icon(
          c,
          Icons.info_outline,
          const Offset(665, 241),
          20,
          const Color(0xff455f6d),
        );
        _poster(c);
      case ScenePlace.workshop:
        _box(
          c,
          const Rect.fromLTWH(22, 38, 208, 224),
          const Color(0xffad9982),
          4,
        );
        for (var i = 0; i < 10; i++) {
          for (var j = 0; j < 8; j++) {
            c.drawCircle(
              Offset(35 + i * 20.0, 52 + j * 26.0),
              1.2,
              Paint()..color = const Color(0xff806f5e),
            );
          }
        }
        _tools(c);
        _shadow(c, const Offset(120, 402), 164);
        _box(
          c,
          const Rect.fromLTWH(45, 351, 150, 49),
          const Color(0xff627476),
          4,
        );
        _box(
          c,
          const Rect.fromLTWH(46, 349, 148, 12),
          const Color(0xff435a5e),
          3,
        );
        _line(
          c,
          const Offset(100, 349),
          const Offset(100, 340),
          const Color(0xff39454b),
          5,
        );
        _line(
          c,
          const Offset(100, 340),
          const Offset(138, 340),
          const Color(0xff39454b),
          5,
        );
        _line(
          c,
          const Offset(138, 340),
          const Offset(138, 349),
          const Color(0xff39454b),
          5,
        );
        for (final x in [75.0, 160.0]) {
          _box(c, Rect.fromLTWH(x, 357, 10, 17), const Color(0xffc8c6b5), 2);
        }
        _desktop(c);
      case ScenePlace.courtyard:
        _box(
          c,
          const Rect.fromLTWH(0, 368, 760, 18),
          const Color(0xffa9b293),
          0,
        );
        _tree(c, const Offset(104, 388), 1.2);
        _tree(c, const Offset(677, 389), 1.05);
        _bench(c);
        for (var i = 0; i < 5; i++) {
          _box(
            c,
            Rect.fromLTWH(5 + i * 38.0, 369, 30, 15),
            const Color(0xff9dad87),
            8,
          );
        }
      case ScenePlace.cafe:
        _window(c, const Rect.fromLTWH(27, 36, 170, 200));
        _shadow(c, const Offset(621, 403), 260);
        _box(
          c,
          const Rect.fromLTWH(504, 228, 238, 174),
          const Color(0xff886851),
          4,
        );
        _box(
          c,
          const Rect.fromLTWH(494, 218, 255, 16),
          const Color(0xffc4ab87),
          4,
        );
        for (final x in [514.0, 627.0]) {
          _box(c, Rect.fromLTWH(x, 246, 103, 139), const Color(0xff9c7758), 2);
          _line(
            c,
            Offset(x + 10, 259),
            Offset(x + 10, 371),
            const Color(0xffb7916c),
            2,
          );
          _line(
            c,
            Offset(x + 89, 303),
            Offset(x + 89, 321),
            const Color(0xffd4bf98),
            3,
          );
        }
        _box(
          c,
          const Rect.fromLTWH(511, 391, 224, 11),
          const Color(0xff614c3f),
          0,
        );
        _coffeeSign(c);
        _cup(c, const Offset(584, 207), .9);
        _plant(c, const Offset(691, 218), .55);
    }
  }

  void _coatRack(Canvas c) {
    _box(c, const Rect.fromLTWH(503, 64, 213, 15), const Color(0xff907359), 3);
    for (final x in [550.0, 638.0, 697.0]) {
      c.drawCircle(Offset(x, 72), 3, Paint()..color = const Color(0xffc9b89a));
      c.drawPath(
        Path()
          ..moveTo(x, 73)
          ..lineTo(x, 90)
          ..quadraticBezierTo(x, 98, x + 7, 93),
        Paint()
          ..color = const Color(0xff4c5559)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 3
          ..strokeCap = StrokeCap.round,
      );
    }
    for (var i = 0; i < 2; i++) {
      final x = i == 0 ? 550.0 : 638.0;
      final length = i == 0 ? 92.0 : 111.0;
      final color = i == 0 ? const Color(0xff956b74) : const Color(0xff4d7184);
      _line(
        c,
        Offset(x + 1, 93),
        Offset(x - 25, 112),
        const Color(0xffb59a77),
        2,
      );
      _line(
        c,
        Offset(x - 25, 112),
        Offset(x + 25, 112),
        const Color(0xffb59a77),
        2,
      );
      _line(
        c,
        Offset(x + 25, 112),
        Offset(x + 1, 93),
        const Color(0xffb59a77),
        2,
      );
      _poly(c, [
        Offset(x - 10, 101),
        Offset(x - 29, 111),
        Offset(x - 41, 157),
        Offset(x - 25, 162),
        Offset(x - 20, 137),
        Offset(x - 22, 101 + length),
        Offset(x + 23, 101 + length),
        Offset(x + 20, 137),
        Offset(x + 29, 162),
        Offset(x + 42, 155),
        Offset(x + 28, 111),
        Offset(x + 10, 101),
        Offset(x, 116),
      ], color);
      _line(
        c,
        Offset(x, 116),
        Offset(x, 98 + length),
        const Color(0x7750474c),
        1.7,
      );
      _line(
        c,
        Offset(x - 10, 101),
        Offset(x - 5, 123),
        const Color(0x88d1bac0),
        2,
      );
      _line(
        c,
        Offset(x + 10, 101),
        Offset(x + 5, 123),
        const Color(0x88d1bac0),
        2,
      );
      for (var j = 0; j < 4; j++) {
        c.drawCircle(
          Offset(x + 4, 130 + j * 16.0),
          1.5,
          Paint()..color = const Color(0xffd6c7ba),
        );
      }
      _line(
        c,
        Offset(x - 17, 164),
        Offset(x - 6, 162),
        const Color(0x7750474c),
        2,
      );
      _line(
        c,
        Offset(x + 7, 162),
        Offset(x + 18, 164),
        const Color(0x7750474c),
        2,
      );
    }
  }

  void _landscape(Canvas c) {
    const r = Rect.fromLTWH(266, 35, 150, 105);
    _box(c, r.translate(3, 4), const Color(0x22625242), 2);
    _box(c, r, const Color(0xff74604c), 2);
    _box(c, r.deflate(5), const Color(0xffece4d4), 0);
    final art = r.deflate(12);
    c.save();
    c.clipRect(art);
    c.drawRect(
      art,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xffbdcfce), Color(0xfff2dfba)],
        ).createShader(art),
    );
    c.drawCircle(
      const Offset(377, 63),
      12,
      Paint()..color = const Color(0xffefc787),
    );
    _poly(c, [
      const Offset(276, 100),
      const Offset(311, 57),
      const Offset(350, 96),
      const Offset(380, 64),
      const Offset(418, 105),
    ], const Color(0xff80979a));
    _poly(c, [
      const Offset(297, 76),
      const Offset(311, 57),
      const Offset(328, 75),
      const Offset(317, 71),
      const Offset(312, 76),
      const Offset(306, 70),
    ], const Color(0xfff1eee1));
    _poly(c, [
      const Offset(275, 105),
      const Offset(321, 83),
      const Offset(352, 109),
      const Offset(396, 86),
      const Offset(417, 110),
      const Offset(417, 136),
      const Offset(275, 136),
    ], const Color(0xff6d8680));
    _poly(c, [
      const Offset(275, 113),
      const Offset(336, 105),
      const Offset(416, 114),
      const Offset(416, 132),
      const Offset(275, 132),
    ], const Color(0xff9cbdbb));
    for (var i = 0; i < 4; i++) {
      _line(
        c,
        Offset(328 + i * 8.0, 113 + i * 4.0),
        Offset(374 + i * 4.0, 113 + i * 4.0),
        const Color(0xffc9dbcd),
        1,
      );
    }
    for (final x in [284.0, 298.0, 401.0]) {
      _poly(c, [
        Offset(x, 90),
        Offset(x - 9, 117),
        Offset(x + 9, 117),
      ], const Color(0xff3e645c));
      _line(c, Offset(x, 108), Offset(x, 129), const Color(0xff476359), 2);
    }
    c.restore();
  }

  void _deskLamp(Canvas c) {
    _poly(c, [
      const Offset(633, 180),
      const Offset(608, 251),
      const Offset(687, 251),
      const Offset(659, 180),
    ], const Color(0x15ffe09e));
    c.drawOval(
      const Rect.fromLTWH(642, 245, 53, 9),
      Paint()..color = const Color(0xff56575a),
    );
    c.drawOval(
      const Rect.fromLTWH(647, 243, 42, 7),
      Paint()..color = const Color(0xff8b8b86),
    );
    _line(
      c,
      const Offset(667, 245),
      const Offset(677, 201),
      const Color(0xff676568),
      6,
    );
    _line(
      c,
      const Offset(677, 201),
      const Offset(654, 160),
      const Color(0xff757478),
      5,
    );
    c.drawCircle(
      const Offset(677, 201),
      6,
      Paint()..color = const Color(0xff4d4e52),
    );
    c.drawCircle(
      const Offset(677, 201),
      2,
      Paint()..color = const Color(0xffb7b5ac),
    );
    _poly(c, [
      const Offset(642, 153),
      const Offset(657, 153),
      const Offset(668, 180),
      const Offset(626, 180),
    ], const Color(0xffb38b52));
    _line(
      c,
      const Offset(642, 155),
      const Offset(633, 177),
      const Color(0xffd8b772),
      3,
    );
    c.drawOval(
      const Rect.fromLTWH(626, 175, 42, 9),
      Paint()..color = const Color(0xffe1c799),
    );
    c.drawOval(
      const Rect.fromLTWH(639, 178, 15, 5),
      Paint()..color = const Color(0xfffff0be),
    );
  }

  void _tools(Canvas c) {
    // Real silhouettes hung from pegboard hooks: hammer, screwdriver, pliers.
    for (final x in [78.0, 138.0, 187.0]) {
      _line(c, Offset(x, 91), Offset(x, 101), const Color(0xffd4c5ac), 3);
      c.drawCircle(Offset(x, 90), 2, Paint()..color = const Color(0xff514c46));
    }
    _box(c, const Rect.fromLTWH(72, 113, 13, 97), const Color(0xffbc8b57), 4);
    _line(
      c,
      const Offset(77, 127),
      const Offset(77, 197),
      const Color(0xffd4ad76),
      2,
    );
    _poly(c, [
      const Offset(51, 102),
      const Offset(92, 102),
      const Offset(111, 111),
      const Offset(98, 118),
      const Offset(92, 111),
      const Offset(64, 115),
      const Offset(64, 121),
      const Offset(49, 119),
    ], const Color(0xff66737c));
    _line(
      c,
      const Offset(52, 105),
      const Offset(88, 105),
      const Color(0xffafbabf),
      2,
    );
    _box(c, const Rect.fromLTWH(132, 105, 15, 46), const Color(0xff966154), 5);
    for (final x in [136.0, 142.0]) {
      _line(c, Offset(x, 114), Offset(x, 140), const Color(0xffbe8670), 1.5);
    }
    _line(
      c,
      const Offset(139, 151),
      const Offset(139, 202),
      const Color(0xffa4adb0),
      4,
    );
    _line(
      c,
      const Offset(139, 202),
      const Offset(139, 211),
      const Color(0xff66737c),
      3,
    );
    _line(
      c,
      const Offset(186, 142),
      const Offset(172, 195),
      const Color(0xff4e6e78),
      9,
    );
    _line(
      c,
      const Offset(180, 142),
      const Offset(198, 195),
      const Color(0xff4e6e78),
      9,
    );
    _poly(c, [
      const Offset(180, 146),
      const Offset(176, 122),
      const Offset(181, 106),
      const Offset(186, 107),
      const Offset(184, 129),
      const Offset(189, 144),
    ], const Color(0xff9da8ad));
    _poly(c, [
      const Offset(189, 144),
      const Offset(193, 121),
      const Offset(188, 106),
      const Offset(184, 106),
      const Offset(185, 130),
      const Offset(180, 144),
    ], const Color(0xff77868f));
    c.drawCircle(
      const Offset(185, 144),
      5,
      Paint()..color = const Color(0xffc6cbca),
    );
    c.drawCircle(
      const Offset(185, 144),
      1.5,
      Paint()..color = const Color(0xff55616a),
    );
    _box(c, const Rect.fromLTWH(40, 228, 176, 11), const Color(0xff806b56), 2);
    _line(
      c,
      const Offset(53, 239),
      const Offset(67, 252),
      const Color(0xff655e55),
      3,
    );
    _line(
      c,
      const Offset(204, 239),
      const Offset(190, 252),
      const Color(0xff655e55),
      3,
    );
  }

  void _bench(Canvas c) {
    _shadow(c, const Offset(466, 426), 323);
    for (final x in [333.0, 588.0]) {
      _line(c, Offset(x, 278), Offset(x, 420), const Color(0xff475c5e), 8);
      _line(c, Offset(x, 349), Offset(x + 13, 425), const Color(0xff475c5e), 8);
      _line(
        c,
        Offset(x - 9, 424),
        Offset(x + 22, 424),
        const Color(0xff405453),
        5,
      );
    }
    for (var row = 0; row < 3; row++) {
      final y = 272 + row * 22.0;
      _box(c, Rect.fromLTWH(315, y, 294, 17), const Color(0xffa5835e), 3);
      _line(
        c,
        Offset(322, y + 5),
        Offset(600, y + 5),
        const Color(0xffc4a17a),
        1.2,
      );
      _line(
        c,
        Offset(362, y + 12),
        Offset(571, y + 12),
        const Color(0xff8b6d50),
        1,
      );
      for (final x in [333.0, 588.0]) {
        c.drawCircle(
          Offset(x, y + 8),
          2,
          Paint()..color = const Color(0xff62645d),
        );
      }
    }
    _poly(c, [
      const Offset(316, 340),
      const Offset(599, 340),
      const Offset(615, 351),
      const Offset(323, 351),
    ], const Color(0xffb89974));
    _box(c, const Rect.fromLTWH(323, 351, 292, 8), const Color(0xff84664d), 2);
    _line(
      c,
      const Offset(325, 344),
      const Offset(604, 344),
      const Color(0xff8a6e53),
      1.5,
    );
    _line(
      c,
      const Offset(328, 348),
      const Offset(609, 348),
      const Color(0xffd1b18a),
      1,
    );
  }

  void _cup(Canvas c, Offset center, double scale) {
    c.save();
    c.translate(center.dx, center.dy);
    c.scale(scale);
    c.drawOval(
      const Rect.fromLTWH(-29, 8, 62, 8),
      Paint()..color = const Color(0xffd9d2bd),
    );
    c.drawOval(
      const Rect.fromLTWH(15, -19, 21, 25),
      Paint()..color = const Color(0xfff2e8d4),
    );
    c.drawOval(
      const Rect.fromLTWH(18, -15, 13, 16),
      Paint()..color = const Color(0xff6b7c73),
    );
    c.drawPath(
      Path()
        ..moveTo(-22, -23)
        ..lineTo(22, -23)
        ..quadraticBezierTo(24, 12, 0, 13)
        ..quadraticBezierTo(-24, 11, -22, -23),
      Paint()..color = const Color(0xffeee4cd),
    );
    c.drawOval(
      const Rect.fromLTWH(-22, -28, 44, 11),
      Paint()..color = const Color(0xfffaf3de),
    );
    c.drawOval(
      const Rect.fromLTWH(-17, -25, 34, 7),
      Paint()..color = const Color(0xff79533d),
    );
    c.drawArc(
      const Rect.fromLTWH(-9, -24, 19, 6),
      .2,
      math.pi * 1.2,
      false,
      Paint()
        ..color = const Color(0xffc69a64)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );
    for (final x in [-9.0, 7.0]) {
      c.drawPath(
        Path()
          ..moveTo(x, -35)
          ..cubicTo(x - 10, -45, x + 10, -49, x + 1, -59),
        Paint()
          ..color = const Color(0x99e2dfcc)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..strokeCap = StrokeCap.round,
      );
    }
    c.restore();
  }

  void _coffeeSign(Canvas c) {
    _box(c, const Rect.fromLTWH(534, 30, 169, 144), const Color(0xff8a7157), 3);
    _box(c, const Rect.fromLTWH(540, 36, 157, 132), const Color(0xff314e4b), 2);
    _lettering(
      c,
      'CORNER CAFÉ',
      const Offset(550, 45),
      16,
      const Color(0xfff0e3c5),
    );
    _line(
      c,
      const Offset(552, 70),
      const Offset(685, 70),
      const Color(0xff9fbbac),
      1,
    );
    _cup(c, const Offset(619, 118), .85);
    _lettering(
      c,
      'COFFEE · TEA',
      const Offset(562, 147),
      12,
      const Color(0xffd6dfca),
    );
  }

  void _lettering(Canvas c, String value, Offset at, double size, Color color) {
    final text = TextPainter(
      text: TextSpan(
        text: value,
        style: TextStyle(
          fontSize: size,
          fontWeight: FontWeight.w600,
          color: color,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    text.paint(c, at);
  }

  void _poly(Canvas c, List<Offset> points, Color color) {
    c.drawPath(Path()..addPolygon(points, true), Paint()..color = color);
  }

  void _shadow(Canvas c, Offset center, double width) {
    c.drawOval(
      Rect.fromCenter(center: center, width: width, height: 9),
      Paint()..color = const Color(0x24614e38),
    );
  }

  void _desktop(Canvas c) {
    _shadow(c, const Offset(556, 418), 265);
    _poly(c, [
      const Offset(421, 253),
      const Offset(480, 236),
      const Offset(705, 236),
      const Offset(695, 253),
    ], const Color(0xffb19a80));
    _box(c, const Rect.fromLTWH(421, 253, 274, 14), const Color(0xff9a8068), 3);

    // A landscape desktop display, gently turned toward the person on its left.
    // Keep the wide silhouette: the prior narrow edge-on panel read as a sign.
    // Local screen coordinates preserve the same perspective for every detail.
    Offset screen(double x, double y) =>
        Offset(454 + x, 124 + y - x * 15 / 164);
    void panel(double x, double y, double width, double height, Color color) {
      _poly(c, [
        screen(x, y),
        screen(x + width, y),
        screen(x + width, y + height),
        screen(x, y + height),
      ], color);
    }

    // Weighted base and connected neck are visible between display and desk.
    _shadow(c, const Offset(548, 248), 76);
    _poly(c, [
      const Offset(510, 249),
      const Offset(537, 241),
      const Offset(580, 246),
      const Offset(558, 254),
    ], const Color(0xff4e5c67));
    _poly(c, [
      const Offset(528, 214),
      const Offset(543, 213),
      const Offset(549, 246),
      const Offset(533, 248),
    ], const Color(0xff556671));
    _line(
      c,
      const Offset(534, 223),
      const Offset(539, 242),
      const Color(0xff788891),
      3,
    );

    // Rear casing, front bezel, recessed glass and small power indicator.
    _poly(c, [
      screen(164, 0),
      screen(171, 3),
      screen(171, 104),
      screen(164, 102),
    ], const Color(0xff26313a));
    panel(0, 0, 164, 102, const Color(0xff354550));
    panel(5, 6, 154, 84, const Color(0xffb8d0d7));
    _line(c, screen(2, 2), screen(162, 2), const Color(0xff647783), 1);
    c.drawCircle(screen(82, 3), 1.3, Paint()..color = const Color(0xff15212a));
    c.drawCircle(
      screen(149, 96),
      1.5,
      Paint()..color = const Color(0xffa4d4bf),
    );
    _line(c, screen(69, 96), screen(94, 96), const Color(0xff6c7c86), 1);
    for (var i = 0; i < 5; i++) {
      _line(
        c,
        screen(167, 63 + i * 4.0),
        screen(169, 64 + i * 4.0),
        const Color(0xff4d5e66),
        1,
      );
    }

    // Inert desktop/window artwork. Readable, accessible content stays in the
    // existing close-up; no tiny labels or new instructions are added here.
    panel(13, 13, 137, 64, const Color(0xfff0f4f3));
    panel(13, 13, 137, 10, const Color(0xff668a9c));
    for (var i = 0; i < 3; i++) {
      c.drawCircle(
        screen(19 + i * 5.0, 18),
        1.3,
        Paint()..color = const Color(0xffd3e2e6),
      );
    }
    panel(20, 29, 25, 42, const Color(0xffd6e2e5));
    for (var i = 0; i < 4; i++) {
      _line(
        c,
        screen(24, 35 + i * 8.0),
        screen(39, 35 + i * 8.0),
        const Color(0xff89a2ae),
        1.5,
      );
    }
    final accent = beat.kind == ScreenKind.warning
        ? const Color(0xffad5138)
        : const Color(0xff487e91);
    panel(53, 30, 60, 4, accent);
    for (var i = 0; i < 3; i++) {
      panel(53, 40 + i * 7.0, i == 2 ? 61 : 84, 2, const Color(0xffa8b9c0));
    }
    panel(53, 65, 33, 6, const Color(0xff99b9c2));
    panel(5, 82, 154, 8, const Color(0xff7a9aa8));
    for (var i = 0; i < 4; i++) {
      panel(65 + i * 9.0, 84, 5, 4, const Color(0xffdce7e8));
    }

    // Keyboard meets the existing reach pose; mouse sits alongside on the desk.
    _poly(c, [
      const Offset(434, 251),
      const Offset(467, 239),
      const Offset(530, 248),
      const Offset(497, 262),
    ], const Color(0xff3f4f5a));
    _poly(c, [
      const Offset(434, 251),
      const Offset(497, 262),
      const Offset(497, 265),
      const Offset(434, 254),
    ], const Color(0xff293943));
    for (var row = 0; row < 3; row++) {
      for (var col = 0; col < 7; col++) {
        final x = 444.0 + col * 9 + row * 7;
        final y = 251.0 + col * 1.5 - row * 3.5;
        _line(
          c,
          Offset(x, y),
          Offset(x + 5, y + .8),
          const Color(0xffafbdc4),
          2,
        );
      }
    }
    _line(
      c,
      const Offset(467, 257),
      const Offset(491, 261),
      const Color(0xffb6c0c5),
      2,
    );
    c.drawOval(
      const Rect.fromLTWH(589, 242, 27, 13),
      Paint()..color = const Color(0xff917a65),
    );
    c.drawOval(
      const Rect.fromLTWH(589, 239, 26, 13),
      Paint()..color = const Color(0xff566874),
    );
    _line(
      c,
      const Offset(602, 240),
      const Offset(602, 246),
      const Color(0xffbecbd1),
      1,
    );
    _line(
      c,
      const Offset(596, 245),
      const Offset(608, 245),
      const Color(0xff374a56),
      1,
    );
    if (beat.effect == SceneEffect.remoteCursor) {
      final t = reduced ? .5 : sceneEase(progress);
      final cursor = screen(105 + 16 * t, 46 + 12 * math.sin(t * math.pi));
      _poly(c, [
        cursor,
        cursor + const Offset(1, 13),
        cursor + const Offset(5, 9),
        cursor + const Offset(9, 16),
        cursor + const Offset(12, 14),
        cursor + const Offset(8, 7),
        cursor + const Offset(14, 6),
      ], const Color(0xffad5138));
    }
  }

  void _deskFront(Canvas c) {
    _line(
      c,
      const Offset(445, 267),
      const Offset(445, 411),
      const Color(0xff69594d),
      7,
    );
    _line(
      c,
      const Offset(679, 267),
      const Offset(679, 411),
      const Color(0xff69594d),
      7,
    );
  }

  void _poster(Canvas c) {
    _box(c, const Rect.fromLTWH(472, 73, 131, 210), const Color(0xffa58b6b), 3);
    _box(c, const Rect.fromLTWH(480, 81, 115, 194), const Color(0xfff1e9d6), 2);
    _icon(
      c,
      Icons.checkroom,
      const Offset(510, 89),
      50,
      const Color(0xff476c65),
    );
    _box(c, const Rect.fromLTWH(507, 164, 57, 57), const Color(0xff52616b), 1);
    c.save();
    c.translate(537, 197);
    c.rotate(-.12);
    _box(c, const Rect.fromLTWH(-26, -26, 63, 62), const Color(0xfffaf9f1), 2);
    // Inert broken code illustration; deliberately not a decodable QR.
    for (var i = 0; i < 4; i++) {
      _box(
        c,
        Rect.fromLTWH(-17 + i * 12.0, -15 + (i % 2) * 13, 8, 25),
        const Color(0xff283e4c),
        0,
      );
    }
    c.restore();
  }

  void _window(Canvas c, Rect r, {bool sunset = false}) {
    _box(c, r.inflate(7), const Color(0xfff4f0e5), 2);
    c.save();
    c.clipRect(r);
    c.drawRect(
      r,
      Paint()
        ..color = sunset ? const Color(0xffd8b7a0) : const Color(0xffbad3da),
    );
    for (var i = 0; i < 4; i++) {
      c.drawCircle(
        Offset(r.left + 30 + i * 43, r.bottom - 18),
        45,
        Paint()..color = const Color(0xff8faa9b),
      );
    }
    c.restore();
    _line(
      c,
      Offset(r.center.dx, r.top),
      Offset(r.center.dx, r.bottom),
      const Color(0xfff7f4eb),
      6,
    );
    _line(
      c,
      Offset(r.left, r.center.dy),
      Offset(r.right, r.center.dy),
      const Color(0xfff7f4eb),
      5,
    );
  }

  void _bookcase(Canvas c, Rect r) {
    _shadow(c, Offset(r.center.dx, r.bottom + 2), r.width + 9);
    _box(c, r, const Color(0xff977a5d), 3);
    _box(
      c,
      Rect.fromLTWH(r.left + 5, r.top + 6, r.width - 10, r.height - 15),
      const Color(0xff705d4c),
      1,
    );
    for (var y = r.top + 12; y < r.bottom - 30; y += 75) {
      for (var i = 0; i < 8; i++) {
        final h = 35.0 + (i % 3) * 9;
        _box(
          c,
          Rect.fromLTWH(
            r.left + 10 + i * (r.width - 18) / 8,
            y + 55 - h,
            (r.width - 22) / 8 - 3,
            h,
          ),
          [
            const Color(0xff727f78),
            const Color(0xffb7966b),
            const Color(0xff7f6878),
            const Color(0xff677b92),
          ][i % 4],
          1,
        );
        final x = r.left + 13 + i * (r.width - 18) / 8;
        _line(
          c,
          Offset(x, y + 58 - h),
          Offset(x, y + 50),
          const Color(0x55746658),
          1,
        );
        _line(
          c,
          Offset(x + 2, y + 48),
          Offset(x + 10, y + 48),
          const Color(0xffd3c4a7),
          1,
        );
      }
      _line(
        c,
        Offset(r.left, y + 59),
        Offset(r.right, y + 59),
        const Color(0xff6f5948),
        4,
      );
    }
    _box(
      c,
      Rect.fromLTWH(r.left, r.bottom - 10, r.width, 10),
      const Color(0xff6f5948),
      1,
    );
  }

  void _parcel(Canvas c, Offset p) {
    _box(c, Rect.fromLTWH(p.dx, p.dy, 93, 65), const Color(0xffba9264), 2);
    _box(c, Rect.fromLTWH(p.dx + 38, p.dy, 15, 65), const Color(0xffd6b888), 0);
    _box(
      c,
      Rect.fromLTWH(p.dx + 8, p.dy + 19, 24, 18),
      const Color(0xffe7dcc4),
      1,
    );
  }

  void _plant(Canvas c, Offset p, double scale) {
    _shadow(c, Offset(p.dx, p.dy + 1), 47 * scale);
    c.save();
    c.translate(p.dx, p.dy);
    c.scale(scale);
    _poly(c, [
      const Offset(-21, -29),
      const Offset(21, -29),
      const Offset(16, 0),
      const Offset(-16, 0),
    ], const Color(0xffb9987e));
    c.drawOval(
      const Rect.fromLTWH(-21, -34, 42, 10),
      Paint()..color = const Color(0xff735940),
    );
    _line(
      c,
      const Offset(-21, -29),
      const Offset(21, -29),
      const Color(0xffd2b091),
      3,
    );
    for (var i = 0; i < 5; i++) {
      final end = Offset(-26 + i * 13.0, -61 - (i % 2) * 22);
      _line(c, const Offset(0, -28), end, const Color(0xff5f795d), 2);
      c.drawOval(
        Rect.fromCenter(center: end, width: 15, height: 31),
        Paint()..color = const Color(0xff7a9674),
      );
    }
    c.restore();
  }

  void _tree(Canvas c, Offset p, double scale) {
    _shadow(c, Offset(p.dx, p.dy + 3), 115 * scale);
    c.save();
    c.translate(p.dx, p.dy);
    c.scale(scale);
    _line(c, Offset.zero, const Offset(0, -160), const Color(0xff86755c), 14);
    for (final x in [-25.0, 22.0]) {
      _line(c, const Offset(0, -14), Offset(x, 0), const Color(0xff86755c), 7);
      _line(
        c,
        const Offset(0, -135),
        Offset(x * 1.6, -183),
        const Color(0xff86755c),
        5,
      );
    }
    for (var i = 0; i < 5; i++) {
      c.drawCircle(
        Offset(-40 + i * 22.0, -166 - (i % 2) * 22),
        47,
        Paint()
          ..color = [const Color(0xff9caf91), const Color(0xffabc09f)][i % 2],
      );
    }
    c.restore();
  }

  void _icon(Canvas c, IconData icon, Offset at, double size, Color color) {
    final p = TextPainter(
      text: TextSpan(
        text: String.fromCharCode(icon.codePoint),
        style: TextStyle(
          fontFamily: icon.fontFamily,
          fontSize: size,
          color: color,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    p.paint(c, at);
  }

  void _box(Canvas c, Rect r, Color color, double radius) => c.drawRRect(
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
  bool shouldRepaint(EnsemblePainter old) =>
      old.script != script ||
      old.beat != beat ||
      old.progress != progress ||
      old.opening != opening ||
      old.reduced != reduced ||
      old.success != success;
}
