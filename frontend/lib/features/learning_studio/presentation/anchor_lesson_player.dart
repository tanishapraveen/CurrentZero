import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'anchor_lesson_plans.dart';
import 'anchor_visual_demos.dart';
import 'learning_motion.dart';
import 'lesson_follow_up.dart';
import 'lesson_heading.dart';

class AnchorLessonPlayer extends StatefulWidget {
  const AnchorLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onBack,
    super.key,
  });

  static bool supports(String lessonId) =>
      anchorLessonPlans.containsKey(lessonId);

  final LearningLesson lesson;
  final LearningStudioController controller;
  final VoidCallback onBack;

  @override
  State<AnchorLessonPlayer> createState() => _AnchorLessonPlayerState();
}

class _AnchorLessonPlayerState extends State<AnchorLessonPlayer> {
  @override
  void initState() {
    super.initState();
    final saved = widget.controller.lessonPages[widget.lesson.lessonId];
    if (saved != null && saved < _plan.stages.length) _stageIndex = saved;
  }

  var _stageIndex = 0;
  var _finishing = false;
  final ScrollController _scrollController = ScrollController();
  final Map<String, Set<String>> _selections = {};
  final Map<String, List<String>> _orders = {};
  final Map<String, String> _lastChoice = {};
  final Set<String> _technicalOpen = {};

  AnchorLessonPlan get _plan => anchorLessonPlans[widget.lesson.lessonId]!;
  AnchorStage get _stage => _plan.stages[_stageIndex];

  Set<String> _selected(AnchorStage stage) =>
      _selections.putIfAbsent(stage.id, () => <String>{});

  List<String> _order(AnchorStage stage) =>
      _orders.putIfAbsent(stage.id, () => <String>[]);

  bool _ready(AnchorStage stage) {
    if (stage.isTechnical || stage.isRemember) return true;
    if (stage.expectedOrder.isNotEmpty) {
      return _order(stage).length == stage.expectedOrder.length;
    }
    if (stage.choices.isEmpty) return true;
    final needed = stage.requiredSelections > 0 ? stage.requiredSelections : 1;
    return _selected(stage).length >= needed;
  }

  void _choose(AnchorStage stage, AnchorChoice choice) {
    setState(() {
      _lastChoice[stage.id] = choice.id;
      if (stage.expectedOrder.isNotEmpty) {
        final order = _order(stage);
        if (order.contains(choice.id)) return;
        final expected = stage.expectedOrder[order.length];
        if (choice.id == expected) {
          order.add(choice.id);
          _selected(stage).add(choice.id);
        } else {
          order.clear();
          _selected(stage).clear();
        }
        return;
      }
      if (stage.requiredSelections > 1) {
        _selected(stage).add(choice.id);
      } else {
        _selected(stage)
          ..clear()
          ..add(choice.id);
      }
    });
  }

  void _next() {
    if (!_ready(_stage) || _stageIndex >= _plan.stages.length - 1) return;
    _showStage(_stageIndex + 1);
  }

  void _back() {
    if (_stageIndex == 0) {
      widget.onBack();
      return;
    }
    _showStage(_stageIndex - 1);
  }

  void _showStage(int index) {
    setState(() => _stageIndex = index);
    widget.controller.rememberPage(widget.lesson, _stageIndex);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) _scrollController.jumpTo(0);
    });
  }

  Future<void> _finish() async {
    if (_finishing) return;
    setState(() => _finishing = true);
    await widget.controller.complete(widget.lesson);
    if (mounted) setState(() => _finishing = false);
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final completed = widget.controller.completedLessonIds.contains(
      widget.lesson.lessonId,
    );
    final progress = (_stageIndex + 1) / _plan.stages.length;
    return ListView(
      key: Key('anchor-player-${widget.lesson.lessonId}'),
      controller: _scrollController,
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.md,
        AppSpacing.md,
        AppSpacing.md,
        AppSpacing.section,
      ),
      children: [
        LessonHeading(
          title: _plan.shortTitle,
          onBack: _back,
          backKey: const Key('anchor-back'),
          backTooltip: _stageIndex == 0
              ? 'Back to learning path'
              : 'Previous stage',
          progress: Text(
            '${_stageIndex + 1} of ${_plan.stages.length}',
            key: const Key('anchor-stage-count'),
          ),
        ),
        const SizedBox(height: AppSpacing.sm),
        Semantics(
          label: '${(progress * 100).round()} percent complete',
          child: TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: progress),
            duration: AppMotion.duration(context, AppMotion.standard),
            curve: AppMotion.curve,
            builder: (context, value, _) => LinearProgressIndicator(
              key: const Key('anchor-progress'),
              value: value,
              minHeight: 8,
              borderRadius: BorderRadius.circular(AppRadii.pill),
              color: AppColors.action,
              backgroundColor: AppColors.surfaceInteractive,
            ),
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        LearningStageTransition(
          stageKey: _stage.id,
          child: _StageSurface(
            key: ValueKey(_stage.id),
            stage: _stage,
            selected: _selected(_stage),
            order: _order(_stage),
            lastChoiceId: _lastChoice[_stage.id],
            technicalOpen: _technicalOpen.contains(_stage.id),
            onChoice: (choice) => _choose(_stage, choice),
            onToggleTechnical: () => setState(() {
              if (!_technicalOpen.add(_stage.id)) {
                _technicalOpen.remove(_stage.id);
              }
            }),
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        if ({
              'social_transfer',
              'url_lookalike',
              'supply_transfer',
            }.contains(_stage.id) &&
            _stage.choices.any(
              (choice) =>
                  choice.id == _lastChoice[_stage.id] && !choice.correct,
            )) ...[
          LessonFollowUpPractice(
            key: ValueKey('follow-up-${_stage.id}'),
            lessonId: widget.lesson.lessonId,
          ),
          const SizedBox(height: AppSpacing.lg),
        ],
        if (_stage.isRemember && completed)
          _CompletionPanel(plan: _plan)
        else
          FilledButton.icon(
            key: Key(_stage.isRemember ? 'anchor-finish' : 'anchor-continue'),
            onPressed: !_ready(_stage) || _finishing
                ? null
                : _stage.isRemember
                ? _finish
                : _next,
            icon: Icon(
              _stage.isRemember
                  ? Icons.check_circle_outline
                  : Icons.arrow_forward,
            ),
            label: Text(
              _finishing
                  ? 'Saving…'
                  : _stage.isRemember
                  ? 'Finish lesson'
                  : _ready(_stage)
                  ? 'Continue'
                  : _stage.expectedOrder.isNotEmpty
                  ? 'Choose the next step'
                  : 'Try the interaction first',
            ),
          ),
        if (widget.controller.progressMessage case final message?) ...[
          const SizedBox(height: AppSpacing.md),
          Semantics(
            liveRegion: true,
            child: Text(
              message,
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppColors.textMuted),
            ),
          ),
        ],
      ],
    );
  }
}

class _StageSurface extends StatelessWidget {
  const _StageSurface({
    required this.stage,
    required this.selected,
    required this.order,
    required this.lastChoiceId,
    required this.technicalOpen,
    required this.onChoice,
    required this.onToggleTechnical,
    super.key,
  });

  final AnchorStage stage;
  final Set<String> selected;
  final List<String> order;
  final String? lastChoiceId;
  final bool technicalOpen;
  final ValueChanged<AnchorChoice> onChoice;
  final VoidCallback onToggleTechnical;

  Color get _accent => switch (stage.scene) {
    AnchorSceneKind.decision ||
    AnchorSceneKind.defenseLayers => AppColors.protective,
    AnchorSceneKind.messageClue ||
    AnchorSceneKind.deceptiveUrl ||
    AnchorSceneKind.lookalike => AppColors.caution,
    AnchorSceneKind.technical => AppColors.action,
    AnchorSceneKind.remember => AppColors.protective,
    _ => AppColors.learning,
  };

  AnchorChoice? get _lastChoice {
    for (final choice in stage.choices) {
      if (choice.id == lastChoiceId) return choice;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) => Semantics(
    container: true,
    label: '${stage.eyebrow}. ${stage.title}. ${stage.instruction}',
    child: Container(
      constraints: const BoxConstraints(minHeight: 420),
      padding: EdgeInsets.all(
        MediaQuery.sizeOf(context).width < 420 ? AppSpacing.md : AppSpacing.xl,
      ),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            _accent.withValues(alpha: 0.13),
            AppColors.surfaceRaised,
            AppColors.surfaceInset,
          ],
        ),
        borderRadius: BorderRadius.circular(AppRadii.hero),
        border: Border.all(color: _accent.withValues(alpha: 0.55)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            stage.eyebrow,
            style: TextStyle(
              color: _accent,
              fontSize: 12,
              fontWeight: FontWeight.w900,
              letterSpacing: 1.5,
            ),
          ),
          const SizedBox(height: AppSpacing.xs),
          Text(
            stage.title,
            key: const Key('anchor-stage-title'),
            style: Theme.of(context).textTheme.headlineMedium?.copyWith(
              fontWeight: FontWeight.w900,
              height: 1.08,
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            stage.instruction,
            style: const TextStyle(
              color: AppColors.textSecondary,
              fontSize: 17,
              height: 1.35,
            ),
          ),
          const SizedBox(height: AppSpacing.xl),
          _scene(context),
          if (_lastChoice case final choice?
              when stage.scene != AnchorSceneKind.networkFlow) ...[
            const SizedBox(height: AppSpacing.md),
            LearningReveal(visible: true, child: _Feedback(choice: choice)),
          ],
        ],
      ),
    ),
  );

  Widget _scene(BuildContext context) => switch (stage.scene) {
    AnchorSceneKind.messageArrival => _MessageArrival(sample: stage.sample!),
    AnchorSceneKind.socialPressureDemo => const SocialPressureDemo(),
    AnchorSceneKind.messageClue => _MessageClueScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.patternSequence => _SequenceScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.decision => _DecisionScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.compare => _CompareScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.urlTarget ||
    AnchorSceneKind.deceptiveUrl ||
    AnchorSceneKind.lookalike => _UrlChoiceScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.urlOwnershipDemo => const UrlOwnershipDemo(),
    AnchorSceneKind.urlParts => _SequenceScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
      sample: stage.sample,
    ),
    AnchorSceneKind.networkFlow => _NetworkScene(
      stage: stage,
      selected: selected,
      lastChoiceId: lastChoiceId,
      onChoice: onChoice,
    ),
    AnchorSceneKind.supplyImpactDemo => const SupplyImpactDemo(),
    AnchorSceneKind.defenseLayers => _DefenseScene(
      stage: stage,
      selected: selected,
      onChoice: onChoice,
    ),
    AnchorSceneKind.orderSteps => _OrderScene(
      stage: stage,
      selected: selected,
      order: order,
      lastChoiceId: lastChoiceId,
      onChoice: onChoice,
    ),
    AnchorSceneKind.technical => _TechnicalScene(
      stage: stage,
      open: technicalOpen,
      onToggle: onToggleTechnical,
    ),
    AnchorSceneKind.remember => _RememberScene(stage: stage),
  };
}

class _MessageArrival extends StatelessWidget {
  const _MessageArrival({required this.sample});
  final String sample;

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
    tween: Tween(begin: 0.94, end: 1),
    duration: AppMotion.duration(context, AppMotion.explanatory),
    curve: AppMotion.curve,
    builder: (context, value, child) =>
        Transform.scale(scale: value, child: child),
    child: _MessageBubble(text: sample),
  );
}

class _MessageBubble extends StatelessWidget {
  const _MessageBubble({required this.text});
  final String text;

  @override
  Widget build(BuildContext context) {
    final lines = text.split('\n');
    return Semantics(
      label: 'Synthetic message. ${lines.join(' ')}',
      child: Container(
        padding: const EdgeInsets.all(AppSpacing.lg),
        decoration: BoxDecoration(
          color: AppColors.surfaceInteractive,
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(AppRadii.card),
            topRight: Radius.circular(AppRadii.card),
            bottomLeft: Radius.circular(AppRadii.card),
            bottomRight: Radius.circular(AppRadii.compact),
          ),
          border: Border.all(color: AppColors.learning.withValues(alpha: 0.7)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(Icons.message_outlined, color: AppColors.learning),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Text(
                    lines.first,
                    style: const TextStyle(fontWeight: FontWeight.w900),
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.md),
            for (final line in lines.skip(1)) ...[
              Text(line, style: const TextStyle(fontSize: 19, height: 1.35)),
              const SizedBox(height: AppSpacing.xs),
            ],
          ],
        ),
      ),
    );
  }
}

class _MessageClueScene extends StatelessWidget {
  const _MessageClueScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      _MessageBubble(text: stage.sample!),
      const SizedBox(height: AppSpacing.md),
      _ChoiceWrap(
        stage: stage,
        selected: selected,
        onChoice: onChoice,
        accent: AppColors.caution,
      ),
    ],
  );
}

class _SequenceScene extends StatelessWidget {
  const _SequenceScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
    this.sample,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;
  final String? sample;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      if (sample case final text?) ...[
        _CodeAddress(text: text),
        const SizedBox(height: AppSpacing.md),
      ],
      LayoutBuilder(
        builder: (context, constraints) {
          final vertical = constraints.maxWidth < 620;
          final children = <Widget>[];
          for (var i = 0; i < stage.choices.length; i++) {
            final choice = stage.choices[i];
            final active = selected.contains(choice.id);
            final node = Semantics(
              button: true,
              selected: active,
              label: '${choice.label}. ${choice.feedback}',
              child: InkWell(
                key: Key('anchor-choice-${stage.id}-${choice.id}'),
                onTap: () => onChoice(choice),
                borderRadius: BorderRadius.circular(AppRadii.control),
                child: LearningAttentionSurface(
                  active: active,
                  color: choice.correct
                      ? AppColors.protective
                      : AppColors.learning,
                  child: Column(
                    children: [
                      Icon(
                        active ? Icons.check_circle : _sequenceIcon(i),
                        color: active
                            ? AppColors.protective
                            : AppColors.textSecondary,
                      ),
                      const SizedBox(height: AppSpacing.xs),
                      Text(
                        choice.label,
                        textAlign: TextAlign.center,
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                    ],
                  ),
                ),
              ),
            );
            children.add(vertical ? node : Expanded(child: node));
            if (i < stage.choices.length - 1) {
              children.add(
                Padding(
                  padding: const EdgeInsets.all(AppSpacing.xs),
                  child: Icon(
                    vertical ? Icons.arrow_downward : Icons.arrow_forward,
                    color: AppColors.textMuted,
                  ),
                ),
              );
            }
          }
          return vertical
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: children,
                )
              : Row(
                  crossAxisAlignment: CrossAxisAlignment.center,
                  children: children,
                );
        },
      ),
    ],
  );
}

IconData _sequenceIcon(int index) => switch (index) {
  0 => Icons.adjust,
  1 => Icons.timer_outlined,
  2 => Icons.touch_app_outlined,
  3 => Icons.flag_outlined,
  _ => Icons.shield_outlined,
};

class _DecisionScene extends StatelessWidget {
  const _DecisionScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) {
    final selectedChoice = stage.choices
        .where((item) => selected.contains(item.id))
        .firstOrNull;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _ChoiceList(stage: stage, selected: selected, onChoice: onChoice),
        const SizedBox(height: AppSpacing.md),
        AnimatedContainer(
          key: const Key('anchor-consequence'),
          duration: AppMotion.duration(context, AppMotion.standard),
          padding: const EdgeInsets.all(AppSpacing.md),
          decoration: BoxDecoration(
            color: selectedChoice == null
                ? AppColors.surfaceInset
                : (selectedChoice.correct
                          ? AppColors.protective
                          : AppColors.destructive)
                      .withValues(alpha: 0.12),
            borderRadius: BorderRadius.circular(AppRadii.control),
            border: Border.all(
              color: selectedChoice == null
                  ? AppColors.subtleBorder
                  : selectedChoice.correct
                  ? AppColors.protective
                  : AppColors.destructive,
            ),
          ),
          child: Row(
            children: [
              Icon(
                selectedChoice == null
                    ? Icons.route_outlined
                    : selectedChoice.correct
                    ? Icons.shield_outlined
                    : Icons.warning_amber_rounded,
                color: selectedChoice == null
                    ? AppColors.textMuted
                    : selectedChoice.correct
                    ? AppColors.protective
                    : AppColors.destructive,
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: Text(
                  selectedChoice == null
                      ? 'Your choice will change what happens next.'
                      : selectedChoice.correct
                      ? 'You kept control of the next step.'
                      : 'The sender or vendor keeps too much control.',
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _CompareScene extends StatelessWidget {
  const _CompareScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final vertical = constraints.maxWidth < 620;
      final cards = <Widget>[
        for (final choice in stage.choices)
          vertical
              ? _BigChoice(
                  stage: stage,
                  choice: choice,
                  active: selected.contains(choice.id),
                  onTap: () => onChoice(choice),
                  icon: choice.correct
                      ? Icons.warning_amber_rounded
                      : Icons.chat_bubble_outline,
                )
              : Expanded(
                  child: _BigChoice(
                    stage: stage,
                    choice: choice,
                    active: selected.contains(choice.id),
                    onTap: () => onChoice(choice),
                    icon: choice.correct
                        ? Icons.warning_amber_rounded
                        : Icons.chat_bubble_outline,
                  ),
                ),
      ];
      return vertical
          ? Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: _withGaps(cards, vertical: true),
            )
          : Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: _withGaps(cards, vertical: false),
            );
    },
  );
}

List<Widget> _withGaps(List<Widget> items, {required bool vertical}) {
  final result = <Widget>[];
  for (var i = 0; i < items.length; i++) {
    result.add(items[i]);
    if (i < items.length - 1) {
      result.add(
        SizedBox(
          width: vertical ? 0 : AppSpacing.md,
          height: vertical ? AppSpacing.md : 0,
        ),
      );
    }
  }
  return result;
}

class _UrlChoiceScene extends StatelessWidget {
  const _UrlChoiceScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      _CodeAddress(text: stage.sample!),
      const SizedBox(height: AppSpacing.lg),
      _ChoiceWrap(
        stage: stage,
        selected: selected,
        onChoice: onChoice,
        accent: AppColors.caution,
      ),
    ],
  );
}

class _CodeAddress extends StatelessWidget {
  const _CodeAddress({required this.text});
  final String text;

  @override
  Widget build(BuildContext context) => Semantics(
    label: 'Synthetic non-clickable address: $text',
    child: Container(
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.md,
        vertical: AppSpacing.lg,
      ),
      decoration: BoxDecoration(
        color: AppColors.canvas,
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(color: AppColors.strongBorder),
      ),
      child: SelectableText(
        text,
        textAlign: TextAlign.center,
        style: const TextStyle(
          fontFamily: 'monospace',
          fontSize: 18,
          fontWeight: FontWeight.w700,
          color: AppColors.textPrimary,
        ),
      ),
    ),
  );
}

class _NetworkScene extends StatelessWidget {
  const _NetworkScene({
    required this.stage,
    required this.selected,
    required this.lastChoiceId,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final String? lastChoiceId;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final vertical = constraints.maxWidth < 620;
      final nodes = <Widget>[];
      for (var i = 0; i < stage.choices.length; i++) {
        final choice = stage.choices[i];
        final active = selected.contains(choice.id);
        final node = _NetworkNode(
          stage: stage,
          choice: choice,
          active: active,
          onTap: () => onChoice(choice),
        );
        if (vertical) {
          nodes.add(node);
          if (choice.id == lastChoiceId) {
            nodes.add(
              Padding(
                padding: const EdgeInsets.only(top: AppSpacing.sm),
                child: _Feedback(
                  key: Key('network-inline-feedback-${choice.id}'),
                  choice: choice,
                ),
              ),
            );
          }
        } else {
          nodes.add(Expanded(child: node));
        }
        if (i < stage.choices.length - 1) {
          nodes.add(
            AnimatedContainer(
              duration: AppMotion.duration(context, AppMotion.standard),
              width: vertical ? 3 : 24,
              height: vertical ? 24 : 3,
              color: selected.contains(stage.choices[i].id)
                  ? AppColors.learning
                  : AppColors.strongBorder,
            ),
          );
        }
      }
      if (vertical) return Column(children: nodes);
      final activeChoice = stage.choices
          .where((choice) => choice.id == lastChoiceId)
          .firstOrNull;
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(crossAxisAlignment: CrossAxisAlignment.center, children: nodes),
          const SizedBox(height: AppSpacing.md),
          AnimatedSwitcher(
            duration: AppMotion.duration(context, AppMotion.standard),
            child: activeChoice == null
                ? const _NetworkPrompt(
                    key: ValueKey('network-prompt'),
                    text:
                        'Choose a box. Its explanation will appear here without making you hunt for it.',
                  )
                : _Feedback(
                    key: ValueKey('network-feedback'),
                    choice: activeChoice,
                  ),
          ),
        ],
      );
    },
  );
}

class _NetworkPrompt extends StatelessWidget {
  const _NetworkPrompt({required this.text, super.key});

  final String text;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.learning.withValues(alpha: 0.08),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.learning.withValues(alpha: 0.5)),
    ),
    child: Row(
      children: [
        const Icon(Icons.touch_app_outlined, color: AppColors.learning),
        const SizedBox(width: AppSpacing.sm),
        Expanded(child: Text(text)),
      ],
    ),
  );
}

class _NetworkNode extends StatelessWidget {
  const _NetworkNode({
    required this.stage,
    required this.choice,
    required this.active,
    required this.onTap,
  });
  final AnchorStage stage;
  final AnchorChoice choice;
  final bool active;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: active,
    label: '${choice.label}. ${choice.feedback}',
    child: InkWell(
      key: Key('anchor-choice-${stage.id}-${choice.id}'),
      onTap: onTap,
      borderRadius: BorderRadius.circular(AppRadii.pill),
      child: LearningAttentionSurface(
        active: active,
        color: AppColors.learning,
        padding: const EdgeInsets.all(AppSpacing.sm),
        child: Column(
          children: [
            Icon(
              active ? Icons.check_circle : Icons.hub_outlined,
              color: active ? AppColors.protective : AppColors.learning,
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(
              choice.label,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800),
            ),
          ],
        ),
      ),
    ),
  );
}

class _DefenseScene extends StatelessWidget {
  const _DefenseScene({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      AnimatedContainer(
        key: const Key('defense-core'),
        duration: AppMotion.duration(context, AppMotion.explanatory),
        padding: EdgeInsets.all(18 + selected.length * 4),
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: AppColors.protective.withValues(alpha: 0.1),
          border: Border.all(
            color: AppColors.protective,
            width: 1 + selected.length.toDouble(),
          ),
        ),
        child: const Icon(
          Icons.business_outlined,
          size: 44,
          color: AppColors.textPrimary,
          semanticLabel: 'Protected organization',
        ),
      ),
      const SizedBox(height: AppSpacing.lg),
      _ChoiceWrap(
        stage: stage,
        selected: selected,
        onChoice: onChoice,
        accent: AppColors.protective,
      ),
      const SizedBox(height: AppSpacing.sm),
      Text(
        '${selected.length} of ${stage.choices.length} layers active',
        style: const TextStyle(
          color: AppColors.protective,
          fontWeight: FontWeight.w800,
        ),
      ),
    ],
  );
}

class _OrderScene extends StatelessWidget {
  const _OrderScene({
    required this.stage,
    required this.selected,
    required this.order,
    required this.lastChoiceId,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final List<String> order;
  final String? lastChoiceId;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) {
    final wrong = lastChoiceId != null && order.isEmpty && selected.isEmpty;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Wrap(
          spacing: AppSpacing.sm,
          runSpacing: AppSpacing.sm,
          children: [
            for (var i = 0; i < stage.expectedOrder.length; i++)
              Chip(
                avatar: CircleAvatar(child: Text('${i + 1}')),
                label: Text(
                  i < order.length
                      ? stage.choices
                            .firstWhere((item) => item.id == order[i])
                            .label
                      : 'Choose a step',
                ),
              ),
          ],
        ),
        const SizedBox(height: AppSpacing.lg),
        _ChoiceWrap(
          stage: stage,
          selected: selected,
          onChoice: onChoice,
          accent: AppColors.action,
        ),
        if (wrong) ...[
          const SizedBox(height: AppSpacing.sm),
          const Text(
            'Start with the check that happens before the update runs. Your order has been reset.',
            key: Key('anchor-order-reset'),
            style: TextStyle(
              color: AppColors.caution,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ],
    );
  }
}

class _TechnicalScene extends StatelessWidget {
  const _TechnicalScene({
    required this.stage,
    required this.open,
    required this.onToggle,
  });
  final AnchorStage stage;
  final bool open;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      OutlinedButton.icon(
        key: const Key('anchor-technical-toggle'),
        onPressed: onToggle,
        icon: Icon(open ? Icons.visibility_off_outlined : Icons.code_outlined),
        label: Text(open ? 'Hide the deep dive' : 'Show how it works'),
      ),
      const SizedBox(height: AppSpacing.md),
      LearningReveal(
        visible: open,
        child: LearningAttentionSurface(
          active: open,
          color: AppColors.action,
          child: Text(
            stage.technicalBody!,
            key: const Key('anchor-technical-body'),
            style: const TextStyle(color: AppColors.textSecondary, height: 1.5),
          ),
        ),
      ),
      if (!open)
        const Text(
          'Skip this if you want. The main lesson is already enough.',
          textAlign: TextAlign.center,
          style: TextStyle(color: AppColors.textMuted),
        ),
    ],
  );
}

class _RememberScene extends StatelessWidget {
  const _RememberScene({required this.stage});
  final AnchorStage stage;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      const Icon(
        Icons.verified_user_outlined,
        size: 72,
        color: AppColors.protective,
        semanticLabel: 'Lesson takeaway',
      ),
      const SizedBox(height: AppSpacing.lg),
      for (final takeaway in stage.takeaways)
        Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.sm),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Icon(Icons.check, color: AppColors.protective),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: Text(
                  takeaway,
                  style: const TextStyle(
                    fontSize: 17,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ),
            ],
          ),
        ),
    ],
  );
}

class _ChoiceWrap extends StatelessWidget {
  const _ChoiceWrap({
    required this.stage,
    required this.selected,
    required this.onChoice,
    required this.accent,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;
  final Color accent;

  @override
  Widget build(BuildContext context) => Wrap(
    spacing: AppSpacing.sm,
    runSpacing: AppSpacing.sm,
    alignment: WrapAlignment.center,
    children: [
      for (final choice in stage.choices)
        Semantics(
          button: true,
          selected: selected.contains(choice.id),
          label: choice.label,
          child: ConstrainedBox(
            constraints: const BoxConstraints(
              minHeight: AppLayout.minimumTapTarget,
            ),
            child: FilterChip(
              key: Key('anchor-choice-${stage.id}-${choice.id}'),
              selected: selected.contains(choice.id),
              onSelected: (_) => onChoice(choice),
              avatar: selected.contains(choice.id)
                  ? const Icon(Icons.check, size: 18)
                  : null,
              selectedColor: accent.withValues(alpha: 0.25),
              side: BorderSide(
                color: selected.contains(choice.id)
                    ? accent
                    : AppColors.strongBorder,
              ),
              label: Text(
                choice.label,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ),
        ),
    ],
  );
}

class _ChoiceList extends StatelessWidget {
  const _ChoiceList({
    required this.stage,
    required this.selected,
    required this.onChoice,
  });
  final AnchorStage stage;
  final Set<String> selected;
  final ValueChanged<AnchorChoice> onChoice;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      for (final choice in stage.choices) ...[
        _BigChoice(
          stage: stage,
          choice: choice,
          active: selected.contains(choice.id),
          onTap: () => onChoice(choice),
          icon: choice.correct ? Icons.shield_outlined : Icons.arrow_forward,
        ),
        if (choice != stage.choices.last) const SizedBox(height: AppSpacing.sm),
      ],
    ],
  );
}

class _BigChoice extends StatelessWidget {
  const _BigChoice({
    required this.stage,
    required this.choice,
    required this.active,
    required this.onTap,
    required this.icon,
  });
  final AnchorStage stage;
  final AnchorChoice choice;
  final bool active;
  final VoidCallback onTap;
  final IconData icon;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: active,
    label: choice.label,
    child: InkWell(
      key: Key('anchor-choice-${stage.id}-${choice.id}'),
      onTap: onTap,
      borderRadius: BorderRadius.circular(AppRadii.control),
      child: LearningAttentionSurface(
        active: active,
        color: choice.correct ? AppColors.protective : AppColors.caution,
        child: Row(
          children: [
            Icon(
              active ? Icons.radio_button_checked : icon,
              color: active
                  ? choice.correct
                        ? AppColors.protective
                        : AppColors.caution
                  : AppColors.textMuted,
            ),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Text(
                choice.label,
                style: const TextStyle(fontWeight: FontWeight.w800),
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

class _Feedback extends StatelessWidget {
  const _Feedback({required this.choice, super.key});
  final AnchorChoice choice;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: Container(
      key: const Key('anchor-feedback'),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: (choice.correct ? AppColors.protective : AppColors.caution)
            .withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(
          color: choice.correct ? AppColors.protective : AppColors.caution,
        ),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(
            choice.correct ? Icons.lightbulb_outline : Icons.search_outlined,
            color: choice.correct ? AppColors.protective : AppColors.caution,
          ),
          const SizedBox(width: AppSpacing.sm),
          Expanded(
            child: Text(
              choice.feedback,
              style: const TextStyle(fontWeight: FontWeight.w700, height: 1.35),
            ),
          ),
        ],
      ),
    ),
  );
}

class _CompletionPanel extends StatelessWidget {
  const _CompletionPanel({required this.plan});
  final AnchorLessonPlan plan;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    label: 'Lesson complete. ${plan.outcome}',
    child: TweenAnimationBuilder<double>(
      tween: Tween(begin: 0.96, end: 1),
      duration: AppMotion.duration(context, AppMotion.explanatory),
      curve: AppMotion.curve,
      builder: (context, value, child) =>
          Transform.scale(scale: value, child: child),
      child: Container(
        key: const Key('anchor-completion'),
        padding: const EdgeInsets.all(AppSpacing.lg),
        decoration: BoxDecoration(
          color: AppColors.protective.withValues(alpha: 0.13),
          borderRadius: BorderRadius.circular(AppRadii.card),
          border: Border.all(color: AppColors.protective),
        ),
        child: Column(
          children: [
            const Icon(Icons.verified, color: AppColors.protective, size: 38),
            const SizedBox(height: AppSpacing.sm),
            const Text(
              'Lesson complete',
              style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(
              plan.outcome,
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppColors.textSecondary),
            ),
          ],
        ),
      ),
    ),
  );
}

extension<T> on Iterable<T> {
  T? get firstOrNull {
    final iterator = this.iterator;
    return iterator.moveNext() ? iterator.current : null;
  }
}
