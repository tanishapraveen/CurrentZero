import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../domain/learning_game_models.dart';
import 'ensemble_painter.dart';
import 'ensemble_scripts.dart';

class EnsembleScene extends StatelessWidget {
  const EnsembleScene({
    required this.challengeId,
    required this.progress,
    required this.branch,
    required this.outcome,
    required this.narrative,
    required this.reducedMotion,
    super.key,
  });
  final String challengeId, narrative;
  final double progress;
  final LearningGameDecisionBranch? branch;
  final LearningGameDecisionOutcome? outcome;
  final bool reducedMotion;

  @override
  Widget build(BuildContext context) {
    final script = ensembleScripts[challengeId]!;
    final beat = script.beat(outcome?.id ?? branch?.choiceId);
    final opening = branch == null;
    final previous = script.beat(outcome == null ? null : branch!.choiceId);
    // One controller drives every transition: pause and reduced motion apply to
    // the room, device and conversation together. No hidden repeating timers.
    final transitioning = !opening && !reducedMotion && progress < .28;
    final shown = transitioning ? previous : beat;
    final opacity = reducedMotion || opening
        ? 1.0
        : progress < .28
        ? 1 - sceneEase(progress / .28)
        : sceneEase((progress - .28) / .18);
    final setting = switch (script.place) {
      ScenePlace.entryway => 'Apartment entryway',
      ScenePlace.library => 'School library',
      ScenePlace.study => 'Home study',
      ScenePlace.hallway => 'School hallway',
      ScenePlace.workshop => 'Computer workspace',
      ScenePlace.courtyard => 'Courtyard',
      ScenePlace.cafe => 'Café',
    };
    return Column(
      key: Key('ensemble-scene-$challengeId'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final scene = Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(18),
                  child: AspectRatio(
                    aspectRatio: 760 / 470,
                    child: Semantics(
                      image: true,
                      label:
                          '${script.name} in the $setting.${beat.staffConversation ? ' Ms. Rivera faces Eli and they talk about the poster.' : ''}',
                      child: CustomPaint(
                        key: Key('ensemble-art-$challengeId'),
                        painter: EnsemblePainter(
                          script: script,
                          beat: beat,
                          progress: progress,
                          opening: opening,
                          reduced: reducedMotion,
                          success: outcome?.success,
                        ),
                      ),
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: Text(
                    '${script.name} · $setting',
                    style: const TextStyle(
                      fontSize: 13,
                      color: Color(0xffbcc8d2),
                    ),
                  ),
                ),
                if (beat.staffConversation) ...[
                  const SizedBox(height: 10),
                  _Conversation(
                    beat: beat,
                    progress: progress,
                    reduced: reducedMotion,
                  ),
                ],
              ],
            );
            final screen = Opacity(
              opacity: opacity,
              child: _StoryScreen(
                script: script,
                beat: shown,
                progress: progress,
                reduced: reducedMotion,
              ),
            );
            return constraints.maxWidth >= 900
                ? Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(flex: 59, child: scene),
                      const SizedBox(width: 20),
                      Expanded(flex: 41, child: screen),
                    ],
                  )
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [scene, const SizedBox(height: 14), screen],
                  );
          },
        ),
        if (!opening && !beat.staffConversation)
          Padding(
            padding: const EdgeInsets.only(top: 14),
            child: Semantics(
              liveRegion: true,
              child: Text(
                narrative,
                key: const Key('decision-story-message'),
                style: const TextStyle(fontSize: 17, height: 1.45),
              ),
            ),
          ),
      ],
    );
  }
}

class _Conversation extends StatelessWidget {
  const _Conversation({
    required this.beat,
    required this.progress,
    required this.reduced,
  });
  final StoryBeat beat;
  final double progress;
  final bool reduced;
  @override
  Widget build(BuildContext context) {
    final lines = beat.body.split('\n');
    return Column(
      key: const Key('staff-conversation'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (var i = 0; i < lines.length; i++)
          if (i == 0 || progress >= .45 || reduced)
            Align(
              alignment: i == 0 ? Alignment.centerLeft : Alignment.centerRight,
              child: Container(
                constraints: const BoxConstraints(maxWidth: 540),
                margin: const EdgeInsets.only(bottom: 8),
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: i == 0
                      ? const Color(0xff233b32)
                      : const Color(0xff453140),
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(
                    color: i == 0
                        ? const Color(0xff729180)
                        : const Color(0xffaa8399),
                  ),
                ),
                child: Semantics(
                  liveRegion: i == 1,
                  child: Text(
                    lines[i],
                    style: const TextStyle(
                      fontSize: 17,
                      height: 1.5,
                      color: Colors.white,
                    ),
                  ),
                ),
              ),
            ),
      ],
    );
  }
}

class _StoryScreen extends StatelessWidget {
  const _StoryScreen({
    required this.script,
    required this.beat,
    required this.progress,
    required this.reduced,
  });
  final EnsembleScript script;
  final StoryBeat beat;
  final double progress;
  final bool reduced;
  @override
  Widget build(BuildContext context) {
    final desktop = script.desktop;
    final poster = beat.kind == ScreenKind.poster || beat.staffConversation;
    final warning = beat.kind == ScreenKind.warning;
    return Semantics(
      container: true,
      label: poster
          ? 'Poster close-up'
          : desktop
          ? 'Computer close-up'
          : 'Phone close-up',
      child: Container(
        key: const Key('ensemble-device'),
        padding: EdgeInsets.all(poster ? 12 : 8),
        decoration: BoxDecoration(
          color: poster ? const Color(0xffb7a17b) : const Color(0xff25333f),
          borderRadius: BorderRadius.circular(desktop || poster ? 13 : 30),
          border: Border.all(color: const Color(0xff8095a2), width: 2),
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(desktop || poster ? 6 : 22),
          child: ColoredBox(
            color: poster ? const Color(0xfff7eedb) : const Color(0xfff3f5f8),
            child: DefaultTextStyle(
              style: const TextStyle(
                fontSize: 16,
                height: 1.45,
                color: Color(0xff203342),
              ),
              child: Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (!poster)
                      Row(
                        children: [
                          Icon(
                            desktop
                                ? Icons.laptop_mac
                                : Icons.signal_cellular_alt,
                            size: 18,
                            color: const Color(0xff465f74),
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              desktop ? '${script.name}’s screen' : '9:41',
                              style: const TextStyle(fontSize: 12),
                            ),
                          ),
                          const Icon(
                            Icons.more_horiz,
                            color: Color(0xff465f74),
                            size: 18,
                          ),
                        ],
                      ),
                    const SizedBox(height: 16),
                    if (poster) ..._poster() else ..._content(warning),
                    if (beat.detail != null) ...[
                      const SizedBox(height: 16),
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: const Color(0xffe5ebf1),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(
                          beat.detail!,
                          style: const TextStyle(
                            fontSize: 14,
                            height: 1.45,
                            color: Color(0xff334b60),
                          ),
                        ),
                      ),
                    ],
                    const SizedBox(height: 18),
                    if (!desktop && !poster)
                      Center(
                        child: Container(
                          width: 76,
                          height: 4,
                          decoration: BoxDecoration(
                            color: const Color(0xff334653),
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
    );
  }

  List<Widget> _content(bool warning) => [
    if (beat.sender != null)
      Padding(
        padding: const EdgeInsets.only(bottom: 8),
        child: Text(
          'From: ${beat.sender}',
          style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
        ),
      ),
    Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(
          _icon,
          size: 26,
          color: warning ? const Color(0xff955c2d) : const Color(0xff315f7c),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            beat.title,
            style: const TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.w800,
              height: 1.2,
            ),
          ),
        ),
      ],
    ),
    if (beat.address != null)
      Padding(
        padding: const EdgeInsets.only(top: 12),
        child: Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: const Color(0xffe3e9ed),
            borderRadius: BorderRadius.circular(7),
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Icon(Icons.language, size: 17, color: Color(0xff4e6577)),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  beat.address!,
                  style: const TextStyle(
                    fontSize: 13,
                    height: 1.4,
                    color: Color(0xff304958),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    const SizedBox(height: 16),
    if (beat.kind == ScreenKind.chat) ...[
      for (final line in beat.body.split('\n'))
        Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Align(
            alignment: line.startsWith('${script.name}:')
                ? Alignment.centerRight
                : Alignment.centerLeft,
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: line.startsWith('${script.name}:')
                    ? const Color(0xffd4e5ef)
                    : Colors.white,
                borderRadius: BorderRadius.circular(14),
                border: Border.all(color: const Color(0xffc5d3db)),
              ),
              child: Text(line),
            ),
          ),
        ),
    ] else
      Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: warning ? const Color(0xfff2dfc5) : Colors.white,
          borderRadius: BorderRadius.circular(10),
          border: Border.all(color: const Color(0xffc9d3dd)),
        ),
        child: Text(beat.body),
      ),
    if (beat.picturedAction != null) ...[
      const SizedBox(height: 14),
      Semantics(
        image: true,
        label: 'Button pictured in the email: ${beat.picturedAction}',
        excludeSemantics: true,
        child: Container(
          key: const Key('pictured-email-action'),
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
          decoration: BoxDecoration(
            color: const Color(0xff315f7c),
            borderRadius: BorderRadius.circular(7),
          ),
          child: Text(
            beat.picturedAction!,
            textAlign: TextAlign.center,
            style: const TextStyle(
              color: Colors.white,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
      ),
    ],
    if (beat.kind == ScreenKind.form) ...[
      const SizedBox(height: 14),
      ExcludeSemantics(
        child: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            border: Border.all(color: const Color(0xffb9c7d2)),
            borderRadius: BorderRadius.circular(6),
          ),
          child: const Row(
            children: [
              Icon(Icons.edit_outlined, size: 17, color: Color(0xff6f8393)),
              SizedBox(width: 10),
              Expanded(
                child: Text(
                  '••••  ••••',
                  style: TextStyle(color: Color(0xff62778a)),
                ),
              ),
            ],
          ),
        ),
      ),
    ],
    if (beat.kind == ScreenKind.upload) ...[
      const SizedBox(height: 14),
      Wrap(
        spacing: 12,
        runSpacing: 8,
        children: [
          _document(Icons.badge_outlined, 'ID picture'),
          if (beat.body.contains('selfie'))
            _document(Icons.person_outline, 'Selfie'),
        ],
      ),
    ],
    if (beat.effect != SceneEffect.none) ...[
      const SizedBox(height: 14),
      ExcludeSemantics(
        child: SizedBox(
          height: 62,
          child: CustomPaint(
            key: Key('scene-effect-${beat.effect.name}'),
            painter: _ScreenEffect(beat.effect, progress, reduced),
          ),
        ),
      ),
    ],
  ];
  Widget _document(IconData icon, String label) => Container(
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      color: const Color(0xffe1e9ed),
      borderRadius: BorderRadius.circular(9),
    ),
    child: Column(
      children: [
        Icon(icon, size: 38, color: const Color(0xff4a657b)),
        Text(label, style: const TextStyle(fontSize: 12)),
      ],
    ),
  );
  List<Widget> _poster() => [
    const Center(
      child: Icon(Icons.checkroom, size: 62, color: Color(0xff4b7768)),
    ),
    const SizedBox(height: 12),
    const Text(
      'FREE SCHOOL HOODIE',
      textAlign: TextAlign.center,
      style: TextStyle(
        fontSize: 25,
        fontWeight: FontWeight.w900,
        color: Color(0xff284b48),
      ),
    ),
    const SizedBox(height: 18),
    Center(
      child: SizedBox(
        width: 136,
        height: 136,
        child: CustomPaint(
          painter: _PosterSticker(
            covered: beat.effect == SceneEffect.coverSticker,
            progress: progress,
            reduced: reduced,
          ),
        ),
      ),
    ),
    const SizedBox(height: 16),
    Text(
      beat.staffConversation
          ? 'The added sticker is not part of a school giveaway.'
          : 'Scan today. Sign in with your school account to claim yours.',
      textAlign: TextAlign.center,
    ),
    if (beat.effect == SceneEffect.coverSticker)
      const Padding(
        padding: EdgeInsets.only(top: 12),
        child: Text(
          'Sticker blocked · Reported to school',
          textAlign: TextAlign.center,
          style: TextStyle(fontWeight: FontWeight.w700),
        ),
      ),
  ];
  IconData get _icon => switch (beat.kind) {
    ScreenKind.text || ScreenKind.chat => Icons.chat_bubble_outline,
    ScreenKind.email => Icons.mail_outline,
    ScreenKind.form => Icons.article_outlined,
    ScreenKind.account => Icons.manage_accounts_outlined,
    ScreenKind.call => Icons.phone_in_talk_outlined,
    ScreenKind.poster => Icons.checkroom,
    ScreenKind.warning => Icons.warning_amber_rounded,
    ScreenKind.files => Icons.folder_open,
    ScreenKind.report => Icons.assignment_turned_in_outlined,
    ScreenKind.upload => Icons.upload_file,
  };
}

class _ScreenEffect extends CustomPainter {
  const _ScreenEffect(this.effect, this.progress, this.reduced);
  final SceneEffect effect;
  final double progress;
  final bool reduced;
  @override
  void paint(Canvas c, Size s) {
    final t = reduced ? 1.0 : sceneEase(progress);
    const ink = Color(0xff56788a);
    void icon(IconData data, Offset at, {Color color = ink}) {
      final p = TextPainter(
        text: TextSpan(
          text: String.fromCharCode(data.codePoint),
          style: TextStyle(
            fontFamily: data.fontFamily,
            fontSize: 34,
            color: color,
          ),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      p.paint(c, at);
    }

    switch (effect) {
      case SceneEffect.delivery:
        c.drawLine(
          Offset(8, 48),
          Offset(s.width - 8, 48),
          Paint()
            ..color = const Color(0xffbdccd4)
            ..strokeWidth = 3,
        );
        icon(Icons.local_shipping_outlined, Offset(8 + (s.width - 66) * t, 10));
        icon(Icons.home_outlined, Offset(s.width - 38, 8));
      case SceneEffect.sending:
        icon(Icons.phone_android, const Offset(0, 13));
        icon(Icons.cloud_outlined, Offset(s.width - 42, 13));
        for (var i = 0; i < 4; i++) {
          final x =
              34 + (s.width - 85) * sceneEase(((t - .1 * i) / .65).clamp(0, 1));
          c.drawCircle(Offset(x, 29), 3, Paint()..color = ink);
        }
      case SceneEffect.remoteCursor:
        icon(Icons.folder_open, const Offset(8, 12));
        icon(Icons.account_box_outlined, Offset(s.width - 58, 12));
        icon(
          Icons.near_me,
          Offset(45 + (s.width - 120) * t, 20 - 12 * math.sin(t * math.pi)),
          color: const Color(0xffa56641),
        );
      case SceneEffect.disconnected:
        icon(Icons.wifi_off, const Offset(8, 12));
        icon(Icons.pan_tool_outlined, Offset(s.width - 52, 12));
        c.drawLine(
          const Offset(54, 31),
          Offset(s.width - 62, 31),
          Paint()
            ..color = const Color(0xffadbcc5)
            ..strokeWidth = 2,
        );
      case SceneEffect.lock:
        icon(Icons.lock_outline, Offset(s.width / 2 - 18, 12));
      case SceneEffect.report:
        icon(Icons.task_alt, Offset(s.width / 2 - 18, 12));
      case SceneEffect.alerts:
        for (var i = 0; i < 3; i++) {
          if (reduced || t >= i * .25) {
            icon(
              Icons.mark_email_unread_outlined,
              Offset(8 + i * 42.0, 15 - i * 5.0),
            );
          }
        }
      case SceneEffect.coverSticker:
        icon(Icons.hide_image_outlined, Offset(s.width / 2 - 18, 12));
      case SceneEffect.none:
        break;
    }
  }

  @override
  bool shouldRepaint(_ScreenEffect old) =>
      effect != old.effect ||
      progress != old.progress ||
      reduced != old.reduced;
}

class _PosterSticker extends CustomPainter {
  const _PosterSticker({
    required this.covered,
    required this.progress,
    required this.reduced,
  });
  final bool covered, reduced;
  final double progress;
  @override
  void paint(Canvas c, Size s) {
    c.drawRect(Offset.zero & s, Paint()..color = const Color(0xffe0d1b5));
    c.drawRect(
      Rect.fromLTWH(9, 9, s.width - 18, s.height - 18),
      Paint()..color = const Color(0xffaab4ac),
    );
    c.save();
    c.translate(s.width / 2, s.height / 2);
    c.rotate(-.12);
    c.drawRect(
      const Rect.fromLTWH(-48, -47, 98, 99),
      Paint()..color = const Color(0xfffcfbf5),
    );
    // Deliberately incomplete, non-scannable visual; not an encoded destination.
    for (var y = 0; y < 5; y++) {
      for (var x = 0; x < 5; x++) {
        if ((x + y) % 3 != 0) {
          c.drawRect(
            Rect.fromLTWH(-36 + x * 15.0, -35 + y * 15.0, 9, 9),
            Paint()..color = const Color(0xff324b54),
          );
        }
      }
    }
    c.restore();
    if (covered) {
      final t = reduced ? 1.0 : sceneEase((progress - .4) / .45);
      c.drawRect(
        Rect.fromLTWH(0, 0, s.width, s.height * t),
        Paint()..color = const Color(0xffd9bc7f),
      );
      if (t > .9) {
        final p = TextPainter(
          text: const TextSpan(
            text: 'DO NOT SCAN',
            style: TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.bold,
              color: Color(0xff473e2e),
            ),
          ),
          textDirection: TextDirection.ltr,
        )..layout();
        p.paint(c, Offset((s.width - p.width) / 2, (s.height - p.height) / 2));
      }
    }
  }

  @override
  bool shouldRepaint(_PosterSticker old) =>
      old.covered != covered ||
      old.progress != progress ||
      old.reduced != reduced;
}
