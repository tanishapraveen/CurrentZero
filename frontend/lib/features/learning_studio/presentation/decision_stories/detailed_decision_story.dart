import 'package:flutter/material.dart';

import '../../../../core/design_system/design_tokens.dart';
import '../../domain/learning_game_models.dart';
import '../motion_study/walk_phone_motion.dart';
import 'bank_story_scene.dart';
import 'ensemble_motion.dart';
import 'ensemble_scene.dart';
import 'ensemble_scripts.dart';
import 'story_plans.dart';
import 'story_scene.dart';

/// The scene is presentation only. The governed terminal ID is scored upstream.
class DetailedDecisionStory extends StatefulWidget {
  const DetailedDecisionStory({
    required this.challenge,
    required this.evaluated,
    required this.onOutcome,
    required this.onContinue,
    this.useApprovedBankScene = false,
    this.useEnsembleScene = false,
    super.key,
  });
  final LearningGameChallenge challenge;
  final bool evaluated;
  final ValueChanged<String> onOutcome;
  final VoidCallback onContinue;
  final bool useApprovedBankScene;
  final bool useEnsembleScene;

  @override
  State<DetailedDecisionStory> createState() => _DetailedDecisionStoryState();
}

class _DetailedDecisionStoryState extends State<DetailedDecisionStory>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: _openingDuration,
  )..addStatusListener(_motionStatus);
  LearningGameDecisionBranch? _branch;
  LearningGameDecisionOutcome? _outcome;
  bool _started = false;
  bool _ready = false;
  bool _reduced = false;
  final _sceneKey = GlobalKey();
  final _choicesKey = GlobalKey();

  DecisionStoryPlan? get _plan => decisionStoryPlans[widget.challenge.id];
  Duration get _openingDuration => widget.useEnsembleScene
      ? Duration(
          milliseconds:
              (ensembleOpeningSeconds(ensembleScripts[widget.challenge.id]!) *
                      1000)
                  .round(),
        )
      : widget.useApprovedBankScene
      ? Duration(milliseconds: (motionReadingReadyTime * 1000).round())
      : const Duration(seconds: 7);

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final reduced = MediaQuery.disableAnimationsOf(context);
    if (_started && reduced == _reduced) return;
    _started = true;
    _reduced = reduced;
    if (reduced) {
      _motion.value = 1;
      _ready = true;
    } else {
      _motion.forward();
    }
  }

  void _motionStatus(AnimationStatus status) {
    if (status == AnimationStatus.completed && mounted) {
      setState(() => _ready = true);
    }
  }

  @override
  void dispose() {
    _motion.removeStatusListener(_motionStatus);
    _motion.dispose();
    super.dispose();
  }

  void _play({bool replay = false}) {
    _motion.stop();
    _motion.duration = _branch == null
        ? _openingDuration
        : widget.useEnsembleScene &&
              !ensembleScripts[widget.challenge.id]!
                  .beat(_outcome?.id ?? _branch!.choiceId)
                  .staffConversation
        ? Duration(milliseconds: _outcome == null ? 2400 : 2800)
        : const Duration(seconds: 5);
    _ready = _reduced;
    if (_reduced) {
      _motion.value = 1;
    } else {
      _motion.forward(from: 0);
    }
    if (!replay) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || _sceneKey.currentContext == null) return;
        Scrollable.ensureVisible(
          _sceneKey.currentContext!,
          duration: _reduced
              ? Duration.zero
              : const Duration(milliseconds: 250),
          alignment: .03,
        );
      });
    }
  }

  void _openingChoice(LearningGameOption option) {
    if (!_ready || _branch != null || widget.evaluated) return;
    setState(() {
      _branch = widget.challenge.decisionBranches.singleWhere(
        (b) => b.choiceId == option.id,
      );
      _play();
    });
  }

  void _ending(LearningGameDecisionOutcome outcome) {
    if (!_ready || _branch == null || _outcome != null || widget.evaluated) {
      return;
    }
    setState(() {
      _outcome = outcome;
      _play();
    });
    // Exactly one record, regardless of replay, pause or skip.
    widget.onOutcome(outcome.id);
  }

  String get _narrative =>
      _outcome?.sceneChange ??
      _branch?.consequence ??
      _plan?.message ??
      ensembleScripts[widget.challenge.id]!.opening.body;

  @override
  Widget build(BuildContext context) {
    final shot = _plan?.shot(_branch, _outcome);
    final outcome = _outcome;
    final showVerdict = outcome != null && _ready;
    return Column(
      key: Key('detailed-decision-${widget.challenge.id}'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          widget.challenge.title,
          style: Theme.of(
            context,
          ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 12),
        Container(key: _sceneKey, child: _controls(outcome)),
        if (widget.useEnsembleScene)
          Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              AnimatedBuilder(
                animation: _motion,
                builder: (context, _) => EnsembleScene(
                  challengeId: widget.challenge.id,
                  progress: _motion.value,
                  branch: _branch,
                  outcome: _outcome,
                  narrative: _narrative,
                  reducedMotion: _reduced,
                ),
              ),
            ],
          )
        else if (widget.useApprovedBankScene)
          AnimatedBuilder(
            animation: _motion,
            builder: (context, _) => BankStoryScene(
              progress: _motion.value,
              branch: _branch,
              outcome: _outcome,
              narrative: _narrative,
              reducedMotion: _reduced,
            ),
          )
        else
          Semantics(
            container: true,
            label: '${shot!.screenTitle}. $_narrative',
            child: ClipRRect(
              borderRadius: BorderRadius.circular(18),
              child: LayoutBuilder(
                builder: (context, constraints) => SizedBox(
                  height:
                      constraints.maxWidth *
                      (constraints.maxWidth < 560 ? 470 / 610 : 420 / 900),
                  child: ExcludeSemantics(
                    child: AnimatedBuilder(
                      animation: _motion,
                      builder: (context, _) => CustomPaint(
                        key: Key('detailed-scene-${widget.challenge.id}'),
                        painter: DecisionScenePainter(
                          plan: _plan!,
                          shot: shot,
                          progress: _motion.value,
                          opening: _branch == null,
                          success: outcome?.success,
                        ),
                        child: const SizedBox.expand(),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
        const SizedBox(height: 4),
        const SizedBox(height: 8),
        if (!widget.useApprovedBankScene && !widget.useEnsembleScene)
          Container(
            key: const Key('decision-story-message'),
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: AppColors.surfaceRaised,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.strongBorder),
            ),
            child: Text(
              _narrative,
              style: const TextStyle(fontSize: 18, height: 1.5),
            ),
          ),
        const SizedBox(height: 16),
        if (_ready) SizedBox(key: _choicesKey),
        if (_ready && _branch == null) ...[
          const Text(
            'What would you do?',
            style: TextStyle(fontWeight: FontWeight.w700, fontSize: 20),
          ),
          const SizedBox(height: 10),
          for (final option in widget.challenge.options)
            _choice(
              key: Key('decision-opening-${option.id}'),
              label: option.label,
              onPressed: () => _openingChoice(option),
            ),
        ],
        if (_ready && _branch != null && outcome == null) ...[
          Text(
            _branch!.followUpPrompt,
            key: const Key('decision-follow-up-prompt'),
            style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 20),
          ),
          const SizedBox(height: 10),
          for (final ending in _branch!.outcomes)
            _choice(
              key: Key('decision-outcome-${ending.id}'),
              label: ending.label,
              onPressed: () => _ending(ending),
            ),
        ],
        if (showVerdict) ...[
          Semantics(
            liveRegion: true,
            child: Container(
              key: Key(outcome.success ? 'decision-success' : 'decision-fail'),
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color:
                    (outcome.success
                            ? AppColors.protective
                            : AppColors.destructive)
                        .withValues(alpha: .10),
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: outcome.success
                      ? AppColors.protective
                      : AppColors.destructive,
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    outcome.success ? 'SUCCESS' : 'FAIL',
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.w900,
                      color: outcome.success
                          ? AppColors.protective
                          : AppColors.destructive,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    outcome.explanation,
                    style: const TextStyle(fontSize: 17, height: 1.5),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 14),
          FilledButton.icon(
            key: const Key('decision-review-path'),
            onPressed: widget.onContinue,
            icon: const Icon(Icons.arrow_forward),
            label: const Text('Continue'),
          ),
        ],
      ],
    );
  }

  Widget _controls(LearningGameDecisionOutcome? outcome) => Wrap(
    spacing: 4,
    children: [
      if (!_reduced)
        TextButton.icon(
          key: const Key('decision-motion-toggle'),
          onPressed: () => setState(() {
            if (_motion.isAnimating) {
              _motion.stop();
            } else if (_motion.value == 1) {
              _play(replay: true);
            } else {
              _motion.forward();
            }
          }),
          icon: Icon(
            _motion.isAnimating
                ? Icons.pause
                : _motion.value == 1
                ? Icons.replay
                : Icons.play_arrow,
          ),
          label: Text(
            _motion.isAnimating
                ? 'Pause'
                : _motion.value == 1
                ? 'Replay scene'
                : 'Play',
          ),
        ),
      TextButton(
        key: const Key('decision-skip-scene'),
        onPressed: () {
          setState(() {
            _motion.value = 1;
            _ready = true;
          });
          WidgetsBinding.instance.addPostFrameCallback((_) {
            if (!mounted || _choicesKey.currentContext == null) return;
            Scrollable.ensureVisible(
              _choicesKey.currentContext!,
              alignment: .08,
              duration: _reduced
                  ? Duration.zero
                  : const Duration(milliseconds: 220),
            );
          });
        },
        child: Text(
          outcome != null
              ? 'Show ending'
              : _ready
              ? 'Go to choices'
              : 'Skip to choices',
        ),
      ),
    ],
  );

  Widget _choice({
    required Key key,
    required String label,
    required VoidCallback onPressed,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 10),
    child: OutlinedButton(
      key: key,
      onPressed: onPressed,
      style: OutlinedButton.styleFrom(
        padding: const EdgeInsets.all(18),
        alignment: Alignment.centerLeft,
      ),
      child: Text(label, style: const TextStyle(fontSize: 17, height: 1.35)),
    ),
  );
}
