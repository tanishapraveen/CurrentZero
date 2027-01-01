import 'package:flutter/material.dart';

import '../../../../core/design_system/design_tokens.dart';
import '../../application/learning_studio_controller.dart';
import '../../domain/learning_studio_models.dart';
import '../learning_component_view.dart';
import '../lesson_heading.dart';
import 'lesson_plans.dart';
import 'lesson_workshops.dart';

class ClosureLessonPlayer extends StatefulWidget {
  const ClosureLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onBack,
    super.key,
  });
  final LearningLesson lesson;
  final LearningStudioController controller;
  final VoidCallback onBack;

  @override
  State<ClosureLessonPlayer> createState() => _ClosureLessonPlayerState();
}

class _ClosureLessonPlayerState extends State<ClosureLessonPlayer> {
  final _scroll = ScrollController();
  final _heading = FocusNode();
  int _page = 0;
  bool _explored = false;
  late bool _wasSignedIn;

  ClosureLessonPlan get _plan => closureLessonPlans[widget.lesson.lessonId]!;
  LearningComponent get _check => widget.lesson.components.firstWhere(
    (item) => item.kind == LearningComponentKind.knowledgeCheck,
  );
  bool get _atCheck => _page == _plan.chapters.length;
  bool get _answered =>
      widget.controller.answers.containsKey(_check.componentId);
  bool get _completed =>
      widget.controller.completedLessonIds.contains(widget.lesson.lessonId);
  bool get _canContinue => _atCheck
      ? _answered
      : _plan.chapters[_page].kind != LessonPanel.workshop || _explored;

  @override
  void initState() {
    super.initState();
    final saved = widget.controller.lessonPages[widget.lesson.lessonId];
    if (saved != null && saved <= _plan.chapters.length) _page = saved;
    _wasSignedIn = widget.controller.signedIn;
    widget.controller.addListener(_refresh);
  }

  void _refresh() {
    if (!mounted) return;
    setState(() {
      if (_wasSignedIn != widget.controller.signedIn) {
        _wasSignedIn = widget.controller.signedIn;
        _page = 0;
        _explored = false;
        if (_scroll.hasClients) _scroll.jumpTo(0);
      }
    });
  }

  @override
  void dispose() {
    widget.controller.removeListener(_refresh);
    _scroll.dispose();
    _heading.dispose();
    super.dispose();
  }

  void _go(int page) {
    widget.controller.rememberPage(widget.lesson, page);
    setState(() => _page = page);
    if (_scroll.hasClients) _scroll.jumpTo(0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _heading.requestFocus();
    });
  }

  @override
  Widget build(BuildContext context) {
    final chapter = _atCheck ? null : _plan.chapters[_page];
    return SingleChildScrollView(
      key: Key('closure-lesson-${widget.lesson.lessonId}'),
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 48),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          LessonHeading(
            title: widget.lesson.title,
            subtitle: _plan.invitation,
            onBack: widget.onBack,
          ),
          const SizedBox(height: 20),
          Text(
            'Part ${_page + 1} of ${_plan.chapters.length + 1} · Take your time',
            key: const Key('closure-page-progress'),
            style: const TextStyle(color: AppColors.textMuted),
          ),
          const SizedBox(height: 8),
          LinearProgressIndicator(
            value: (_page + 1) / (_plan.chapters.length + 1),
            semanticsLabel: 'Lesson progress',
            color: AppColors.action,
            backgroundColor: AppColors.surfaceInteractive,
          ),
          const SizedBox(height: 26),
          Focus(
            focusNode: _heading,
            skipTraversal: true,
            onFocusChange: (_) => setState(() {}),
            child: Semantics(
              header: true,
              child: Text(
                chapter?.title ?? 'Check what you learned',
                key: const Key('closure-chapter-title'),
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                  color: _heading.hasFocus
                      ? AppColors.caution
                      : AppColors.textPrimary,
                ),
              ),
            ),
          ),
          const SizedBox(height: 18),
          if (chapter != null) ...[
            _ChapterReading(chapter: chapter),
            if (chapter.kind == LessonPanel.workshop) ...[
              const SizedBox(height: 20),
              LessonWorkshop(
                key: ValueKey(widget.lesson.lessonId),
                lessonId: widget.lesson.lessonId,
                onExplored: () => setState(() => _explored = true),
              ),
            ],
          ] else ...[
            ExpansionTile(
              key: ValueKey('lesson-reminder-${widget.lesson.lessonId}'),
              title: const Text('Need a reminder?'),
              childrenPadding: const EdgeInsets.all(18),
              children: [
                Text(
                  _plan.checkWords,
                  style: const TextStyle(fontSize: 18, height: 1.5),
                ),
              ],
            ),
            const SizedBox(height: 18),
            LearningComponentView(
              lesson: widget.lesson,
              component: _check,
              controller: widget.controller,
              onNavigate: (_) {},
            ),
            if (_answered) ...[
              const SizedBox(height: 22),
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: AppColors.surfaceInset,
                  border: Border.all(color: AppColors.protective),
                  borderRadius: BorderRadius.circular(18),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Your take-along habit',
                      style: TextStyle(
                        color: AppColors.protective,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Text(
                      _plan.habit,
                      style: const TextStyle(fontSize: 20, height: 1.4),
                    ),
                  ],
                ),
              ),
            ],
          ],
          const SizedBox(height: 24),
          if (!_canContinue)
            Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Text(
                _atCheck
                    ? 'Choose an answer above, then read the explanation.'
                    : 'Explore all the activity’s parts above. Each one has something to show you.',
                key: const Key('closure-gate'),
                style: const TextStyle(color: AppColors.caution),
              ),
            ),
          Wrap(
            spacing: 12,
            runSpacing: 12,
            children: [
              if (_page > 0)
                OutlinedButton.icon(
                  key: const Key('closure-previous'),
                  onPressed: () => _go(_page - 1),
                  icon: const Icon(Icons.arrow_back),
                  label: const Text('Back a part'),
                ),
              FilledButton.icon(
                key: const Key('closure-next'),
                onPressed: !_canContinue
                    ? null
                    : () {
                        if (_atCheck) {
                          if (!_completed) {
                            widget.controller.complete(widget.lesson);
                          }
                        } else {
                          _go(_page + 1);
                        }
                      },
                icon: Icon(_atCheck ? Icons.check : Icons.arrow_forward),
                label: Text(
                  _atCheck
                      ? (_completed ? 'Lesson completed' : 'Complete lesson')
                      : 'Continue',
                ),
              ),
              if (_atCheck && _answered)
                TextButton(
                  key: const Key('closure-review'),
                  onPressed: () => _go(0),
                  child: const Text('Explore the lesson again'),
                ),
            ],
          ),
          if (widget.controller.progressMessage case final message?) ...[
            const SizedBox(height: 16),
            Semantics(
              liveRegion: true,
              child: Text(
                message,
                style: const TextStyle(color: AppColors.textMuted),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _ChapterReading extends StatelessWidget {
  const _ChapterReading({required this.chapter});
  final LessonChapter chapter;

  @override
  Widget build(BuildContext context) {
    final isContrast = chapter.kind == LessonPanel.contrast;
    final isStory = chapter.kind == LessonPanel.story;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: isContrast ? AppColors.action : AppColors.paper,
        borderRadius: BorderRadius.circular(isStory ? 26 : 16),
        border: Border.all(
          color: isContrast ? AppColors.action : AppColors.subtleBorder,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (isStory || isContrast) ...[
            Align(
              alignment: Alignment.centerLeft,
              child: Icon(
                isStory ? Icons.auto_stories_outlined : Icons.compare_arrows,
                color: AppColors.canvas,
                size: 32,
              ),
            ),
            const SizedBox(height: 14),
          ],
          for (var i = 0; i < chapter.paragraphs.length; i++) ...[
            if (i > 0) const SizedBox(height: 18),
            Align(
              alignment: Alignment.centerLeft,
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 760),
                child: Text(
                  chapter.paragraphs[i],
                  style: const TextStyle(
                    fontSize: 19,
                    height: 1.6,
                    color: AppColors.surfaceRaised,
                  ),
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}
