import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'learning_component_view.dart';
import 'learning_motion.dart';
import 'lesson_heading.dart';
import 'standard_lesson_visual_story.dart';

class StandardLessonPlayer extends StatefulWidget {
  const StandardLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onBack,
    required this.onNavigate,
    super.key,
  });

  final LearningLesson lesson;
  final LearningStudioController controller;
  final VoidCallback onBack;
  final ValueChanged<String> onNavigate;

  @override
  State<StandardLessonPlayer> createState() => _StandardLessonPlayerState();
}

class _StandardLessonPlayerState extends State<StandardLessonPlayer> {
  @override
  void initState() {
    super.initState();
    final saved = widget.controller.lessonPages[widget.lesson.lessonId];
    if (saved != null && saved < _total) _index = saved;
  }

  var _index = 0;
  var _visualStoryComplete = false;

  bool get _showingVisualStory =>
      StandardLessonVisualStory.supports(widget.lesson.lessonId) && _index == 0;

  int get _componentIndex =>
      StandardLessonVisualStory.supports(widget.lesson.lessonId)
      ? _index - 1
      : _index;

  List<LearningComponent> get _components => widget.lesson.components
      .where(
        (component) => component.kind != LearningComponentKind.flashcardSet,
      )
      .toList();

  LearningComponent get _component => _components[_componentIndex];

  bool get _requiresAnswer => switch (_component.kind) {
    LearningComponentKind.interactiveExample ||
    LearningComponentKind.multipleChoice ||
    LearningComponentKind.scenarioDecision ||
    LearningComponentKind.knowledgeCheck => true,
    _ => false,
  };

  bool get _canContinue {
    if (_showingVisualStory) return _visualStoryComplete;
    if (_requiresAnswer) {
      return widget.controller.answers.containsKey(_component.componentId);
    }
    if (_component.kind == LearningComponentKind.redFlagReveal) {
      return widget.controller.revealedComponents.contains(
        _component.componentId,
      );
    }
    return true;
  }

  int get _total =>
      _components.length +
      (StandardLessonVisualStory.supports(widget.lesson.lessonId) ? 1 : 0);

  bool get _last => _index == _total - 1;

  void _previous() {
    if (_index == 0) {
      widget.onBack();
      return;
    }
    setState(() => _index -= 1);
    widget.controller.rememberPage(widget.lesson, _index);
  }

  void _continue() {
    if (!_canContinue) return;
    if (_last) {
      widget.controller.complete(widget.lesson);
      return;
    }
    setState(() => _index += 1);
    widget.controller.rememberPage(widget.lesson, _index);
  }

  @override
  Widget build(BuildContext context) {
    final total = _total;
    final completed = widget.controller.completedLessonIds.contains(
      widget.lesson.lessonId,
    );
    return ListView(
      key: Key('learning-lesson-${widget.lesson.lessonId}'),
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.section,
      ),
      children: [
        LessonHeading(
          title: widget.lesson.title,
          onBack: _previous,
          backKey: const Key('standard-lesson-previous'),
          backTooltip: _index == 0 ? 'Back to learning path' : 'Previous stage',
          progress: Text(
            'Step ${_index + 1} of $total · ${widget.lesson.estimatedMinutes} min',
          ),
        ),
        const SizedBox(height: AppSpacing.sm),
        Semantics(
          label: '${((_index + 1) / total * 100).round()} percent complete',
          child: LinearProgressIndicator(
            value: (_index + 1) / total,
            color: AppColors.action,
            backgroundColor: AppColors.surfaceInteractive,
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        LearningStageTransition(
          stageKey: _showingVisualStory
              ? '${widget.lesson.lessonId}:visual-story'
              : '${widget.lesson.lessonId}:${_component.componentId}',
          child: Column(
            key: Key(
              _showingVisualStory
                  ? 'lesson-stage-visual-story'
                  : 'lesson-stage-${_component.componentId}',
            ),
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                _showingVisualStory
                    ? 'WATCH IT HAPPEN'
                    : _stageEyebrow(_component.kind),
                style: const TextStyle(
                  color: AppColors.learning,
                  fontWeight: FontWeight.w900,
                  letterSpacing: 1.2,
                ),
              ),
              const SizedBox(height: AppSpacing.xs),
              if (_showingVisualStory ||
                  _stagePrompt(_component.kind).isNotEmpty)
                Text(
                  _showingVisualStory
                      ? 'Watch what changes. Tap a moment to explore it.'
                      : _stagePrompt(_component.kind),
                  style: const TextStyle(
                    color: AppColors.textSecondary,
                    fontSize: 16,
                  ),
                ),
              const SizedBox(height: AppSpacing.md),
              if (_showingVisualStory)
                StandardLessonVisualStory(
                  lesson: widget.lesson,
                  onCompleted: () {
                    if (!_visualStoryComplete) {
                      setState(() => _visualStoryComplete = true);
                    }
                  },
                )
              else
                LearningComponentView(
                  lesson: widget.lesson,
                  component: _component,
                  controller: widget.controller,
                  onNavigate: widget.onNavigate,
                ),
            ],
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        if (!_canContinue)
          const Padding(
            padding: EdgeInsets.only(bottom: AppSpacing.sm),
            child: Text(
              'Try the activity above to continue.',
              key: Key('standard-lesson-gate'),
              style: TextStyle(color: AppColors.caution),
            ),
          ),
        FilledButton.icon(
          key: const Key('standard-lesson-continue'),
          onPressed: !_canContinue || completed ? null : _continue,
          icon: Icon(_last ? Icons.check : Icons.arrow_forward),
          label: Text(
            completed
                ? 'Lesson completed'
                : _last
                ? 'Complete lesson'
                : 'Continue',
          ),
        ),
        if (!_showingVisualStory &&
            _component.kind == LearningComponentKind.technicalDeepDive &&
            !_last)
          TextButton(
            onPressed: _continue,
            child: const Text('Skip technical detail'),
          ),
        if (widget.controller.progressMessage case final message?) ...[
          const SizedBox(height: AppSpacing.sm),
          Semantics(
            liveRegion: true,
            child: Text(
              message,
              style: const TextStyle(color: AppColors.textMuted),
            ),
          ),
        ],
      ],
    );
  }
}

String _stageEyebrow(LearningComponentKind kind) => switch (kind) {
  LearningComponentKind.textBlock => 'START HERE',
  LearningComponentKind.keyIdea => 'KEY IDEA',
  LearningComponentKind.rememberCard => 'REMEMBER',
  LearningComponentKind.diagram => 'SEE THE PATTERN',
  LearningComponentKind.interactiveExample => 'TRY IT',
  LearningComponentKind.redFlagReveal => 'FIND THE CLUES',
  LearningComponentKind.multipleChoice => 'QUICK CHOICE',
  LearningComponentKind.scenarioDecision => 'WHAT WOULD YOU DO?',
  LearningComponentKind.flashcardSet => '',
  LearningComponentKind.technicalDeepDive => 'OPTIONAL DETAIL',
  LearningComponentKind.tryThisSkill => 'PRACTICE',
  LearningComponentKind.historicalConnection => 'REAL-WORLD CONNECTION',
  LearningComponentKind.summary => 'WRAP UP',
  LearningComponentKind.knowledgeCheck => 'CHECK YOUR UNDERSTANDING',
};

String _stagePrompt(LearningComponentKind kind) => switch (kind) {
  LearningComponentKind.textBlock => '',
  LearningComponentKind.keyIdea => '',
  LearningComponentKind.rememberCard => '',
  LearningComponentKind.diagram => 'Follow the parts and notice what changes.',
  LearningComponentKind.interactiveExample =>
    'Make a choice and use the feedback.',
  LearningComponentKind.redFlagReveal => 'Reveal the clues, then compare them.',
  LearningComponentKind.multipleChoice => 'Choose the answer that fits best.',
  LearningComponentKind.scenarioDecision =>
    'Pick the next move you would take.',
  LearningComponentKind.flashcardSet => '',
  LearningComponentKind.technicalDeepDive => '',
  LearningComponentKind.tryThisSkill => '',
  LearningComponentKind.historicalConnection => '',
  LearningComponentKind.summary => '',
  LearningComponentKind.knowledgeCheck => 'Answer once, then read why.',
};
