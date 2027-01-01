import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../learning_studio/application/learning_studio_controller.dart';
import '../../learning_studio/presentation/case_plans.dart';
import 'byte_hero.dart';
import 'daily_card.dart';

const _base = Color(0xff080e1b);
const _blue = Color(0xff83baff);
const _soft = Color(0xffbdcce3);

class ByteHome extends StatefulWidget {
  const ByteHome({
    required this.studio,
    required this.onNavigate,
    required this.profile,
    required this.accountEnabled,
    this.jumpToDaily = false,
    super.key,
  });

  final LearningStudioController studio;
  final ValueChanged<String> onNavigate;
  final Widget profile;
  final bool accountEnabled;
  final bool jumpToDaily;

  @override
  State<ByteHome> createState() => _ByteHomeState();
}

class _ByteHomeState extends State<ByteHome> with WidgetsBindingObserver {
  final _scroll = ScrollController();
  final _challenge = GlobalKey();
  Timer? _tomorrow;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      _watchDay();
      if (widget.jumpToDaily) _go('daily');
      if (widget.studio.signedIn) unawaited(widget.studio.load());
    });
  }

  void _watchDay() {
    _tomorrow?.cancel();
    final now = DateTime.now();
    widget.studio.daily.newDay(now);
    final next = DateTime(now.year, now.month, now.day + 1);
    _tomorrow = Timer(next.difference(now), _watchDay);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) _watchDay();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _tomorrow?.cancel();
    _scroll.dispose();
    super.dispose();
  }

  Duration get _motion => MediaQuery.disableAnimationsOf(context)
      ? Duration.zero
      : const Duration(milliseconds: 390);

  void _go(String path) {
    if (path == '/') {
      if (_motion == Duration.zero) {
        _scroll.jumpTo(0);
      } else {
        _scroll.animateTo(0, duration: _motion, curve: Curves.easeOut);
      }
    } else if (path == 'daily') {
      final target = _challenge.currentContext;
      if (target != null) {
        Scrollable.ensureVisible(target, duration: _motion, alignment: .1, curve: Curves.easeOut);
      }
    } else {
      widget.onNavigate(path);
    }
  }

  @override
  Widget build(BuildContext context) {
    final studio = widget.studio;
    return Scaffold(
      key: const Key('byte-home'),
      backgroundColor: _base,
      body: SafeArea(
        child: ListenableBuilder(
          listenable: Listenable.merge([studio, studio.daily]),
          builder: (context, _) => LayoutBuilder(
            builder: (context, bounds) {
              final width = bounds.maxWidth;
              final scale = MediaQuery.textScalerOf(context).scale(16) / 16;
              final edge = width < 600 ? 18.0 : width < 900 ? 32.0 : 52.0;
              final room = math.min(1152.0, width - edge * 2);
              final stacked = room < 815 * scale;
              final side = (width - room) / 2;
              final resume = studio.continueLesson();
              final prior = resume != null && !studio.completedLessonIds.contains(resume.lessonId)
                  ? resume : null;
              final next = prior ?? (studio.completedLessonIds.isEmpty ? null : studio.recommendation());
              final name = next == null ? null : casePlans[next.lessonId]?.name ?? next.title;
              return Column(
                children: [
                  ByteHeader(
                    side: side,
                    onGo: _go,
                    profile: widget.profile,
                    compact: room < 895 * math.max(1.0, scale),
                    dailyDone: studio.daily.dailyDone,
                    accounts: widget.accountEnabled,
                  ),
                  Expanded(
                    child: SingleChildScrollView(
                      controller: _scroll,
                      child: Column(
                        children: [
                          Container(
                            width: width,
                            padding: EdgeInsets.symmetric(horizontal: side),
                            decoration: BoxDecoration(
                              gradient: RadialGradient(
                                center: stacked ? const Alignment(0, -.43) : const Alignment(.49, -.04),
                                radius: stacked ? .77 : .94,
                                colors: const [Color(0xff163d82), Color(0xff0d2146), _base],
                                stops: const [0, .48, 1],
                              ),
                            ),
                            child: _Hero(
                              width: room,
                              stacked: stacked,
                              label: name,
                              resume: prior != null,
                              analyze: () => _go('/analyze'),
                              learn: () => _go(next == null ? '/learn' : '/learn/lesson/${next.lessonId}'),
                            ),
                          ),
                          SizedBox(
                            width: room,
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [
                                DailyCard(key: _challenge, puzzle: studio.daily),
                                SizedBox(height: stacked ? 32 : 44),
                                const Text(
                                  'Explore CurrentZero',
                                  style: TextStyle(fontSize: 29, fontWeight: FontWeight.w800, letterSpacing: -.8),
                                ),
                                const SizedBox(height: 21),
                                _Activities(stacked: stacked, onGo: _go),
                                const SizedBox(height: 40),
                                const Divider(color: Color(0xff243149), height: 1),
                                const SizedBox(height: 14),
                                Wrap(
                                  alignment: WrapAlignment.spaceBetween,
                                  crossAxisAlignment: WrapCrossAlignment.center,
                                  spacing: 16,
                                  children: [
                                    TextButton.icon(
                                      onPressed: () => _go('/introduction'),
                                      icon: const Icon(Icons.help_outline_rounded, size: 20),
                                      label: const Text('How CurrentZero works'),
                                    ),
                                    TextButton.icon(
                                      onPressed: () => _go('/preferences'),
                                      icon: const Icon(Icons.tune_rounded, size: 20),
                                      label: const Text('Display preferences'),
                                    ),
                                  ],
                                ),
                                const SizedBox(height: 26),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class ByteHeader extends StatelessWidget {
  const ByteHeader({required this.side, required this.onGo, required this.profile,
    required this.compact, required this.dailyDone, required this.accounts,
    this.selected = '/', super.key});

  final String selected;

  final double side;
  final ValueChanged<String> onGo;
  final Widget profile;
  final bool compact;
  final bool dailyDone;
  final bool accounts;

  @override
  Widget build(BuildContext context) {
    final links = <String, String>{
      '/': 'Home',
      '/analyze': 'Analyze',
      '/learn': 'Learn',
      '/learn/games': 'Play',
    };
    final more = <String, String>{
      if (compact) ...links,
      if (compact) 'daily': 'Daily challenge',
      if (accounts) '/progress': 'Progress',
      if (accounts) '/history': 'History',
    };
    final logo = InkWell(
      onTap: () => onGo('/'),
      borderRadius: BorderRadius.circular(12),
      child: const SizedBox(
        height: 48,
        child: FittedBox(
          fit: BoxFit.scaleDown,
          child: Row(children: [
            Icon(Icons.verified_user_rounded, size: 35, color: _blue),
            SizedBox(width: 9),
            Text.rich(
              TextSpan(text: 'Current', children: [
                TextSpan(text: 'Zero', style: TextStyle(color: _blue)),
              ]),
              style: TextStyle(fontWeight: FontWeight.w800, fontSize: 25, letterSpacing: -.9),
            ),
          ]),
        ),
      ),
    );
    return Container(
      padding: EdgeInsets.symmetric(horizontal: side),
      height: compact ? 70 : 82,
      decoration: const BoxDecoration(
        color: Color(0xff090f1c),
        border: Border(bottom: BorderSide(color: Color(0xff202b40))),
      ),
      child: Row(
        children: [
          Expanded(
            flex: 2,
            child: Align(alignment: Alignment.centerLeft, child: logo),
          ),
          if (!compact) ...[
            for (final entry in links.entries)
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 5),
                child: Semantics(
                  selected: entry.key == selected,
                  child: TextButton(
                    onPressed: () => onGo(entry.key),
                    style: TextButton.styleFrom(
                      foregroundColor: entry.key == selected ? _blue : _soft,
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 17),
                    ),
                    child: Text(entry.value, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
                  ),
                ),
              ),
            const Spacer(),
            OutlinedButton.icon(
              icon: Icon(dailyDone ? Icons.check_circle_rounded : Icons.bolt_rounded, size: 22),
              label: Text(dailyDone ? 'Daily complete' : 'Daily challenge'),
              onPressed: () => onGo('daily'),
              style: OutlinedButton.styleFrom(
                backgroundColor: const Color(0xff211f1d),
                foregroundColor: const Color(0xffffd776),
                side: const BorderSide(color: Color(0xff564629)),
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 13),
                textStyle: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700),
              ),
            ),
            const SizedBox(width: 14),
          ],
          profile,
          if (more.isNotEmpty)
            PopupMenuButton<String>(
              icon: Icon(compact ? Icons.menu_rounded : Icons.more_horiz),
              tooltip: 'More destinations',
              onSelected: onGo,
              itemBuilder: (_) => [
                for (final item in more.entries)
                  PopupMenuItem(value: item.key, child: Text(item.value)),
              ],
            ),
        ],
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero({required this.width, required this.stacked, required this.label,
    required this.resume, required this.analyze, required this.learn});
  final double width;
  final bool stacked;
  final String? label;
  final bool resume;
  final VoidCallback analyze;
  final VoidCallback learn;

  @override
  Widget build(BuildContext context) {
    final size = stacked ? (width * .105).clamp(32.0, 54.0) : width * .0535;
    final title = TextStyle(
      color: const Color(0xfff8faff), fontSize: size, fontWeight: FontWeight.w800,
      height: 1.1, letterSpacing: -size * .04,
    );
    final align = stacked ? TextAlign.center : TextAlign.start;
    final headline = Column(
      crossAxisAlignment: stacked ? CrossAxisAlignment.center : CrossAxisAlignment.start,
      children: [
        Text('The internet is tricky.', style: title, textAlign: align),
        const SizedBox(height: 4),
        ShaderMask(
          blendMode: BlendMode.srcIn,
          shaderCallback: (rect) => const LinearGradient(
            colors: [Color(0xff79e5ff), Color(0xff72b6ff), Color(0xff8e9aff)],
          ).createShader(rect),
          child: Text('Let’s outsmart it.', style: title, textAlign: align),
        ),
      ],
    );
    final details = Column(
      crossAxisAlignment: stacked ? CrossAxisAlignment.center : CrossAxisAlignment.start,
      children: [
        ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 520),
          child: Text(
            label == null
                ? 'Spot scams, check suspicious messages, and build your cybersecurity skills with Byte.'
                : resume ? 'Welcome back! Pick up where you left off in “$label”.'
                : 'Welcome back! Up next with Byte — $label.',
            textAlign: align,
            style: TextStyle(color: _soft, fontSize: stacked ? 18 : 20, height: 1.48),
          ),
        ),
        const SizedBox(height: 28),
        LayoutBuilder(builder: (context, box) {
          final narrow = box.maxWidth < 460 * MediaQuery.textScalerOf(context).scale(16) / 16;
          ButtonStyle style(bool primary) => FilledButton.styleFrom(
            minimumSize: Size(narrow ? box.maxWidth : 0, 56),
            padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 16),
            backgroundColor: primary ? const Color(0xff88c2ff) : const Color(0xff101c31),
            foregroundColor: primary ? const Color(0xff07172e) : Colors.white,
            side: primary ? null : const BorderSide(color: Color(0xff455b7b), width: 1.3),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
            textStyle: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
          );
          return Wrap(
            spacing: 14, runSpacing: 12,
            alignment: stacked ? WrapAlignment.center : WrapAlignment.start,
            children: [
              FilledButton.icon(
                key: const Key('home-check'),
                onPressed: analyze,
                style: style(true),
                icon: const Icon(Icons.document_scanner_outlined, size: 22),
                label: const Text('Check for a scam'),
              ),
              FilledButton.icon(
                key: const Key('home-learn'),
                onPressed: learn,
                style: style(false),
                icon: const Icon(Icons.auto_stories_outlined, size: 22),
                label: Text(label == null ? 'Start learning' : resume ? 'Continue lesson' : 'Next lesson'),
              ),
            ],
          );
        }),
      ],
    );
    const art = ByteHero();
    if (stacked) {
      return Padding(
        padding: const EdgeInsets.only(top: 30, bottom: 36),
        child: Column(
          children: [
            headline,
            const SizedBox(height: 6),
            SizedBox(width: math.min(width, 440), height: (width * .67).clamp(205.0, 310.0), child: art),
            const SizedBox(height: 8),
            details,
          ],
        ),
      );
    }
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 30),
      child: Row(
        children: [
          Expanded(
            flex: 54,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [headline, const SizedBox(height: 21), details],
            ),
          ),
          Expanded(flex: 46, child: SizedBox(height: math.max(352, width * .36), child: art)),
        ],
      ),
    );
  }
}

class _Activities extends StatelessWidget {
  const _Activities({required this.stacked, required this.onGo});
  final bool stacked;
  final ValueChanged<String> onGo;

  @override
  Widget build(BuildContext context) {
    final cards = [
      _Activity(0, 'Investigate', 'Check links, messages and QR codes.', _blue, () => onGo('/analyze')),
      _Activity(1, 'Learn', 'Work through real-world scenarios with Byte.', const Color(0xff76e5b0), () => onGo('/learn')),
      _Activity(2, 'Play', 'Test your instincts in quick cybersecurity games.', const Color(0xffff91c9), () => onGo('/learn/games')),
    ];
    if (stacked) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [cards[0], const SizedBox(height: 14), cards[1], const SizedBox(height: 14), cards[2]],
      );
    }
    return IntrinsicHeight(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          for (final card in cards) ...[
            if (card.index != 0) const SizedBox(width: 20),
            Expanded(child: card),
          ],
        ],
      ),
    );
  }
}

class _Activity extends StatefulWidget {
  const _Activity(this.index, this.title, this.copy, this.color, this.onTap);
  final int index;
  final String title;
  final String copy;
  final Color color;
  final VoidCallback onTap;
  @override
  State<_Activity> createState() => _ActivityState();
}

class _ActivityState extends State<_Activity> {
  bool _hover = false;
  bool _focus = false;
  @override
  Widget build(BuildContext context) {
    final active = _hover || _focus;
    final time = MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 180);
    final color = widget.color;
    return InkWell(
      key: Key('explore-${widget.index}'),
      borderRadius: BorderRadius.circular(22),
      onTap: widget.onTap,
      onHover: (v) => setState(() => _hover = v),
      onFocusChange: (v) => setState(() => _focus = v),
      child: AnimatedContainer(
        duration: time,
        padding: const EdgeInsets.fromLTRB(24, 18, 24, 26),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(22),
          border: Border.all(color: color.withValues(alpha: active ? .88 : .32)),
          gradient: LinearGradient(
            begin: Alignment.topRight,
            end: Alignment.bottomLeft,
            colors: [Color.alphaBlend(color.withValues(alpha: active ? .23 : .12), _base), const Color(0xff101727)],
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            AnimatedSlide(
              duration: time,
              offset: active ? const Offset(0, -.065) : Offset.zero,
              child: SizedBox.square(
                dimension: 86,
                child: ClipRect(
                  child: OverflowBox(
                    minWidth: 258, maxWidth: 258,
                    alignment: Alignment(1.0 * widget.index - 1, 0),
                    child: const Image(
                      image: ExactAssetImage('assets/home/activities.webp'),
                      width: 258, height: 86, excludeFromSemantics: true,
                    ),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 12),
            Text(widget.title, style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: color)),
            const SizedBox(height: 8),
            Text(widget.copy, style: const TextStyle(fontSize: 17, height: 1.45, color: _soft)),
          ],
        ),
      ),
    );
  }
}
