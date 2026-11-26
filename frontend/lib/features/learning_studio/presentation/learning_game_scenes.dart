import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../domain/learning_game_models.dart';
import 'professional_character.dart';
import 'spot_scenes/detailed_spot_scene.dart';
import 'spot_scenes/spot_scene_plans.dart';

class SpotRedFlagScene extends StatefulWidget {
  const SpotRedFlagScene({
    required this.challenge,
    required this.selected,
    required this.evaluated,
    required this.onSelect,
    super.key,
  });

  final LearningGameChallenge challenge;
  final Set<String> selected;
  final bool evaluated;
  final ValueChanged<String> onSelect;

  @override
  State<SpotRedFlagScene> createState() => _SpotRedFlagSceneState();
}

class _SpotRedFlagSceneState extends State<SpotRedFlagScene>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  var _started = false;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 4200),
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (detailedSpotPlans.containsKey(widget.challenge.id)) return;
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
    } else if (!_started) {
      _started = true;
      _controller.forward();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) =>
      detailedSpotPlans.containsKey(widget.challenge.id)
      ? DetailedSpotScene(
          key: ValueKey(widget.challenge.id),
          challenge: widget.challenge,
          selected: widget.selected,
          evaluated: widget.evaluated,
          onSelect: widget.onSelect,
        )
      : Semantics(
          container: true,
          label:
              '${widget.challenge.title}. Animated ${widget.challenge.surface.name} scene. ${widget.challenge.surfaceLines.join(' ')}',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Container(
                key: Key('spot-scene-${widget.challenge.id}'),
                height: 330,
                decoration: BoxDecoration(
                  color: AppColors.surfaceInset,
                  borderRadius: BorderRadius.circular(AppRadii.hero),
                  border: Border.all(
                    color: AppColors.learning.withValues(alpha: 0.65),
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: LayoutBuilder(
                  builder: (context, constraints) {
                    if (widget.challenge.id == 'rf_delivery' ||
                        widget.challenge.id == 'rf_school') {
                      return AnimatedBuilder(
                        animation: _controller,
                        builder: (context, _) => Opacity(
                          opacity: Curves.easeOut.transform(
                            (_controller.value / 0.18).clamp(0.0, 1.0),
                          ),
                          child: _PrototypeSpotSurface(
                            challenge: widget.challenge,
                            selected: widget.selected,
                            evaluated: widget.evaluated,
                            onSelect: widget.onSelect,
                          ),
                        ),
                      );
                    }
                    return Stack(
                      children: [
                        Positioned.fill(
                          child: ExcludeSemantics(
                            child: AnimatedBuilder(
                              animation: _controller,
                              builder: (context, _) => CustomPaint(
                                painter: _SpotScenePainter(
                                  challenge: widget.challenge,
                                  progress: _controller.value,
                                ),
                                child: const SizedBox.expand(),
                              ),
                            ),
                          ),
                        ),
                        for (
                          var index = 0;
                          index < widget.challenge.options.length;
                          index++
                        )
                          Positioned(
                            left: constraints.maxWidth * 0.49,
                            top: 88 + index * 54,
                            width: constraints.maxWidth * 0.45,
                            child: _SceneTapRegion(
                              option: widget.challenge.options[index],
                              selected: widget.selected.contains(
                                widget.challenge.options[index].id,
                              ),
                              correct: widget.challenge.correctOptionIds
                                  .contains(widget.challenge.options[index].id),
                              evaluated: widget.evaluated,
                              onPressed: () => widget.onSelect(
                                widget.challenge.options[index].id,
                              ),
                            ),
                          ),
                      ],
                    );
                  },
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
              Row(
                children: [
                  const Expanded(
                    child: Text(
                      'The scene may contain any number of suspicious clues—including none.',
                      style: TextStyle(
                        color: AppColors.textSecondary,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                  IconButton(
                    tooltip: 'Replay scene',
                    onPressed: MediaQuery.disableAnimationsOf(context)
                        ? null
                        : () => _controller.forward(from: 0),
                    icon: const Icon(Icons.replay),
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.sm),
              ExpansionTile(
                key: Key('spot-accessible-list-${widget.challenge.id}'),
                tilePadding: EdgeInsets.zero,
                childrenPadding: const EdgeInsets.only(top: AppSpacing.sm),
                title: const Text(
                  'Keyboard and screen-reader clue list',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                subtitle: const Text(
                  'Use this list if selecting the scene is hard.',
                ),
                children: [
                  for (final option in widget.challenge.options) ...[
                    _EvidenceRegion(
                      option: option,
                      selected: widget.selected.contains(option.id),
                      correct: widget.challenge.correctOptionIds.contains(
                        option.id,
                      ),
                      evaluated: widget.evaluated,
                      onPressed: () => widget.onSelect(option.id),
                    ),
                    const SizedBox(height: AppSpacing.sm),
                  ],
                ],
              ),
            ],
          ),
        );
}

class _PrototypeSpotSurface extends StatelessWidget {
  const _PrototypeSpotSurface({
    required this.challenge,
    required this.selected,
    required this.evaluated,
    required this.onSelect,
  });

  final LearningGameChallenge challenge;
  final Set<String> selected;
  final bool evaluated;
  final ValueChanged<String> onSelect;

  @override
  Widget build(BuildContext context) {
    final email = challenge.id == 'rf_school';
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.sm),
      child: Container(
        padding: const EdgeInsets.all(AppSpacing.sm),
        decoration: BoxDecoration(
          color: email ? AppColors.surfaceRaised : const Color(0xff101725),
          borderRadius: BorderRadius.circular(email ? 10 : 26),
          border: Border.all(color: AppColors.strongBorder, width: 2),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Icon(
                  email ? Icons.email_outlined : Icons.sms_outlined,
                  color: AppColors.learning,
                ),
                const SizedBox(width: AppSpacing.xs),
                Expanded(
                  child: Text(
                    email
                        ? 'Inbox · School login alert'
                        : 'Messages · Delivery update',
                    style: const TextStyle(fontWeight: FontWeight.w900),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            if (email)
              const Text(
                'Tap the parts of this email that matter.',
                style: TextStyle(color: AppColors.textSecondary),
              )
            else
              const Text(
                'Tap suspicious details inside the message.',
                style: TextStyle(color: AppColors.textSecondary),
              ),
            const SizedBox(height: 6),
            Expanded(
              child: SingleChildScrollView(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (final option in challenge.options) ...[
                      _PrototypeMessageRegion(
                        option: option,
                        selected: selected.contains(option.id),
                        correct: challenge.correctOptionIds.contains(option.id),
                        evaluated: evaluated,
                        prefix: _prefixFor(option.label, email),
                        onTap: () => onSelect(option.id),
                      ),
                      const SizedBox(height: 5),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  String _prefixFor(String label, bool email) {
    if (email && label == 'School IT') return 'FROM';
    if (email && label.contains('Sunday')) return 'SUBJECT';
    if (!email && label == 'PARCEL TEAM') return 'SENDER';
    if (label.contains('.invalid')) return 'LINK';
    return 'MESSAGE';
  }
}

class _PrototypeMessageRegion extends StatelessWidget {
  const _PrototypeMessageRegion({
    required this.option,
    required this.selected,
    required this.correct,
    required this.evaluated,
    required this.prefix,
    required this.onTap,
  });

  final LearningGameOption option;
  final bool selected;
  final bool correct;
  final bool evaluated;
  final String prefix;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = evaluated && correct
        ? AppColors.destructive
        : evaluated && selected
        ? AppColors.caution
        : selected
        ? AppColors.learning
        : AppColors.subtleBorder;
    return Semantics(
      button: true,
      selected: selected,
      label: '$prefix: ${option.label}',
      hint: evaluated ? option.detail : 'Mark this part for review',
      child: InkWell(
        key: Key('scene-region-${option.id}'),
        onTap: evaluated ? null : onTap,
        borderRadius: BorderRadius.circular(8),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          constraints: const BoxConstraints(minHeight: 48),
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.sm,
            vertical: 7,
          ),
          decoration: BoxDecoration(
            color: color.withValues(
              alpha: selected || (evaluated && correct) ? 0.14 : 0.03,
            ),
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: color, width: selected ? 2 : 1),
          ),
          child: Row(
            children: [
              SizedBox(
                width: 58,
                child: Text(
                  prefix,
                  style: const TextStyle(
                    color: AppColors.textMuted,
                    fontSize: 10,
                    fontWeight: FontWeight.w900,
                    letterSpacing: 0.7,
                  ),
                ),
              ),
              Expanded(
                child: Text(
                  option.label,
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
              ),
              if (selected || (evaluated && correct))
                Icon(
                  evaluated && correct ? Icons.flag_outlined : Icons.circle,
                  color: color,
                  size: 18,
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _EvidenceRegion extends StatelessWidget {
  const _EvidenceRegion({
    required this.option,
    required this.selected,
    required this.correct,
    required this.evaluated,
    required this.onPressed,
  });

  final LearningGameOption option;
  final bool selected;
  final bool correct;
  final bool evaluated;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    final color = evaluated
        ? correct
              ? AppColors.destructive
              : selected
              ? AppColors.caution
              : AppColors.strongBorder
        : selected
        ? AppColors.learning
        : AppColors.strongBorder;
    return Semantics(
      button: true,
      selected: selected,
      label: option.label,
      hint: evaluated ? option.detail : 'Mark this region for review',
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 180),
        decoration: BoxDecoration(
          color: color.withValues(
            alpha: selected || (evaluated && correct) ? 0.16 : 0.04,
          ),
          borderRadius: BorderRadius.circular(AppRadii.control),
          border: Border.all(color: color, width: selected ? 2 : 1),
        ),
        child: InkWell(
          key: Key('game-option-${option.id}'),
          onTap: evaluated ? null : onPressed,
          borderRadius: BorderRadius.circular(AppRadii.control),
          child: Padding(
            padding: const EdgeInsets.all(AppSpacing.md),
            child: Row(
              children: [
                Icon(
                  evaluated && correct
                      ? Icons.check_circle_outline
                      : selected
                      ? Icons.radio_button_checked
                      : Icons.radio_button_unchecked,
                  color: color,
                ),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        option.label,
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                      if (evaluated) ...[
                        const SizedBox(height: 3),
                        Text(
                          option.detail,
                          style: const TextStyle(
                            color: AppColors.textSecondary,
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _SceneTapRegion extends StatelessWidget {
  const _SceneTapRegion({
    required this.option,
    required this.selected,
    required this.correct,
    required this.evaluated,
    required this.onPressed,
  });

  final LearningGameOption option;
  final bool selected;
  final bool correct;
  final bool evaluated;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    final semanticColor = evaluated
        ? correct
              ? AppColors.destructive
              : selected
              ? AppColors.caution
              : AppColors.strongBorder
        : selected
        ? AppColors.action
        : AppColors.strongBorder;
    return Semantics(
      button: true,
      selected: selected,
      label: 'Scene region: ${option.label}',
      hint: evaluated ? option.detail : 'Select or clear this clue',
      child: Material(
        color: AppColors.surfaceRaised.withValues(alpha: 0.94),
        borderRadius: BorderRadius.circular(AppRadii.control),
        child: InkWell(
          key: Key('scene-region-${option.id}'),
          onTap: evaluated ? null : onPressed,
          borderRadius: BorderRadius.circular(AppRadii.control),
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 180),
            constraints: const BoxConstraints(minHeight: 48),
            padding: const EdgeInsets.symmetric(
              horizontal: AppSpacing.sm,
              vertical: AppSpacing.xs,
            ),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(AppRadii.control),
              border: Border.all(
                color: semanticColor,
                width: selected || (evaluated && correct) ? 2 : 1,
              ),
              color: semanticColor.withValues(
                alpha: selected || (evaluated && correct) ? 0.14 : 0.04,
              ),
            ),
            child: Row(
              children: [
                Icon(
                  evaluated && correct
                      ? Icons.flag_rounded
                      : selected
                      ? Icons.check_box_outlined
                      : Icons.crop_free,
                  size: 19,
                  color: semanticColor,
                ),
                const SizedBox(width: AppSpacing.xs),
                Expanded(
                  child: Text(
                    option.label,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

enum _DecisionPhase { opening, firstChoice, consequence, followUp, terminal }

class BranchingDecisionStory extends StatefulWidget {
  const BranchingDecisionStory({
    required this.challenge,
    required this.evaluated,
    required this.onOutcome,
    required this.onContinue,
    super.key,
  });

  final LearningGameChallenge challenge;
  final bool evaluated;
  final ValueChanged<String> onOutcome;
  final VoidCallback onContinue;

  @override
  State<BranchingDecisionStory> createState() => _BranchingDecisionStoryState();
}

class _BranchingDecisionStoryState extends State<BranchingDecisionStory>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 3600),
  );
  _DecisionPhase _phase = _DecisionPhase.opening;
  LearningGameDecisionBranch? _branch;
  LearningGameDecisionOutcome? _outcome;
  var _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_started) return;
    _started = true;
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
      _phase = _DecisionPhase.firstChoice;
    } else {
      _controller.forward().whenComplete(() {
        if (mounted && _phase == _DecisionPhase.opening) {
          setState(() => _phase = _DecisionPhase.firstChoice);
        }
      });
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _chooseOpening(LearningGameOption option) {
    final branch = widget.challenge.decisionBranches.singleWhere(
      (item) => item.choiceId == option.id,
    );
    setState(() {
      _branch = branch;
      _phase = _DecisionPhase.consequence;
    });
    if (MediaQuery.disableAnimationsOf(context)) {
      setState(() => _phase = _DecisionPhase.followUp);
      return;
    }
    _controller
      ..duration = const Duration(milliseconds: 2500)
      ..forward(from: 0).whenComplete(() {
        if (mounted && _phase == _DecisionPhase.consequence) {
          setState(() => _phase = _DecisionPhase.followUp);
        }
      });
  }

  void _chooseOutcome(LearningGameDecisionOutcome outcome) {
    setState(() {
      _outcome = outcome;
      _phase = _DecisionPhase.terminal;
    });
    if (!MediaQuery.disableAnimationsOf(context)) {
      _controller
        ..duration = const Duration(milliseconds: 2600)
        ..forward(from: 0);
    }
    widget.onOutcome(outcome.id);
  }

  @override
  Widget build(BuildContext context) {
    final outcome = _outcome;
    return Column(
      key: Key('decision-story-${widget.challenge.id}'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(
          container: true,
          label: _sceneSemantics,
          child: Container(
            height: 380,
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [
                  (_terminalColor ?? AppColors.learning).withValues(
                    alpha: 0.18,
                  ),
                  AppColors.surfaceInset,
                ],
              ),
              borderRadius: BorderRadius.circular(AppRadii.hero),
              border: Border.all(
                color: _terminalColor ?? AppColors.strongBorder,
              ),
            ),
            clipBehavior: Clip.antiAlias,
            child: ExcludeSemantics(
              child: AnimatedBuilder(
                animation: _controller,
                builder: (context, _) {
                  final branchIndex = _branch == null
                      ? 1
                      : widget.challenge.decisionBranches.indexOf(_branch!);
                  if (widget.challenge.id == 'wwyd_package' ||
                      widget.challenge.id == 'wwyd_school') {
                    return _PrototypeDecisionScene(
                      challengeId: widget.challenge.id,
                      phase: _phase,
                      progress: _controller.value,
                      branchIndex: branchIndex,
                      success: outcome?.success,
                    );
                  }
                  return CustomPaint(
                    painter: _DecisionScenePainter(
                      challengeId: widget.challenge.id,
                      phase: _phase,
                      progress: _controller.value,
                      branchIndex: branchIndex,
                      success: outcome?.success,
                    ),
                    child: const SizedBox.expand(),
                  );
                },
              ),
            ),
          ),
        ),
        const SizedBox(height: AppSpacing.md),
        AnimatedSwitcher(
          duration: const Duration(milliseconds: 220),
          child: switch (_phase) {
            _DecisionPhase.opening => _openingCopy(),
            _DecisionPhase.firstChoice => _openingChoices(),
            _DecisionPhase.consequence => _consequenceCopy(),
            _DecisionPhase.followUp => _followUpChoices(),
            _DecisionPhase.terminal => _terminal(outcome!),
          },
        ),
      ],
    );
  }

  Color? get _terminalColor => _phase == _DecisionPhase.terminal
      ? (_outcome!.success ? AppColors.protective : AppColors.destructive)
      : null;

  String get _sceneSemantics {
    if (_phase == _DecisionPhase.terminal) {
      return '${_outcome!.success ? 'Safer choice' : 'This choice could be risky'}. ${_outcome!.sceneChange}';
    }
    if (_branch != null) return _branch!.consequence;
    return '${widget.challenge.prompt} ${widget.challenge.surfaceLines.join(' ')}';
  }

  Widget _openingCopy() => Column(
    key: const ValueKey('opening'),
    children: [
      const LinearProgressIndicator(),
      const SizedBox(height: AppSpacing.sm),
      const Text(
        'Watch the scene begin…',
        textAlign: TextAlign.center,
        style: TextStyle(
          color: AppColors.textSecondary,
          fontWeight: FontWeight.w800,
        ),
      ),
      TextButton(
        key: const Key('decision-skip-opening'),
        onPressed: () {
          _controller.stop();
          setState(() => _phase = _DecisionPhase.firstChoice);
        },
        child: const Text('Skip to the decision'),
      ),
    ],
  );

  Widget _openingChoices() => Column(
    key: const ValueKey('choices'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text(
        widget.challenge.prompt,
        style: Theme.of(
          context,
        ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
      ),
      const SizedBox(height: AppSpacing.sm),
      for (final option in widget.challenge.options) ...[
        OutlinedButton(
          key: Key('decision-opening-${option.id}'),
          onPressed: () => _chooseOpening(option),
          style: OutlinedButton.styleFrom(
            padding: const EdgeInsets.all(AppSpacing.md),
            alignment: Alignment.centerLeft,
          ),
          child: Text(option.label),
        ),
        const SizedBox(height: AppSpacing.sm),
      ],
    ],
  );

  Widget _consequenceCopy() => Column(
    key: const ValueKey('consequence'),
    children: [
      Text(
        'Your choice changes the scene',
        style: Theme.of(
          context,
        ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
      ),
      const SizedBox(height: AppSpacing.sm),
      Text(_branch!.consequence, textAlign: TextAlign.center),
      const SizedBox(height: AppSpacing.md),
      const LinearProgressIndicator(),
    ],
  );

  Widget _followUpChoices() => Column(
    key: const ValueKey('follow-up'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Text(
        _branch!.followUpPrompt,
        key: const Key('decision-follow-up-prompt'),
        style: Theme.of(
          context,
        ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
      ),
      const SizedBox(height: AppSpacing.sm),
      for (final outcome in _branch!.outcomes) ...[
        FilledButton.tonal(
          key: Key('decision-outcome-${outcome.id}'),
          onPressed: () => _chooseOutcome(outcome),
          style: FilledButton.styleFrom(
            padding: const EdgeInsets.all(AppSpacing.md),
            alignment: Alignment.centerLeft,
          ),
          child: Text(outcome.label),
        ),
        const SizedBox(height: AppSpacing.sm),
      ],
      const Text(
        'No answer is revealed until the story reaches its ending.',
        style: TextStyle(color: AppColors.textMuted),
      ),
    ],
  );

  Widget _terminal(LearningGameDecisionOutcome outcome) {
    final color = outcome.success
        ? AppColors.protective
        : AppColors.destructive;
    return Semantics(
      liveRegion: true,
      child: Container(
        key: Key(outcome.success ? 'decision-success' : 'decision-fail'),
        padding: const EdgeInsets.all(AppSpacing.lg),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.13),
          borderRadius: BorderRadius.circular(AppRadii.card),
          border: Border.all(color: color, width: 2),
        ),
        child: Column(
          children: [
            Text(
              outcome.success ? 'SAFER PATH' : 'THERE IS A SAFER OPTION',
              style: TextStyle(
                color: color,
                fontSize: 25,
                fontWeight: FontWeight.w900,
              ),
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(outcome.sceneChange, textAlign: TextAlign.center),
            const SizedBox(height: AppSpacing.sm),
            Text(
              outcome.explanation,
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppColors.textSecondary),
            ),
            const SizedBox(height: AppSpacing.md),
            FilledButton.icon(
              key: const Key('decision-review-path'),
              onPressed: widget.evaluated ? widget.onContinue : null,
              icon: const Icon(Icons.route_outlined),
              label: const Text('Review why this path ended here'),
            ),
          ],
        ),
      ),
    );
  }
}

class _PrototypeDecisionScene extends StatelessWidget {
  const _PrototypeDecisionScene({
    required this.challengeId,
    required this.phase,
    required this.progress,
    required this.branchIndex,
    required this.success,
  });

  final String challengeId;
  final _DecisionPhase phase;
  final double progress;
  final int branchIndex;
  final bool? success;

  @override
  Widget build(BuildContext context) {
    final package = challengeId == 'wwyd_package';
    final routeColor = phase == _DecisionPhase.terminal
        ? (success! ? AppColors.protective : AppColors.destructive)
        : phase == _DecisionPhase.consequence ||
              phase == _DecisionPhase.followUp
        ? switch (branchIndex) {
            0 => AppColors.destructive,
            1 => AppColors.protective,
            _ => AppColors.caution,
          }
        : AppColors.learning;
    return MediaQuery(
      key: Key('prototype-decision-scene-$challengeId'),
      data: MediaQuery.of(context).copyWith(textScaler: TextScaler.noScaling),
      child: LayoutBuilder(
        builder: (context, constraints) => Stack(
          children: [
            Positioned.fill(
              child: CustomPaint(
                painter: _PrototypeDecisionBackground(
                  progress: progress,
                  phase: phase,
                  success: success,
                  routeColor: routeColor,
                ),
              ),
            ),
            Positioned(
              left: constraints.maxWidth * 0.48,
              right: 16,
              top: 30,
              bottom: 30,
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 260),
                padding: const EdgeInsets.all(AppSpacing.sm),
                decoration: BoxDecoration(
                  color: AppColors.surfaceRaised,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(color: routeColor, width: 3),
                  boxShadow: const [
                    BoxShadow(color: Colors.black26, blurRadius: 14),
                  ],
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      children: [
                        Icon(
                          package
                              ? Icons.local_shipping_outlined
                              : Icons.school_outlined,
                          color: routeColor,
                        ),
                        const SizedBox(width: 5),
                        Expanded(
                          child: Text(
                            package ? 'Delivery update' : 'School email',
                            style: const TextStyle(fontWeight: FontWeight.w900),
                          ),
                        ),
                      ],
                    ),
                    const Divider(),
                    Text(
                      package
                          ? 'Package held. Pay a \$1.49 redelivery fee.'
                          : 'Your account expires today. Sign in now.',
                      style: const TextStyle(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      package ? 'parcel-help.invalid' : 'school-access.invalid',
                      style: const TextStyle(
                        color: AppColors.destructive,
                        fontFamily: 'monospace',
                        fontSize: 11,
                      ),
                    ),
                    const Spacer(),
                    _DecisionRouteLabel(
                      phase: phase,
                      branchIndex: branchIndex,
                      color: routeColor,
                      success: success,
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DecisionRouteLabel extends StatelessWidget {
  const _DecisionRouteLabel({
    required this.phase,
    required this.branchIndex,
    required this.color,
    required this.success,
  });

  final _DecisionPhase phase;
  final int branchIndex;
  final Color color;
  final bool? success;

  @override
  Widget build(BuildContext context) {
    final active =
        phase != _DecisionPhase.opening && phase != _DecisionPhase.firstChoice;
    final label = !active
        ? 'A message is asking for action'
        : phase == _DecisionPhase.terminal
        ? (success! ? 'Trusted route reached' : 'Risk remains')
        : switch (branchIndex) {
            0 => 'Message link controls the route',
            1 => 'You open a trusted route',
            _ => 'The same sender answers',
          };
    return AnimatedContainer(
      duration: const Duration(milliseconds: 260),
      padding: const EdgeInsets.all(8),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        children: [
          Icon(
            !active
                ? Icons.touch_app_outlined
                : phase == _DecisionPhase.terminal && success == true
                ? Icons.verified_user_outlined
                : branchIndex == 1
                ? Icons.open_in_new
                : Icons.warning_amber_rounded,
            color: color,
            size: 20,
          ),
          const SizedBox(width: 6),
          Expanded(
            child: Text(
              label,
              style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w900),
            ),
          ),
        ],
      ),
    );
  }
}

class _PrototypeDecisionBackground extends CustomPainter {
  const _PrototypeDecisionBackground({
    required this.progress,
    required this.phase,
    required this.success,
    required this.routeColor,
  });

  final double progress;
  final _DecisionPhase phase;
  final bool? success;
  final Color routeColor;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(
      Rect.fromLTWH(0, size.height * 0.84, size.width, size.height * 0.16),
      Paint()..color = AppColors.subtleBorder,
    );
    final moving = Curves.easeInOut.transform((progress / 0.6).clamp(0.0, 1.0));
    final x = phase == _DecisionPhase.opening
        ? _mix(size.width * 0.08, size.width * 0.28, moving)
        : size.width * 0.28;
    paintProfessionalCharacter(
      canvas,
      Offset(x, size.height * 0.8),
      scale: size.width < 430 ? 0.64 : 0.78,
      variant: success == true
          ? 2
          : phase == _DecisionPhase.consequence || success == false
          ? 1
          : 0,
      emotion: success == true
          ? CharacterEmotion.relieved
          : phase == _DecisionPhase.consequence || success == false
          ? CharacterEmotion.concerned
          : CharacterEmotion.focused,
      pose: success == true ? CharacterPose.celebrate : CharacterPose.phone,
      accent: routeColor,
    );
    if (phase == _DecisionPhase.consequence ||
        phase == _DecisionPhase.followUp ||
        phase == _DecisionPhase.terminal) {
      final path = Paint()
        ..color = routeColor
        ..strokeWidth = 6
        ..strokeCap = StrokeCap.round;
      canvas.drawLine(
        Offset(size.width * 0.36, size.height * 0.58),
        Offset(size.width * 0.48, size.height * 0.58),
        path,
      );
      canvas.drawCircle(
        Offset(size.width * 0.45, size.height * 0.58),
        9,
        Paint()..color = routeColor,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _PrototypeDecisionBackground oldDelegate) =>
      oldDelegate.progress != progress ||
      oldDelegate.phase != phase ||
      oldDelegate.success != success ||
      oldDelegate.routeColor != routeColor;
}

class _SpotScenePainter extends CustomPainter {
  const _SpotScenePainter({required this.challenge, required this.progress});

  final LearningGameChallenge challenge;
  final double progress;

  @override
  void paint(Canvas canvas, Size size) {
    final enter = Curves.easeOut.transform((progress / 0.3).clamp(0.0, 1.0));
    final reveal = Curves.easeOutBack
        .transform(((progress - 0.25) / 0.35).clamp(0.0, 1.0))
        .clamp(0.0, 1.0);
    final inspect = Curves.easeInOut.transform(
      ((progress - 0.65) / 0.3).clamp(0.0, 1.0),
    );
    _paintRoom(canvas, size, challenge.surface);
    final person = Offset(
      _mix(-45, size.width * 0.22, enter),
      size.height * 0.62,
    );
    _paintPerson(
      canvas,
      person,
      phone:
          challenge.surface == LearningGameSurface.sms ||
          challenge.surface == LearningGameSurface.qr,
    );
    final target = Offset(size.width * 0.67, size.height * 0.48);
    _paintSurface(
      canvas,
      target,
      challenge.surface,
      reveal,
      challenge.surfaceLines,
    );
    if (inspect > 0) {
      canvas.drawCircle(
        target,
        82 + inspect * 8,
        Paint()
          ..color = AppColors.caution.withValues(alpha: inspect)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 4,
      );
      _paintIcon(
        canvas,
        Icons.search,
        target.translate(68, 68),
        30,
        AppColors.caution,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _SpotScenePainter oldDelegate) =>
      oldDelegate.progress != progress;
}

class _DecisionScenePainter extends CustomPainter {
  const _DecisionScenePainter({
    required this.challengeId,
    required this.phase,
    required this.progress,
    required this.branchIndex,
    required this.success,
  });

  final String challengeId;
  final _DecisionPhase phase;
  final double progress;
  final int branchIndex;
  final bool? success;

  @override
  void paint(Canvas canvas, Size size) {
    _paintDecisionEnvironment(canvas, size, challengeId);
    final walk = Curves.easeInOut.transform((progress / 0.48).clamp(0.0, 1.0));
    final actorX = _mix(
      size.width * 0.08,
      size.width * 0.3,
      phase == _DecisionPhase.opening ? walk : 1,
    );
    final alarm =
        phase == _DecisionPhase.consequence || phase == _DecisionPhase.followUp;
    final resolved = phase == _DecisionPhase.terminal;
    _paintPerson(
      canvas,
      Offset(actorX, size.height * 0.66),
      phone: progress > 0.46 || phase != _DecisionPhase.opening,
      worried: alarm || (resolved && success == false),
      celebrating: resolved && success == true,
    );
    final device = Offset(size.width * 0.7, size.height * 0.48);
    _paintStoryDevice(canvas, device, challengeId, branchIndex, phase, success);
    if (resolved && success == true) _paintConfetti(canvas, size, progress);
  }

  @override
  bool shouldRepaint(covariant _DecisionScenePainter oldDelegate) =>
      oldDelegate.progress != progress ||
      oldDelegate.phase != phase ||
      oldDelegate.success != success;
}

void _paintRoom(Canvas canvas, Size size, LearningGameSurface surface) {
  final line = Paint()..color = AppColors.subtleBorder;
  canvas.drawRect(
    Rect.fromLTWH(0, size.height * 0.82, size.width, size.height * 0.18),
    line,
  );
  if (surface == LearningGameSurface.qr) {
    canvas.drawRect(
      Rect.fromLTWH(size.width * 0.52, 25, 150, 210),
      Paint()..color = AppColors.surfaceRaised,
    );
    canvas.drawLine(
      Offset(size.width * 0.48, 0),
      Offset(size.width * 0.48, size.height),
      Paint()
        ..color = AppColors.strongBorder
        ..strokeWidth = 3,
    );
  } else if (surface == LearningGameSurface.email ||
      surface == LearningGameSurface.screenshot) {
    canvas.drawRect(
      Rect.fromLTWH(
        size.width * 0.48,
        size.height * 0.65,
        size.width * 0.42,
        12,
      ),
      Paint()..color = AppColors.strongBorder,
    );
  }
}

void _paintDecisionEnvironment(Canvas canvas, Size size, String id) {
  final surface = Paint()..color = AppColors.subtleBorder;
  canvas.drawRect(
    Rect.fromLTWH(0, size.height * 0.84, size.width, size.height * 0.16),
    surface,
  );
  if (id.contains('qr')) {
    canvas.drawRect(
      Rect.fromLTWH(size.width * 0.56, 28, 120, 190),
      Paint()..color = const Color(0xff27324b),
    );
    _paintIcon(
      canvas,
      Icons.school_outlined,
      Offset(size.width * 0.18, 62),
      52,
      AppColors.learning,
    );
  } else if (id.contains('support') ||
      id.contains('reset') ||
      id.contains('school')) {
    canvas.drawRect(
      Rect.fromLTWH(
        size.width * 0.53,
        size.height * 0.66,
        size.width * 0.35,
        12,
      ),
      Paint()..color = AppColors.strongBorder,
    );
    _paintIcon(
      canvas,
      Icons.chair_outlined,
      Offset(size.width * 0.16, size.height * 0.72),
      55,
      AppColors.textMuted,
    );
  } else {
    _paintIcon(
      canvas,
      Icons.home_outlined,
      Offset(size.width * 0.13, 58),
      54,
      AppColors.textMuted,
    );
  }
}

void _paintPerson(
  Canvas canvas,
  Offset center, {
  bool phone = false,
  bool worried = false,
  bool celebrating = false,
}) {
  paintProfessionalCharacter(
    canvas,
    center.translate(0, 65),
    scale: 0.82,
    variant: celebrating
        ? 2
        : worried
        ? 1
        : 0,
    accent: celebrating ? AppColors.protective : AppColors.action,
    emotion: celebrating
        ? CharacterEmotion.relieved
        : worried
        ? CharacterEmotion.concerned
        : CharacterEmotion.focused,
    pose: celebrating
        ? CharacterPose.celebrate
        : phone
        ? CharacterPose.phone
        : CharacterPose.standing,
  );
}

void _paintSurface(
  Canvas canvas,
  Offset center,
  LearningGameSurface surface,
  double opacity,
  List<String> lines,
) {
  canvas.saveLayer(
    null,
    Paint()..color = Colors.white.withValues(alpha: opacity),
  );
  final isPhone = surface == LearningGameSurface.sms;
  final isPoster = surface == LearningGameSurface.qr;
  final width = isPhone ? 115.0 : 230.0;
  final height = isPhone ? 205.0 : 170.0;
  final rect = RRect.fromRectAndRadius(
    Rect.fromCenter(center: center, width: width, height: height),
    Radius.circular(isPoster ? 3 : 18),
  );
  canvas.drawRRect(rect, Paint()..color = AppColors.surfaceRaised);
  canvas.drawRRect(
    rect,
    Paint()
      ..color = AppColors.strongBorder
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3,
  );
  _paintIcon(
    canvas,
    switch (surface) {
      LearningGameSurface.sms => Icons.sms_outlined,
      LearningGameSurface.email => Icons.email_outlined,
      LearningGameSurface.qr => Icons.qr_code_2,
      LearningGameSurface.screenshot => Icons.desktop_windows_outlined,
      _ => Icons.article_outlined,
    },
    center.translate(0, -45),
    isPoster ? 62 : 34,
    AppColors.learning,
  );
  final text = lines.take(2).join(' · ');
  final tp = TextPainter(
    text: TextSpan(
      text: text,
      style: const TextStyle(
        color: AppColors.textPrimary,
        fontSize: 11,
        fontWeight: FontWeight.w700,
      ),
    ),
    textDirection: TextDirection.ltr,
    maxLines: 3,
    ellipsis: '…',
  )..layout(maxWidth: width - 22);
  tp.paint(canvas, Offset(center.dx - tp.width / 2, center.dy + 13));
  canvas.restore();
}

void _paintStoryDevice(
  Canvas canvas,
  Offset center,
  String id,
  int branch,
  _DecisionPhase phase,
  bool? success,
) {
  final color = phase == _DecisionPhase.terminal
      ? (success! ? AppColors.protective : AppColors.destructive)
      : phase == _DecisionPhase.consequence || phase == _DecisionPhase.followUp
      ? AppColors.caution
      : AppColors.learning;
  final rect = RRect.fromRectAndRadius(
    Rect.fromCenter(center: center, width: 190, height: 205),
    const Radius.circular(20),
  );
  canvas.drawRRect(rect, Paint()..color = AppColors.surfaceRaised);
  canvas.drawRRect(
    rect,
    Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4,
  );
  final icon = phase == _DecisionPhase.terminal
      ? (success! ? Icons.verified_user_outlined : Icons.warning_amber_rounded)
      : switch (id) {
          _ when id.contains('package') => Icons.local_shipping_outlined,
          _ when id.contains('school') => Icons.school_outlined,
          _ when id.contains('bank') => Icons.account_balance_outlined,
          _ when id.contains('reset') => Icons.lock_reset,
          _ when id.contains('qr') => Icons.qr_code_2,
          _ when id.contains('support') => Icons.desktop_windows_outlined,
          _ when id.contains('social') => Icons.forum_outlined,
          _ => Icons.badge_outlined,
        };
  _paintIcon(canvas, icon, center.translate(0, -34), 62, color);
  if (phase == _DecisionPhase.consequence || phase == _DecisionPhase.followUp) {
    final arrows = Paint()
      ..color = color
      ..strokeWidth = 6
      ..strokeCap = StrokeCap.round;
    final direction = branch == 0
        ? -1.0
        : branch == 2
        ? 1.0
        : 0.0;
    canvas.drawLine(
      center.translate(0, 28),
      center.translate(direction * 55, 68),
      arrows,
    );
    canvas.drawCircle(
      center.translate(direction * 55, 68),
      12,
      Paint()..color = color,
    );
  }
}

void _paintConfetti(Canvas canvas, Size size, double progress) {
  final colors = [
    AppColors.caution,
    AppColors.learning,
    AppColors.protective,
    const Color(0xffff66c4),
  ];
  for (var index = 0; index < 26; index++) {
    final x = ((index * 47) % 100) / 100 * size.width;
    final y =
        (((index * 31) % 90) / 90 * size.height * 0.7 + progress * 100) %
        (size.height * 0.72);
    canvas.save();
    canvas.translate(x, y);
    canvas.rotate(index * 0.47 + progress * math.pi);
    canvas.drawRect(
      const Rect.fromLTWH(-3, -7, 6, 14),
      Paint()..color = colors[index % colors.length],
    );
    canvas.restore();
  }
}

void _paintIcon(
  Canvas canvas,
  IconData icon,
  Offset center,
  double size,
  Color color,
) {
  final painter = TextPainter(
    text: TextSpan(
      text: String.fromCharCode(icon.codePoint),
      style: TextStyle(
        fontSize: size,
        fontFamily: icon.fontFamily,
        color: color,
      ),
    ),
    textDirection: TextDirection.ltr,
  )..layout();
  painter.paint(canvas, center - Offset(painter.width / 2, painter.height / 2));
}

double _mix(double start, double end, double amount) =>
    start + (end - start) * amount;
