import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'case_plans.dart';
import 'chapter_challenge.dart';
import 'chapter_trail.dart';

const _ink = Color(0xff080e1b);
const _muted = Color(0xffb9cbe4);
const _line = Color(0xff273650);
const _gold = Color(0xffffd46e);
const _paper = Color(0xff101a2b);

extension on LearningPath {
  Color get accent => const [Color(0xff89c6ff), Color(0xff6eebcb), Color(0xffdaa5ff)][pathId.index];
  Color get glow => const [Color(0xff194b99), Color(0xff0a5c5e), Color(0xff5f3093)][pathId.index];
  String get intro => const [
    'Spot the tricks behind a message and protect your accounts.',
    'Inspect links, payments and messages for signs of a scam.',
    'Trace threats across apps and networks, then decide how to respond.',
  ][pathId.index];
}

class CaseStudio extends StatefulWidget {
  const CaseStudio({
    required this.catalog, required this.controller, required this.onNavigate,
    this.initialChapter, super.key,
  });

  final LearningCatalog catalog;
  final LearningStudioController controller;
  final ValueChanged<String> onNavigate;
  final String? initialChapter;

  @override
  State<CaseStudio> createState() => _CaseStudioState();
}

class _CaseStudioState extends State<CaseStudio> with WidgetsBindingObserver {
  final _scroll = ScrollController();
  Timer? _midnight;
  LearningPathId? _selected;
  LearningStudioController get studio => widget.controller;
  List<LearningPath> get chapters => [...widget.catalog.paths]..sort((a,b) => a.order.compareTo(b.order));
  Set<String> get done => studio.completedLessonIds;
  LearningLesson? get resume => studio.continueLesson();

  @override
  void initState() {
    super.initState();
    _selected = widget.catalog.path(widget.initialChapter ?? '')?.pathId;
    WidgetsBinding.instance.addObserver(this);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _scheduleDay();
    });
  }

  void _scheduleDay() {
    _midnight?.cancel();
    final now = DateTime.now();
    studio.refreshDay(now);
    _midnight = Timer(DateTime(now.year, now.month, now.day + 1).difference(now), _scheduleDay);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) _scheduleDay();
  }

  @override
  void dispose() {
    _midnight?.cancel();
    WidgetsBinding.instance.removeObserver(this);
    _scroll.dispose();
    super.dispose();
  }

  bool _cleared(LearningPath path) => path.lessonIds.every(done.contains) &&
      studio.checkpoints.contains(path.pathId);

  LearningPath get current {
    final preferred = _selected ?? resume?.pathId;
    return chapters.where((path) => path.pathId == preferred).firstOrNull ??
        chapters.where((path) => !_cleared(path)).firstOrNull ?? chapters.last;
  }

  void _select(LearningPath path) {
    setState(() => _selected = path.pathId);
    if (_scroll.hasClients) _scroll.jumpTo(0);
  }

  Future<void> _chooseChapter() async {
    final selected = await showModalBottomSheet<LearningPath>(
      context: context, isScrollControlled: true, useSafeArea: true,
      backgroundColor: _paper, showDragHandle: true,
      builder: (ctx) => SingleChildScrollView(
        child: SafeArea(child: _Chapters(
          paths: chapters, chosen: current, studio: studio,
          choose: (chapter) => Navigator.pop(ctx, chapter),
        )),
      ),
    );
    if (mounted && selected != null) _select(selected);
  }

  Future<void> _challenge(LearningPath chapter) async {
    final goNext = await showDialog<bool>(
      context: context,
      barrierColor: Colors.black.withValues(alpha: .72),
      builder: (_) => ChapterChallenge(
        path: chapter.pathId, color: chapter.accent,
        onSolved: () => studio.solveCheckpoint(chapter.pathId),
        canAdvance: chapter.lessonIds.every(done.contains) &&
            chapters.any((p) => p.order > chapter.order && !_cleared(p)),
      ),
    );
    if (mounted && goNext == true) {
      final next = chapters.where((p) => p.order > chapter.order && !_cleared(p)).firstOrNull;
      if (next != null) _select(next);
    }
  }

  void _lesson(String id) => widget.onNavigate('/learn/lesson/$id');

  @override
  Widget build(BuildContext context) {
    final path = current;
    final lessons = [
      for (final id in path.lessonIds)
        ?widget.catalog.lesson(id),
    ];
    final prior = resume;
    final continuing = prior != null && prior.pathId == path.pathId;
    final target = continuing ? prior : lessons.where((l) => !done.contains(l.lessonId)).firstOrNull;
    final finished = widget.catalog.lessons.every((l) => done.contains(l.lessonId));
    final other = chapters.where((p) => !_cleared(p)).firstOrNull;
    final checkpoint = target == null && !studio.checkpoints.contains(path.pathId);
    final action = finished ? 'Practice with a game'
        : continuing ? 'Continue lesson'
        : target != null ? (path.lessonIds.any(done.contains) ? 'Start next lesson' : 'Start learning')
        : checkpoint ? 'Take the challenge' : 'Continue journey';
    void primary() {
      if (finished) {
        widget.onNavigate('/learn/games');
      } else if (target != null) {
        _lesson(target.lessonId);
      } else if (checkpoint) {
        _challenge(path);
      } else if (other != null) {
        _select(other);
      }
    }

    return LayoutBuilder(builder: (context, box) {
      final width = box.maxWidth;
      final edge = width < 600 ? 18.0 : width < 900 ? 32.0 : 52.0;
      final room = math.min(1152.0, width - edge * 2);
      final scale = MediaQuery.textScalerOf(context).scale(16) / 16;
      final wide = room >= 900 * math.max(1.0, scale);
      final heading = Text('Byte’s Learning Studio', style: TextStyle(
        fontSize: wide ? 40 : 30, height: 1.14, fontWeight: FontWeight.w800,
        letterSpacing: -1.15, color: const Color(0xfff5f8ff),
      ));
      final intro = _Banner(
        path: path, label: action, activate: primary,
        subtitle: continuing ? 'Pick up where you left off in “${casePlans[prior.lessonId]?.name ?? prior.title}”.'
            : _cleared(path) ? 'You finished every lesson and the chapter challenge.' : path.intro,
      );
      final challenge = checkpointTitles[path.pathId.index];
      final course = Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        intro,
        ChapterTrail(
          key: ValueKey(path.pathId), lessons: lessons,
          done: done, nextId: target?.lessonId, accent: path.accent,
          checkpointTitle: challenge, solved: studio.checkpoints.contains(path.pathId),
          open: _lesson, play: () => _challenge(path),
        ),
        if (_cleared(path) && other != null)
          Center(child: FilledButton(
            onPressed: () => _select(other),
            child: Text('Go to ${other.title}'),
          )),
      ]);
      final practice = Wrap(
        alignment: WrapAlignment.center, spacing: 16, runSpacing: 4,
        children: [
          TextButton.icon(
            onPressed: () => widget.onNavigate('/learn/games'),
            icon: const Icon(Icons.sports_esports_rounded, color: Color(0xffff99c8)),
            label: const Text('Games', style: TextStyle(color: _muted, fontSize: 16)),
          ),
          TextButton.icon(
            onPressed: () => widget.onNavigate('/learn/history'),
            icon: const Icon(Icons.history_edu_rounded, color: _gold),
            label: const Text('History Lab', style: TextStyle(color: _muted, fontSize: 16)),
          ),
        ],
      );
      final aside = Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        _Chapters(paths: chapters, chosen: path, studio: studio, choose: _select),
        const SizedBox(height: 18),
        Material(
          color: _paper,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(22),
            side: const BorderSide(color: _line)),
          child: InkWell(
            key: const Key('checkpoint-shortcut'),
            borderRadius: BorderRadius.circular(22),
            onTap: () => _challenge(path),
            child: Padding(
              padding: const EdgeInsets.all(22),
              child: Row(children: [
                Icon(studio.checkpoints.contains(path.pathId) ? Icons.check_circle_rounded
                    : Icons.emoji_events_rounded, size: 38, color: _gold),
                const SizedBox(width: 15),
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(studio.checkpoints.contains(path.pathId) ? 'Replay challenge' : 'Chapter challenge',
                      style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: _gold)),
                  const SizedBox(height: 4),
                  Text(challenge, style: const TextStyle(
                    fontSize: 19, fontWeight: FontWeight.w700, color: Colors.white)),
                ])),
              ]),
            ),
          ),
        ),
        const SizedBox(height: 14),
        practice,
      ]);
      return SingleChildScrollView(
        key: const Key('case-studio'), controller: _scroll,
        padding: EdgeInsets.fromLTRB((width-room)/2, wide ? 34 : 22, (width-room)/2, 48),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          if (wide)
            Row(children: [Expanded(child: heading), _Goal(studio)])
          else ...[
            heading,
            const SizedBox(height: 14),
            Wrap(alignment: WrapAlignment.spaceBetween, spacing: 8, runSpacing: 8,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                _Goal(studio),
                TextButton.icon(
                  key: const Key('pick-chapter'),
                  onPressed: _chooseChapter,
                  icon: const Icon(Icons.layers_rounded, size: 21),
                  label: const Text('Chapters', style: TextStyle(fontSize: 16)),
                ),
              ]),
          ],
          SizedBox(height: wide ? 26 : 16),
          if (wide) Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Expanded(flex: 67, child: course),
            const SizedBox(width: 28),
            // Only pin when every control fits. Short windows and larger
            // text keep the ordinary scroll behavior so nothing is clipped.
            Expanded(
              flex: 33,
              child: box.maxHeight < 665 * math.max(1.0, scale)
                  ? aside
                  : AnimatedBuilder(
                      animation: _scroll,
                      child: aside,
                      builder: (context, child) => Transform.translate(
                        offset: Offset(0, _scroll.hasClients
                            ? math.max(0.0, _scroll.offset - 90) : 0),
                        child: child,
                      ),
                    ),
            ),
          ]) else ...[course, const SizedBox(height: 24), practice],
          if (studio.offline)
            const Text('Using offline lessons.', style: TextStyle(fontSize: 16, color: _muted)),
        ]),
      );
    });
  }
}

class _Island extends StatelessWidget {
  const _Island(this.path, this.size);
  final LearningPath path;
  final double size;

  @override
  Widget build(BuildContext context) => SizedBox.square(
    dimension: size, child: ClipRect(child: OverflowBox(
      minWidth: size * 3, maxWidth: size * 3,
      alignment: Alignment(path.pathId.index - 1.0, 0),
      child: Image(
        image: const ExactAssetImage('assets/home/chapters.webp'),
        width: size * 3, height: size, excludeFromSemantics: true,
        filterQuality: FilterQuality.medium,
      ),
    )),
  );
}

class _Banner extends StatelessWidget {
  const _Banner({required this.path, required this.label, required this.activate, required this.subtitle});
  final LearningPath path;
  final String label;
  final VoidCallback activate;
  final String subtitle;

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, box) {
    final scale = MediaQuery.textScalerOf(context).scale(16)/16;
    final small = box.maxWidth < 510 * scale;
    final inset = small ? 20.0 : 30.0;
    final artSize = small ? math.min(box.maxWidth * .26, 108.0) : math.min(218.0, box.maxWidth * .32);
    final headline = Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text('CHAPTER ${path.order}', style: TextStyle(fontSize: 14, letterSpacing: 1.7,
        fontWeight: FontWeight.w800, color: path.accent)),
      const SizedBox(height: 7),
      Text(path.title, key: const Key('case-studio-title'), style: TextStyle(
        color: Colors.white, fontSize: small ? 28 : 36,
        letterSpacing: -.8, height: 1.12, fontWeight: FontWeight.w800)),
    ]);
    final art = AnimatedSwitcher(
      duration: MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 310),
      child: KeyedSubtree(key: ValueKey(path.pathId), child: _Island(path, artSize)),
    );
    final tiny = box.maxWidth < 320 * scale;
    final copy = Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      if (!small) headline else if (tiny) ...[
        Center(child: art), const SizedBox(height: 10), headline,
      ] else Row(children: [Expanded(child: headline), art]),
      const SizedBox(height: 10),
      Text(subtitle, style: const TextStyle(fontSize: 18, height: 1.36, color: Color(0xffdceaff))),
      const SizedBox(height: 21),
      FilledButton.icon(
        key: const Key('case-studio-primary'),
        onPressed: activate,
        style: FilledButton.styleFrom(
          foregroundColor: _ink, backgroundColor: path.accent,
          padding: const EdgeInsets.symmetric(horizontal: 21, vertical: 15),
          minimumSize: Size(small ? double.infinity : 0, 52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
        ),
        icon: const Icon(Icons.play_arrow_rounded, size: 25),
        label: Text(label, textAlign: TextAlign.center,
            style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
      ),
    ]);
    return AnimatedContainer(
      duration: MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds: 300),
      padding: EdgeInsets.fromLTRB(inset, small ? 20 : 25, inset, small ? 21 : 25),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(26),
        border: Border.all(color: path.accent.withValues(alpha: .36)),
        gradient: RadialGradient(
          center: const Alignment(.64,-.15), radius: 1.65,
          colors: [path.glow, Color.alphaBlend(path.glow.withValues(alpha: .32), _paper), _paper],
        ),
      ),
      child: small ? copy : Row(children: [
        Expanded(child: copy), const SizedBox(width: 14), art,
      ]),
    );
  });
}

class _Chapters extends StatelessWidget {
  const _Chapters({required this.paths, required this.chosen, required this.studio, required this.choose});
  final List<LearningPath> paths;
  final LearningPath chosen;
  final LearningStudioController studio;
  final ValueChanged<LearningPath> choose;

  @override
  Widget build(BuildContext context) => Material(
    color: _paper,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(23), side: const BorderSide(color: _line)),
    child: Padding(
      padding: const EdgeInsets.fromLTRB(13, 22, 13, 12),
      child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        const Padding(
          padding: EdgeInsets.fromLTRB(10,0,10,14),
          child: Text('Chapters', style: TextStyle(fontSize: 23,
            fontWeight: FontWeight.w800, color: Colors.white, letterSpacing: -.5)),
        ),
        for (final chapter in paths) _entry(chapter),
      ]),
    ),
  );

  Widget _entry(LearningPath chapter) {
    final picked = chapter.pathId == chosen.pathId;
    final count = chapter.lessonIds.where(studio.completedLessonIds.contains).length;
    final total = chapter.lessonIds.length;
    final color = chapter.accent;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Semantics(
        selected: picked,
        child: Material(
          color: picked ? color.withValues(alpha: .11) : Colors.transparent,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16),
            side: BorderSide(color: picked ? color.withValues(alpha: .5) : Colors.transparent)),
          child: InkWell(
            key: Key('chapter-${chapter.wireId}'),
            borderRadius: BorderRadius.circular(16),
            onTap: () => choose(chapter),
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 15, horizontal: 11),
              child: Row(children: [
                _Island(chapter, 60), const SizedBox(width: 13),
                Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(chapter.title, style: TextStyle(fontSize: 19, fontWeight: FontWeight.w700,
                    color: picked ? color : const Color(0xffecf1fc))),
                  const SizedBox(height: 6),
                  Text('$count of $total lessons', style: const TextStyle(fontSize: 15, color: _muted)),
                  const SizedBox(height: 10),
                  LinearProgressIndicator(
                    value: total == 0 ? 0 : count / total, color: color,
                    minHeight: 6, borderRadius: BorderRadius.circular(10),
                    backgroundColor: const Color(0xff34445e),
                  ),
                ])),
                if (count == total && studio.checkpoints.contains(chapter.pathId))
                  Icon(Icons.verified_rounded, color: color),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

class _Goal extends StatelessWidget {
  const _Goal(this.studio);
  final LearningStudioController studio;

  Future<void> _edit(BuildContext context) async {
    final next = await showDialog<int>(
      context: context,
      builder: (ctx) => AlertDialog(
        scrollable: true, backgroundColor: _paper,
        insetPadding: const EdgeInsets.all(15),
        title: const Text('Daily goal', style: TextStyle(fontSize: 26, fontWeight: FontWeight.bold)),
        content: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          const Text('Each different lesson or chapter challenge you finish today counts once.',
            style: TextStyle(fontSize: 17, height: 1.4, color: _muted)),
          const SizedBox(height: 18),
          for (final n in [1,2,3]) Padding(
            padding: const EdgeInsets.only(bottom: 9),
            child: OutlinedButton(
              key: Key('daily-goal-$n'),
              onPressed: () => Navigator.pop(ctx,n),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.all(14),
                foregroundColor: n == studio.goal ? _gold : Colors.white,
                side: BorderSide(color: n == studio.goal ? _gold : _line),
              ),
              child: Text(n == 1 ? '1 activity' : '$n activities', style: const TextStyle(fontSize: 17)),
            ),
          ),
          const SizedBox(height: 5),
          const Text('Your daily count resets at midnight or when this session ends.',
            style: TextStyle(fontSize: 16, height: 1.4, color: _muted)),
        ]),
        actions: [TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Close'))],
      ),
    );
    if (next != null && context.mounted) studio.setGoal(next);
  }

  @override
  Widget build(BuildContext context) {
    final count = studio.goalCount;
    final met = count >= studio.goal;
    final accent = met ? const Color(0xff77e5b5) : _gold;
    return Material(
      color: _paper,
      shape: RoundedRectangleBorder(side: const BorderSide(color: _line), borderRadius: BorderRadius.circular(20)),
      child: InkWell(
        key: const Key('edit-goal'), onTap: () => _edit(context),
        borderRadius: BorderRadius.circular(20),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 11),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            SizedBox.square(dimension: 29, child: Stack(alignment: Alignment.center, children: [
              CircularProgressIndicator(
                value: math.min(1.0, count / studio.goal), backgroundColor: const Color(0xff354258),
                color: accent, strokeWidth: 3, strokeCap: StrokeCap.round,
              ),
              Icon(met ? Icons.done_rounded : Icons.flag_rounded, size: 19, color: accent),
            ])),
            const SizedBox(width: 12),
            Flexible(child: Text(met ? 'Goal met · $count today' : 'Daily goal  $count / ${studio.goal}',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: accent))),
            const SizedBox(width: 10),
            const Icon(Icons.edit_outlined, size: 17, color: _muted, semanticLabel: 'Change goal'),
          ]),
        ),
      ),
    );
  }
}
