import 'dart:async';

import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../application/learning_game_engine.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_game_models.dart';
import 'decision_stories/detailed_decision_story.dart';
import 'decision_stories/ensemble_scripts.dart';
import 'decision_stories/story_plans.dart';
import 'learning_game_scenes.dart';
import 'learning_motion.dart';

const _rapidRoundSeconds = 35;

class LearningGameHomePage extends StatelessWidget {
  const LearningGameHomePage({
    required this.catalog,
    required this.controller,
    required this.onBack,
    required this.onNavigate,
    super.key,
  });

  final LearningGameCatalog catalog;
  final LearningStudioController controller;
  final VoidCallback onBack;
  final ValueChanged<String> onNavigate;

  @override
  Widget build(BuildContext context) => ListView(
    key: const Key('learning-game-home'),
    padding: const EdgeInsets.fromLTRB(
      AppSpacing.lg,
      AppSpacing.lg,
      AppSpacing.lg,
      AppSpacing.section,
    ),
    children: [
      Align(
        alignment: Alignment.centerLeft,
        child: TextButton.icon(
          onPressed: onBack,
          icon: const Icon(Icons.arrow_back),
          label: const Text('Back to Learn'),
        ),
      ),
      const SizedBox(height: AppSpacing.sm),
      const AppPageIntro(
        icon: Icons.sports_esports_outlined,
        title: 'Cyber practice that moves',
        description:
            'Find the clue. Make the call.\nSee where your choices take you.',
      ),
      const SizedBox(height: AppSpacing.lg),
      _QuickPlayCard(
        onPressed: () => onNavigate('/learn/games/phish_or_legit'),
      ),
      const SizedBox(height: AppSpacing.lg),
      LayoutBuilder(
        builder: (context, constraints) {
          final wide = constraints.maxWidth >= 760;
          final cards = [
            for (final game in catalog.games)
              _GameLaunchCard(
                game: game,
                completed: controller.completedGameIds.contains(game.id),
                onOpen: () => onNavigate('/learn/games/${game.id}'),
              ),
          ];
          if (!wide) {
            return Column(
              children: [
                for (final card in cards) ...[
                  card,
                  const SizedBox(height: AppSpacing.md),
                ],
              ],
            );
          }
          return GridView.count(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            crossAxisCount: 2,
            childAspectRatio: 1.22,
            mainAxisSpacing: AppSpacing.md,
            crossAxisSpacing: AppSpacing.md,
            children: cards,
          );
        },
      ),
      if (controller.progressMessage case final message?) ...[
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

class LearningGamePlayPage extends StatefulWidget {
  const LearningGamePlayPage({
    required this.game,
    required this.controller,
    required this.onBack,
    this.initialChallengeId,
    super.key,
  });

  final LearningGameDefinition game;
  final LearningStudioController controller;
  final VoidCallback onBack;
  final String? initialChallengeId;

  @override
  State<LearningGamePlayPage> createState() => _LearningGamePlayPageState();
}

class _LearningGamePlayPageState extends State<LearningGamePlayPage> {
  late final LearningGameEngine _engine;
  final _scroll = ScrollController();
  var _transitionScheduled = false;
  var _completionSaved = false;
  Timer? _roundTimer;
  var _rapidRound = true;
  var _secondsRemaining = _rapidRoundSeconds;
  var _challengeSeconds = 0;
  var _speedStars = 0;

  @override
  void initState() {
    super.initState();
    _engine = LearningGameEngine(widget.game)..addListener(_changed);
  }

  @override
  void dispose() {
    _roundTimer?.cancel();
    _scroll.dispose();
    _engine
      ..removeListener(_changed)
      ..dispose();
    super.dispose();
  }

  void _changed() {
    if (mounted) setState(() {});
    if (_engine.state == GameSessionState.complete && !_completionSaved) {
      _roundTimer?.cancel();
      _completionSaved = true;
      unawaited(widget.controller.completeGame(widget.game));
    }
  }

  void _select(String optionId) {
    _engine.select(optionId);
    if (_engine.currentChallenge?.kind != LearningGameKind.findClues) {
      _submit();
    }
  }

  void _submit() {
    final challenge = _engine.currentChallenge;
    if (challenge == null || _engine.selectedOptionIds.isEmpty) return;
    final selected = List<String>.from(_engine.selectedOptionIds);
    final evaluation = _engine.submit();
    if (widget.game.id == 'phish_or_legit' &&
        _rapidRound &&
        _challengeSeconds <= 8 &&
        evaluation.correct) {
      _speedStars += 1;
    }
    unawaited(
      widget.controller.recordGameChallenge(widget.game, challenge, selected),
    );
  }

  void _submitDecisionOutcome(String optionId) {
    final challenge = _engine.currentChallenge;
    if (challenge == null) return;
    _engine.submitDecisionOutcome(optionId);
    unawaited(
      widget.controller.recordGameChallenge(widget.game, challenge, [optionId]),
    );
  }

  void _startRound() {
    _completionSaved = false;
    _secondsRemaining = _rapidRoundSeconds;
    _challengeSeconds = 0;
    _speedStars = 0;
    _engine.start(
      mode: _engine.difficulty,
      firstChallengeId: widget.initialChallengeId,
    );
    _roundTimer?.cancel();
    if (widget.game.id == 'phish_or_legit' && _rapidRound) {
      _roundTimer = Timer.periodic(const Duration(seconds: 1), (_) {
        if (!mounted || _engine.state != GameSessionState.answering) return;
        setState(() {
          _secondsRemaining -= 1;
          _challengeSeconds += 1;
        });
        if (_secondsRemaining <= 0) _engine.finishEarly();
      });
    }
  }

  void _advance() {
    _engine.prepareNext();
    if (_engine.state == GameSessionState.next) _scheduleTransition();
    if (widget.game.id == 'spot_the_red_flags') {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted && _scroll.hasClients) _scroll.jumpTo(0);
      });
    }
  }

  void _scheduleTransition() {
    if (_transitionScheduled) return;
    _transitionScheduled = true;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _transitionScheduled = false;
      if (mounted) _engine.continueFromNext();
      _challengeSeconds = 0;
    });
  }

  @override
  Widget build(BuildContext context) {
    if (_engine.state == GameSessionState.next) _scheduleTransition();
    return ListView(
      key: Key('learning-game-${widget.game.id}'),
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.section,
      ),
      children: [
        Row(
          children: [
            IconButton(
              tooltip: 'Exit game without penalty',
              onPressed: widget.onBack,
              icon: const Icon(Icons.close),
            ),
            const SizedBox(width: AppSpacing.xs),
            Expanded(
              child: Text(
                widget.game.title,
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
              ),
            ),
          ],
        ),
        if (_engine.state != GameSessionState.ready)
          Wrap(
            alignment: WrapAlignment.end,
            crossAxisAlignment: WrapCrossAlignment.center,
            spacing: AppSpacing.sm,
            runSpacing: AppSpacing.xs,
            children: [
              if (widget.game.id == 'phish_or_legit' && _rapidRound) ...[
                Icon(
                  Icons.timer_outlined,
                  color: _secondsRemaining <= 15
                      ? AppColors.caution
                      : AppColors.learning,
                  size: 20,
                ),
                Text(
                  '${_secondsRemaining}s',
                  key: const Key('game-timer'),
                  style: const TextStyle(fontWeight: FontWeight.w900),
                ),
              ],
              Text(
                _engine.availablePoints == 0
                    ? 'Ready to score'
                    : '${_engine.earnedPoints} / ${_engine.availablePoints} ${_countLabel(_engine.availablePoints, 'point')}',
                key: const Key('game-running-score'),
                style: const TextStyle(
                  color: AppColors.textSecondary,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
        const SizedBox(height: AppSpacing.sm),
        if (_engine.state != GameSessionState.ready &&
            _engine.state != GameSessionState.complete)
          Semantics(
            label:
                'Challenge ${_engine.currentIndex + 1} of ${_engine.sessionChallenges.length}',
            child: LinearProgressIndicator(
              value:
                  (_engine.currentIndex + 1) / _engine.sessionChallenges.length,
            ),
          ),
        const SizedBox(height: AppSpacing.lg),
        LearningStageTransition(
          stageKey:
              (_engine.currentChallenge?.kind == LearningGameKind.decision ||
                      _engine.currentChallenge?.kind ==
                          LearningGameKind.findClues) &&
                  (_engine.state == GameSessionState.answering ||
                      _engine.state == GameSessionState.evaluated)
              ? 'interaction:${_engine.currentChallenge?.id}'
              : '${_engine.state}:${_engine.currentChallenge?.id}',
          child: switch (_engine.state) {
            GameSessionState.ready => _ready(),
            GameSessionState.answering ||
            GameSessionState.evaluated => _challenge(),
            GameSessionState.explanation => _explanation(),
            GameSessionState.next => const _NextChallengeBeat(),
            GameSessionState.complete => _complete(),
          },
        ),
      ],
    );
  }

  Widget _ready() => Column(
    key: const Key('game-ready'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      _GameHero(game: widget.game),
      const SizedBox(height: AppSpacing.lg),
      if (widget.game.difficultyModes.length > 1) ...[
        Text(
          'Choose a mode',
          style: Theme.of(
            context,
          ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: AppSpacing.sm),
        SegmentedButton<LearningGameDifficulty>(
          segments: const [
            ButtonSegment(
              value: LearningGameDifficulty.beginner,
              label: Text('Beginner'),
              icon: Icon(Icons.lightbulb_outline),
            ),
            ButtonSegment(
              value: LearningGameDifficulty.advanced,
              label: Text('Advanced'),
              icon: Icon(Icons.search),
            ),
          ],
          selected: {_engine.difficulty},
          onSelectionChanged: (selection) =>
              setState(() => _engine.difficulty = selection.single),
        ),
        const SizedBox(height: AppSpacing.lg),
      ],
      if (widget.game.id == 'phish_or_legit') ...[
        Text(
          'Choose your pace',
          style: Theme.of(
            context,
          ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: AppSpacing.sm),
        SegmentedButton<bool>(
          key: const Key('phish-timing-mode'),
          segments: const [
            ButtonSegment(
              value: true,
              icon: Icon(Icons.timer_outlined),
              label: Text('Rapid · $_rapidRoundSeconds sec'),
            ),
            ButtonSegment(
              value: false,
              icon: Icon(Icons.self_improvement),
              label: Text('Learning · untimed'),
            ),
          ],
          selected: {_rapidRound},
          onSelectionChanged: (selection) =>
              setState(() => _rapidRound = selection.single),
        ),
        const SizedBox(height: AppSpacing.sm),
        Text(
          _rapidRound
              ? 'Fast correct calls earn speed stars. Accuracy points never decrease when time runs out.'
              : 'Take as long as you need. Accuracy feedback stays the same.',
          style: const TextStyle(color: AppColors.textSecondary),
        ),
        const SizedBox(height: AppSpacing.lg),
      ],
      FilledButton.icon(
        key: const Key('game-start'),
        onPressed: _startRound,
        icon: const Icon(Icons.play_arrow),
        label: Text(
          widget.game.id == 'phish_or_legit'
              ? _rapidRound
                    ? 'Start $_rapidRoundSeconds-second round'
                    : 'Start untimed round'
              : 'Start ${widget.game.minutes} round',
        ),
      ),
      const SizedBox(height: AppSpacing.sm),
      const Text(
        'Exit whenever you want. There is no penalty.',
        textAlign: TextAlign.center,
        style: TextStyle(color: AppColors.textMuted),
      ),
    ],
  );

  Widget _challenge() {
    final challenge = _engine.currentChallenge!;
    final evaluated = _engine.state == GameSessionState.evaluated;
    if (challenge.kind == LearningGameKind.decision) {
      return Column(
        key: Key('game-challenge-${challenge.id}'),
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (decisionStoryPlans.containsKey(challenge.id) ||
              ensembleScripts.containsKey(challenge.id))
            DetailedDecisionStory(
              key: ValueKey(challenge.id),
              challenge: challenge,
              useApprovedBankScene: challenge.id == 'wwyd_bank',
              useEnsembleScene: ensembleScripts.containsKey(challenge.id),
              evaluated: evaluated,
              onOutcome: _submitDecisionOutcome,
              onContinue: _engine.showExplanation,
            )
          else
            BranchingDecisionStory(
              key: ValueKey(challenge.id),
              challenge: challenge,
              evaluated: evaluated,
              onOutcome: _submitDecisionOutcome,
              onContinue: _engine.showExplanation,
            ),
        ],
      );
    }
    return Column(
      key: Key('game-challenge-${challenge.id}'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          challenge.title,
          style: Theme.of(
            context,
          ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(
          challenge.kind == LearningGameKind.findClues
              ? 'Click on the warning signs, or choose that there are none.'
              : challenge.prompt,
          style: const TextStyle(color: AppColors.textSecondary, fontSize: 17),
        ),
        const SizedBox(height: AppSpacing.md),
        _GameSurface(
          challenge: challenge,
          selected: _engine.selectedOptionIds,
          evaluated: evaluated,
          onSelect: _select,
        ),
        const SizedBox(height: AppSpacing.md),
        if (challenge.kind != LearningGameKind.findClues)
          _GameOptions(
            challenge: challenge,
            selected: _engine.selectedOptionIds,
            evaluated: evaluated,
            onSelect: _select,
          ),
        if (challenge.kind == LearningGameKind.findClues && !evaluated) ...[
          const SizedBox(height: AppSpacing.md),
          FilledButton.icon(
            key: const Key('game-submit-clues'),
            onPressed: _engine.selectedOptionIds.isEmpty ? null : _submit,
            icon: const Icon(Icons.flag_outlined),
            label: const Text('Check my clues'),
          ),
        ],
        if (evaluated &&
            (challenge.kind == LearningGameKind.findClues ||
                challenge.kind == LearningGameKind.urlPart)) ...[
          Text(
            _engine.feedback!.message,
            key: const Key('game-immediate-feedback'),
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: AppSpacing.md),
          if (challenge.kind == LearningGameKind.urlPart) ...[
            Text(_engine.feedback!.explanation),
            const SizedBox(height: AppSpacing.md),
          ],
          Text(_engine.feedback!.safeHabit),
          const SizedBox(height: AppSpacing.md),
          FilledButton.icon(
            key: const Key('game-next'),
            onPressed: _advance,
            icon: const Icon(Icons.arrow_forward),
            label: Text(
              _engine.currentIndex == _engine.sessionChallenges.length - 1
                  ? 'Finish round'
                  : 'Next example',
            ),
          ),
        ],
        if (evaluated &&
            challenge.kind != LearningGameKind.findClues &&
            challenge.kind != LearningGameKind.urlPart)
          LearningReveal(
            visible: true,
            child: Padding(
              padding: const EdgeInsets.only(top: AppSpacing.md),
              child: _ImmediateFeedback(
                feedback: _engine.feedback!,
                onExplain: _engine.showExplanation,
              ),
            ),
          ),
      ],
    );
  }

  Widget _explanation() {
    final challenge = _engine.currentChallenge!;
    final feedback = _engine.feedback!;
    return Column(
      key: Key('game-explanation-${challenge.id}'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (challenge.kind != LearningGameKind.decision) ...[
          _ConsequenceScene(challenge: challenge, feedback: feedback),
          const SizedBox(height: AppSpacing.md),
        ],
        Container(
          padding: const EdgeInsets.all(AppSpacing.lg),
          decoration: BoxDecoration(
            color: AppColors.surfaceRaised,
            borderRadius: BorderRadius.circular(AppRadii.card),
            border: Border.all(color: AppColors.subtleBorder),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                challenge.kind == LearningGameKind.decision
                    ? 'Path review'
                    : 'Why',
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(feedback.explanation),
              const SizedBox(height: AppSpacing.md),
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(
                    Icons.shield_outlined,
                    color: AppColors.protective,
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  Expanded(
                    child: Text(
                      feedback.safeHabit,
                      style: const TextStyle(
                        color: AppColors.protective,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                ],
              ),
              // Spot scenes introduce this context before asking for an answer.
              if (challenge.kind != LearningGameKind.findClues &&
                  challenge.technicalDetail != null) ...[
                const SizedBox(height: AppSpacing.md),
                ExpansionTile(
                  tilePadding: EdgeInsets.zero,
                  title: const Text('Optional technical detail'),
                  children: [Text(challenge.technicalDetail!)],
                ),
              ],
            ],
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        FilledButton.icon(
          key: const Key('game-next'),
          onPressed: _advance,
          icon: Icon(
            _engine.currentIndex == _engine.sessionChallenges.length - 1
                ? Icons.flag_outlined
                : Icons.arrow_forward,
          ),
          label: Text(
            _engine.currentIndex == _engine.sessionChallenges.length - 1
                ? 'Finish round'
                : 'Next challenge',
          ),
        ),
      ],
    );
  }

  Widget _complete() => Column(
    key: const Key('game-complete'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Container(
        padding: const EdgeInsets.all(AppSpacing.xl),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            colors: [
              AppColors.protective.withValues(alpha: 0.24),
              AppColors.learning.withValues(alpha: 0.16),
              AppColors.surfaceRaised,
            ],
          ),
          borderRadius: BorderRadius.circular(AppRadii.hero),
          border: Border.all(color: AppColors.protective),
        ),
        child: Column(
          children: [
            const Icon(
              Icons.emoji_events_outlined,
              color: AppColors.protective,
              size: 54,
            ),
            const SizedBox(height: AppSpacing.sm),
            if (widget.game.id == 'phish_or_legit' && _rapidRound) ...[
              Text(
                '$_speedStars speed stars',
                key: const Key('game-speed-stars'),
                style: const TextStyle(
                  color: AppColors.caution,
                  fontSize: 18,
                  fontWeight: FontWeight.w900,
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
            ],
            Text(
              'Round complete',
              style: Theme.of(
                context,
              ).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              '${_engine.earnedPoints} of ${_engine.availablePoints} ${_countLabel(_engine.availablePoints, 'point')} earned',
              style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: AppSpacing.sm),
            const Text(
              'This score describes this round, not your intelligence or overall cybersecurity ability.',
              textAlign: TextAlign.center,
              style: TextStyle(color: AppColors.textSecondary),
            ),
            const SizedBox(height: AppSpacing.md),
            Text(
              widget.controller.signedIn
                  ? 'Your server-validated best results determine XP. Repeating one easy challenge cannot farm it.'
                  : 'This round stays on this device for this session only.',
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppColors.caution),
            ),
          ],
        ),
      ),
      const SizedBox(height: AppSpacing.lg),
      FilledButton.icon(
        key: const Key('game-replay'),
        onPressed: () {
          _engine.replayNumber += 1;
          _startRound();
        },
        icon: const Icon(Icons.replay),
        label: const Text('Play another round'),
      ),
      const SizedBox(height: AppSpacing.sm),
      OutlinedButton.icon(
        onPressed: widget.onBack,
        icon: const Icon(Icons.grid_view_outlined),
        label: const Text('Back to Games'),
      ),
    ],
  );
}

class _GameHero extends StatelessWidget {
  const _GameHero({required this.game});

  final LearningGameDefinition game;

  @override
  Widget build(BuildContext context) {
    final visual = _visualFor(game.id);
    return Container(
      padding: const EdgeInsets.all(AppSpacing.xl),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [
            visual.color.withValues(alpha: 0.24),
            AppColors.surfaceRaised,
          ],
        ),
        borderRadius: BorderRadius.circular(AppRadii.hero),
        border: Border.all(color: visual.color.withValues(alpha: 0.7)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(visual.icon, color: visual.color, size: 46),
          const SizedBox(height: AppSpacing.sm),
          Text(
            game.title,
            style: Theme.of(
              context,
            ).textTheme.displaySmall?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            game.summary,
            style: const TextStyle(
              color: AppColors.textSecondary,
              fontSize: 17,
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          Text(game.instructions),
        ],
      ),
    );
  }
}

class _GameLaunchCard extends StatelessWidget {
  const _GameLaunchCard({
    required this.game,
    required this.completed,
    required this.onOpen,
  });

  final LearningGameDefinition game;
  final bool completed;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) {
    final visual = _visualFor(game.id);
    return Semantics(
      button: true,
      label: '${game.title}. ${game.summary}. ${game.minutes}.',
      child: Card(
        margin: EdgeInsets.zero,
        color: visual.color.withValues(alpha: 0.08),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadii.card),
          side: BorderSide(color: visual.color.withValues(alpha: 0.6)),
        ),
        child: InkWell(
          key: Key('game-card-${game.id}'),
          borderRadius: BorderRadius.circular(AppRadii.card),
          onTap: onOpen,
          child: Padding(
            padding: const EdgeInsets.all(AppSpacing.lg),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(AppSpacing.sm),
                      decoration: BoxDecoration(
                        color: visual.color.withValues(alpha: 0.18),
                        borderRadius: BorderRadius.circular(AppRadii.control),
                      ),
                      child: Icon(visual.icon, color: visual.color),
                    ),
                    const Spacer(),
                    if (completed)
                      const Icon(
                        Icons.check_circle,
                        color: AppColors.protective,
                      ),
                  ],
                ),
                const SizedBox(height: AppSpacing.md),
                _GameIdentityPreview(gameId: game.id, color: visual.color),
                const SizedBox(height: AppSpacing.md),
                Text(
                  game.title,
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  game.summary,
                  maxLines: 3,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(color: AppColors.textSecondary),
                ),
                const SizedBox(height: AppSpacing.lg),
                const SizedBox(height: AppSpacing.sm),
                Row(
                  children: [
                    Text(
                      game.minutes,
                      style: TextStyle(
                        color: visual.color,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const Spacer(),
                    const Icon(Icons.arrow_forward, size: 20),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _GameIdentityPreview extends StatelessWidget {
  const _GameIdentityPreview({required this.gameId, required this.color});

  final String gameId;
  final Color color;

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: Container(
      height: 78,
      padding: const EdgeInsets.all(AppSpacing.sm),
      decoration: BoxDecoration(
        color: AppColors.surfaceInset,
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(color: AppColors.subtleBorder),
      ),
      child: FittedBox(
        fit: BoxFit.scaleDown,
        alignment: Alignment.centerLeft,
        child: SizedBox(
          width: 260,
          height: 58,
          child: MediaQuery(
            data: MediaQuery.of(
              context,
            ).copyWith(textScaler: TextScaler.noScaling),
            child: switch (gameId) {
              'phish_or_legit' => Row(
                children: [
                  Expanded(
                    child: Container(
                      padding: const EdgeInsets.all(AppSpacing.sm),
                      decoration: BoxDecoration(
                        color: AppColors.surfaceRaised,
                        borderRadius: BorderRadius.circular(AppRadii.control),
                      ),
                      child: const Row(
                        children: [
                          Icon(Icons.sms_outlined, color: AppColors.learning),
                          SizedBox(width: AppSpacing.xs),
                          Expanded(
                            child: Divider(color: AppColors.strongBorder),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  Icon(Icons.timer_outlined, color: color, size: 32),
                ],
              ),
              'spot_the_red_flags' => Stack(
                children: [
                  Positioned.fill(
                    child: Container(
                      decoration: BoxDecoration(
                        color: AppColors.surfaceRaised,
                        borderRadius: BorderRadius.circular(AppRadii.control),
                      ),
                      child: const Column(
                        mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                        children: [
                          Divider(indent: 18, endIndent: 18),
                          Divider(indent: 30, endIndent: 34),
                          Divider(indent: 18, endIndent: 58),
                        ],
                      ),
                    ),
                  ),
                  const Positioned(
                    left: 28,
                    top: 12,
                    child: Icon(Icons.adjust, color: AppColors.destructive),
                  ),
                  const Positioned(
                    right: 42,
                    bottom: 9,
                    child: Icon(Icons.ads_click, color: AppColors.caution),
                  ),
                ],
              ),
              'url_detective' => Row(
                children: [
                  _UrlPreviewChunk(label: 'login', color: AppColors.textMuted),
                  const Text('.'),
                  _UrlPreviewChunk(label: 'example', color: color),
                  const Text('.'),
                  _UrlPreviewChunk(label: 'org', color: AppColors.caution),
                  const Spacer(),
                  Icon(Icons.search, color: color),
                ],
              ),
              _ => Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(
                    Icons.person_outline,
                    color: AppColors.textSecondary,
                  ),
                  const SizedBox(width: AppSpacing.xs),
                  Icon(Icons.alt_route, color: color, size: 38),
                  const SizedBox(width: AppSpacing.xs),
                  const Icon(
                    Icons.shield_outlined,
                    color: AppColors.protective,
                  ),
                ],
              ),
            },
          ),
        ),
      ),
    ),
  );
}

class _UrlPreviewChunk extends StatelessWidget {
  const _UrlPreviewChunk({required this.label, required this.color});

  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 6),
    decoration: BoxDecoration(
      color: color.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(5),
    ),
    child: Text(
      label,
      style: TextStyle(color: color, fontSize: 11, fontWeight: FontWeight.w800),
    ),
  );
}

class _QuickPlayCard extends StatelessWidget {
  const _QuickPlayCard({required this.onPressed});

  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => LearningAttentionSurface(
    active: true,
    color: AppColors.caution,
    child: LayoutBuilder(
      builder: (context, constraints) {
        final copy = const Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.bolt, color: AppColors.caution, size: 34),
            SizedBox(width: AppSpacing.md),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'QUICK PLAY',
                    style: TextStyle(
                      color: AppColors.caution,
                      fontWeight: FontWeight.w900,
                      letterSpacing: 1.1,
                    ),
                  ),
                  Text('Make one fast call, then keep going if you want.'),
                ],
              ),
            ),
          ],
        );
        if (constraints.maxWidth < 430) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              copy,
              const SizedBox(height: AppSpacing.md),
              FilledButton.tonal(
                onPressed: onPressed,
                child: const Text('Play'),
              ),
            ],
          );
        }
        return Row(
          children: [
            Expanded(child: copy),
            const SizedBox(width: AppSpacing.md),
            FilledButton.tonal(onPressed: onPressed, child: const Text('Play')),
          ],
        );
      },
    ),
  );
}

class _GameSurface extends StatelessWidget {
  const _GameSurface({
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
    if (challenge.kind == LearningGameKind.findClues) {
      return SpotRedFlagScene(
        challenge: challenge,
        selected: selected,
        evaluated: evaluated,
        onSelect: onSelect,
      );
    }
    final visual = _surfaceVisual(challenge.surface);
    return AnimatedContainer(
      duration: AppMotion.duration(context, AppMotion.standard),
      padding: const EdgeInsets.all(AppSpacing.lg),
      decoration: BoxDecoration(
        color: evaluated
            ? visual.color.withValues(alpha: 0.11)
            : AppColors.surfaceRaised,
        borderRadius: BorderRadius.circular(AppRadii.card),
        border: Border.all(
          color: evaluated ? visual.color : AppColors.strongBorder,
          width: evaluated ? 2 : 1,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(visual.icon, color: visual.color),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: Text(
                  challenge.kind == LearningGameKind.urlPart
                      ? 'Link puzzle'
                      : visual.label,
                  style: TextStyle(
                    color: visual.color,
                    fontWeight: FontWeight.w900,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.md),
          for (final (index, line) in challenge.surfaceLines.indexed) ...[
            Semantics(
              container: true,
              label: line,
              child: ExcludeSemantics(
                child: challenge.kind == LearningGameKind.urlPart
                    ? _UrlClueLine(
                        key: Key('url-clue-${challenge.id}-$index'),
                        line: line,
                        answer: evaluated
                            ? challenge.options
                                  .firstWhere(
                                    (option) => challenge.correctOptionIds
                                        .contains(option.id),
                                  )
                                  .label
                            : null,
                      )
                    : SelectableText(
                        line,
                        style: TextStyle(
                          fontFamily:
                              challenge.surface == LearningGameSurface.url
                              ? 'monospace'
                              : null,
                          color: AppColors.textPrimary,
                          fontSize: challenge.surface == LearningGameSurface.url
                              ? 17
                              : 16,
                          fontWeight: FontWeight.w600,
                          height: 1.45,
                        ),
                      ),
              ),
            ),
            const SizedBox(height: AppSpacing.xs),
          ],
          if (challenge.kind == LearningGameKind.urlPart && evaluated) ...[
            const SizedBox(height: AppSpacing.sm),
            Row(
              children: [
                const Icon(Icons.search, color: AppColors.protective, size: 20),
                const SizedBox(width: AppSpacing.xs),
                Expanded(
                  child: Text(
                    'Answer: ${challenge.options.firstWhere((option) => challenge.correctOptionIds.contains(option.id)).label}',
                    key: const Key('url-answer-revealed'),
                    style: const TextStyle(
                      color: AppColors.protective,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ],
            ),
          ],
          if (challenge.kind == LearningGameKind.findClues) ...[
            const SizedBox(height: AppSpacing.sm),
            const Divider(),
            const SizedBox(height: AppSpacing.xs),
            const Text(
              'Tap the exact parts you want to flag:',
              style: TextStyle(
                color: AppColors.textSecondary,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: AppSpacing.sm),
            Wrap(
              spacing: AppSpacing.sm,
              runSpacing: AppSpacing.sm,
              children: [
                for (final option in challenge.options)
                  _GameOptionButton(
                    option: option,
                    selected: selected.contains(option.id),
                    correct: challenge.correctOptionIds.contains(option.id),
                    evaluated: evaluated,
                    compact: true,
                    onPressed: () => onSelect(option.id),
                  ),
              ],
            ),
          ],
        ],
      ),
    );
  }
}

class _UrlClueLine extends StatelessWidget {
  const _UrlClueLine({super.key, required this.line, required this.answer});

  final String line;
  final String? answer;

  @override
  Widget build(BuildContext context) {
    final start = answer == null ? -1 : line.indexOf(answer!);
    return SelectableText.rich(
      TextSpan(
        children: start < 0
            ? [TextSpan(text: line)]
            : [
                TextSpan(text: line.substring(0, start)),
                TextSpan(
                  text: answer,
                  style: TextStyle(
                    color: AppColors.protective,
                    backgroundColor: AppColors.protective.withValues(
                      alpha: 0.16,
                    ),
                    fontWeight: FontWeight.w900,
                    decoration: TextDecoration.underline,
                    decorationColor: AppColors.protective,
                    decorationThickness: 2,
                  ),
                ),
                TextSpan(text: line.substring(start + answer!.length)),
              ],
      ),
      style: const TextStyle(
        fontFamily: 'monospace',
        color: AppColors.textPrimary,
        fontSize: 19,
        fontWeight: FontWeight.w600,
        height: 1.6,
      ),
    );
  }
}

class _GameOptions extends StatelessWidget {
  const _GameOptions({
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
    final grid = challenge.kind == LearningGameKind.classify;
    final children = [
      for (final option in challenge.options)
        _GameOptionButton(
          option: option,
          selected: selected.contains(option.id),
          correct: challenge.correctOptionIds.contains(option.id),
          evaluated: evaluated,
          compact: challenge.kind == LearningGameKind.urlPart,
          onPressed: () => onSelect(option.id),
        ),
    ];
    if (grid) {
      return LayoutBuilder(
        builder: (context, constraints) => constraints.maxWidth < 620
            ? Column(
                children: [
                  for (final child in children) ...[
                    SizedBox(width: double.infinity, child: child),
                    const SizedBox(height: AppSpacing.sm),
                  ],
                ],
              )
            : Row(
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  for (final child in children) ...[
                    Expanded(child: child),
                    if (child != children.last)
                      const SizedBox(width: AppSpacing.sm),
                  ],
                ],
              ),
      );
    }
    return Wrap(
      spacing: AppSpacing.sm,
      runSpacing: AppSpacing.sm,
      children: children,
    );
  }
}

class _GameOptionButton extends StatelessWidget {
  const _GameOptionButton({
    required this.option,
    required this.selected,
    required this.correct,
    required this.evaluated,
    required this.compact,
    required this.onPressed,
  });

  final LearningGameOption option;
  final bool selected;
  final bool correct;
  final bool evaluated;
  final bool compact;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    final suspiciousAnswer =
        option.id == 'phish' ||
        option.id == 'suspicious' ||
        option.id.contains('risk') ||
        option.id.contains('unsafe');
    final correctColor = suspiciousAnswer
        ? AppColors.destructive
        : AppColors.protective;
    final color = evaluated
        ? correct
              ? correctColor
              : selected
              ? AppColors.destructive
              : AppColors.strongBorder
        : selected
        ? AppColors.learning
        : AppColors.strongBorder;
    return Semantics(
      button: true,
      selected: selected,
      label: option.label,
      hint: evaluated ? option.detail : 'Select this answer',
      child: AnimatedContainer(
        duration: AppMotion.duration(context, AppMotion.fast),
        constraints: const BoxConstraints(minHeight: 52, minWidth: 96),
        decoration: BoxDecoration(
          color: color.withValues(
            alpha: selected || (evaluated && correct) ? 0.18 : 0.05,
          ),
          borderRadius: BorderRadius.circular(AppRadii.control),
          border: Border.all(color: color, width: selected ? 2 : 1),
        ),
        child: InkWell(
          key: Key('game-option-${option.id}'),
          onTap: evaluated ? null : onPressed,
          borderRadius: BorderRadius.circular(AppRadii.control),
          child: Padding(
            padding: EdgeInsets.symmetric(
              horizontal: compact ? AppSpacing.md : AppSpacing.lg,
              vertical: AppSpacing.md,
            ),
            child: Row(
              mainAxisSize: compact ? MainAxisSize.min : MainAxisSize.max,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                if (evaluated && correct) ...[
                  Icon(Icons.check_circle, color: correctColor, size: 20),
                  const SizedBox(width: AppSpacing.xs),
                ] else if (selected) ...[
                  Icon(Icons.touch_app, color: color, size: 20),
                  const SizedBox(width: AppSpacing.xs),
                ],
                Flexible(
                  child: Text(
                    option.label,
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: color == AppColors.strongBorder
                          ? AppColors.textPrimary
                          : color,
                      fontWeight: FontWeight.w900,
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

class _ImmediateFeedback extends StatelessWidget {
  const _ImmediateFeedback({required this.feedback, required this.onExplain});

  final GameFeedback feedback;
  final VoidCallback onExplain;

  @override
  Widget build(BuildContext context) {
    final color = feedback.correct ? AppColors.protective : AppColors.caution;
    return Semantics(
      liveRegion: true,
      child: LearningAttentionSurface(
        active: true,
        color: color,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(
                  feedback.correct
                      ? Icons.check_circle_outline
                      : Icons.lightbulb_outline,
                  color: color,
                  size: 30,
                ),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Text(
                    feedback.message,
                    key: const Key('game-immediate-feedback'),
                    style: TextStyle(
                      color: color,
                      fontSize: 20,
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.md),
            FilledButton.tonalIcon(
              key: const Key('game-see-why'),
              onPressed: onExplain,
              icon: const Icon(Icons.auto_awesome_outlined),
              label: const Text('See why'),
            ),
          ],
        ),
      ),
    );
  }
}

class _ConsequenceScene extends StatelessWidget {
  const _ConsequenceScene({required this.challenge, required this.feedback});

  final LearningGameChallenge challenge;
  final GameFeedback feedback;

  @override
  Widget build(BuildContext context) {
    final protective = feedback.correct;
    final color = protective ? AppColors.protective : AppColors.caution;
    final icon = switch (challenge.kind) {
      LearningGameKind.classify => Icons.manage_search,
      LearningGameKind.findClues => Icons.flag_outlined,
      LearningGameKind.urlPart => Icons.travel_explore,
      LearningGameKind.decision =>
        protective ? Icons.alt_route : Icons.warning_amber_rounded,
    };
    return Container(
      key: const Key('game-consequence-scene'),
      padding: const EdgeInsets.all(AppSpacing.xl),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [color.withValues(alpha: 0.24), AppColors.surfaceInset],
        ),
        borderRadius: BorderRadius.circular(AppRadii.hero),
        border: Border.all(color: color),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const _ConsequenceNode(
                icon: Icons.mark_email_unread_outlined,
                label: 'Clue',
                color: AppColors.caution,
              ),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: AppSpacing.sm),
                child: Icon(Icons.arrow_forward, color: color),
              ),
              _ConsequenceNode(
                icon: icon,
                label: protective ? 'Safer response' : 'Review the risk',
                color: color,
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            challenge.kind == LearningGameKind.decision
                ? protective
                      ? 'You changed the path'
                      : 'This path keeps the risk close'
                : protective
                ? 'Your call matches the evidence'
                : 'A different clue changes the call',
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
              color: color,
              fontWeight: FontWeight.w900,
            ),
          ),
          const SizedBox(height: AppSpacing.xs),
          Text(
            feedback.message,
            textAlign: TextAlign.center,
            style: const TextStyle(color: AppColors.textSecondary),
          ),
        ],
      ),
    );
  }
}

class _ConsequenceNode extends StatelessWidget {
  const _ConsequenceNode({
    required this.icon,
    required this.label,
    required this.color,
  });

  final IconData icon;
  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) => Container(
    constraints: const BoxConstraints(minWidth: 104, minHeight: 84),
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: color.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: color),
    ),
    child: Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, color: color, size: 30),
        const SizedBox(height: AppSpacing.xs),
        Text(
          label,
          textAlign: TextAlign.center,
          style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w800),
        ),
      ],
    ),
  );
}

String _countLabel(int count, String singular) =>
    count == 1 ? singular : '${singular}s';

class _NextChallengeBeat extends StatelessWidget {
  const _NextChallengeBeat();

  @override
  Widget build(BuildContext context) => const Center(
    child: Padding(
      padding: EdgeInsets.all(AppSpacing.xl),
      child: Column(
        children: [
          Icon(Icons.arrow_forward, color: AppColors.learning, size: 48),
          SizedBox(height: AppSpacing.sm),
          Text(
            'Next challenge',
            style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900),
          ),
        ],
      ),
    ),
  );
}

({IconData icon, Color color}) _visualFor(String gameId) => switch (gameId) {
  'phish_or_legit' => (
    icon: Icons.mark_email_unread_outlined,
    color: AppColors.learning,
  ),
  'spot_the_red_flags' => (icon: Icons.ads_click, color: AppColors.destructive),
  'url_detective' => (icon: Icons.travel_explore, color: AppColors.action),
  _ => (icon: Icons.alt_route, color: AppColors.protective),
};

({IconData icon, Color color, String label}) _surfaceVisual(
  LearningGameSurface surface,
) => switch (surface) {
  LearningGameSurface.sms => (
    icon: Icons.sms_outlined,
    color: AppColors.learning,
    label: 'SYNTHETIC TEXT',
  ),
  LearningGameSurface.email => (
    icon: Icons.email_outlined,
    color: AppColors.action,
    label: 'SYNTHETIC EMAIL',
  ),
  LearningGameSurface.url => (
    icon: Icons.link,
    color: AppColors.action,
    label: 'INERT URL',
  ),
  LearningGameSurface.qr => (
    icon: Icons.qr_code_2,
    color: AppColors.caution,
    label: 'SYNTHETIC QR SCENE',
  ),
  LearningGameSurface.screenshot => (
    icon: Icons.photo_size_select_large_outlined,
    color: AppColors.learning,
    label: 'MESSAGE CARD',
  ),
  LearningGameSurface.scenario => (
    icon: Icons.theater_comedy_outlined,
    color: AppColors.protective,
    label: 'DECISION SCENE',
  ),
};
