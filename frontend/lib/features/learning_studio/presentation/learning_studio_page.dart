import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'anchor_lesson_player.dart';
import 'case_lesson_player.dart';
import 'case_plans.dart';
import 'case_studio.dart';
import 'closure/closure_lesson_player.dart';
import 'closure/lesson_plans.dart';
import 'learning_game_pages.dart';
import 'learning_motion.dart';
import 'prototype_lesson_player.dart';
import 'standard_lesson_player.dart';

class LearningStudioPage extends StatefulWidget {
  const LearningStudioPage({
    required this.controller,
    required this.initialLocation,
    required this.onNavigate,
    this.byteLessonsEnabled = const bool.fromEnvironment('ENABLE_BYTE_LESSONS'),
    super.key,
  });

  final bool byteLessonsEnabled;
  final LearningStudioController controller;
  final String initialLocation;
  final ValueChanged<String> onNavigate;

  @override
  State<LearningStudioPage> createState() => _LearningStudioPageState();
}

class _LearningStudioPageState extends State<LearningStudioPage> {
  String? _quickChallengeAnswer;

  @override
  void initState() {
    super.initState();
    widget.controller.addListener(_changed);
    _scheduleLoadAndVisit();
  }

  @override
  void didUpdateWidget(covariant LearningStudioPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.controller != widget.controller) {
      oldWidget.controller.removeListener(_changed);
      widget.controller.addListener(_changed);
    }
    _scheduleLoadAndVisit();
  }

  void _scheduleLoadAndVisit() {
    final controller = widget.controller;
    // Home and other retained routes also listen to this controller. Loading
    // or marking a visit during this page's build would dirty those siblings.
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      if (!mounted || widget.controller != controller) return;
      await controller.load();
      if (mounted && widget.controller == controller) _visitCurrentLesson();
    });
  }

  @override
  void dispose() {
    widget.controller.removeListener(_changed);
    super.dispose();
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  void _visitCurrentLesson() {
    final lessonId = _identifierAfter('/learn/lesson/');
    final lesson = widget.controller.catalog?.lesson(lessonId ?? '');
    if (lesson != null) widget.controller.visit(lesson);
  }

  String? _identifierAfter(String prefix) {
    final location = widget.initialLocation.split('?').first;
    return location.startsWith(prefix)
        ? location.substring(prefix.length)
        : null;
  }

  bool get _useByte => switch (_queryValue('mode')) {
    'case' => true,
    'classic' => false,
    _ => widget.byteLessonsEnabled,
  };

  // Ordinary links stay clean in the Byte build. A direct case link still
  // works in a development build with the feature switched off.
  void _navigateWithByte(String route) {
    if (!widget.byteLessonsEnabled &&
        (route == '/learn' ||
            casePlans.keys.any((id) => route == '/learn/lesson/$id'))) {
      widget.onNavigate('$route?mode=case');
      return;
    }
    widget.onNavigate(route);
  }

  String? _queryValue(String key) {
    final queryIndex = widget.initialLocation.indexOf('?');
    if (queryIndex < 0) return null;
    return Uri.splitQueryString(
      widget.initialLocation.substring(queryIndex + 1),
    )[key];
  }

  @override
  Widget build(BuildContext context) {
    if (widget.controller.loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (widget.controller.errorMessage case final message?) {
      return _CenteredState(
        icon: Icons.cloud_off_outlined,
        title: 'Learning Studio could not open',
        message: message,
        action: FilledButton(
          onPressed: widget.controller.retry,
          child: const Text('Try again'),
        ),
      );
    }
    final catalog = widget.controller.catalog;
    if (catalog == null) return const SizedBox.shrink();
    final location = widget.initialLocation.split('?').first;
    final lessonId = _identifierAfter('/learn/lesson/');
    final pathId = _identifierAfter('/learn/path/');
    final gameId = _identifierAfter('/learn/games/');
    if (_useByte && (location == '/learn' ||
        (pathId != null && catalog.path(pathId) != null))) {
      return CaseStudio(
        key: ValueKey((widget.controller, widget.controller.signedIn, pathId)),
        catalog: catalog,
        initialChapter: pathId,
        controller: widget.controller,
        onNavigate: _navigateWithByte,
      );
    }
    final content = switch ((location, lessonId, pathId, gameId)) {
      (_, final id?, _, _) => _lesson(catalog, id),
      (_, _, final id?, _) => _path(catalog, id),
      (_, _, _, final id?) => _game(id),
      ('/learn/games', _, _, _) => _games(),
      _ => _home(catalog),
    };
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: AppLayout.contentMaxWidth),
        child: content,
      ),
    );
  }

  Widget _home(LearningCatalog catalog) {
    final continueLesson = widget.controller.continueLesson();
    final recommendation = widget.controller.recommendation();
    return ListView(
      key: const Key('learning-studio-home'),
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.section,
      ),
      children: [
        _Hero(
          offline: widget.controller.offline,
          signedIn: widget.controller.signedIn,
        ),
        const SizedBox(height: AppSpacing.lg),
        _QuickChallenge(
          selectedAnswer: _quickChallengeAnswer,
          onAnswer: (value) => setState(() => _quickChallengeAnswer = value),
          onOpenLesson: () =>
              widget.onNavigate('/learn/lesson/social_engineering_basics'),
        ),
        const SizedBox(height: AppSpacing.md),
        _FeaturePanel(
          icon: Icons.bolt,
          eyebrow: 'GAME BREAK · ABOUT 3 MINUTES',
          title: 'Make one fast call',
          summary:
              'A message arrives. Can you spot the clues before time runs out?',
          actionLabel: 'Quick play',
          onPressed: () => widget.onNavigate('/learn/games/phish_or_legit'),
        ),
        const SizedBox(height: AppSpacing.section),
        const _SectionHeading(
          title: 'Continue Learning',
          subtitle: 'Pick up an unfinished lesson without losing your place.',
        ),
        const SizedBox(height: AppSpacing.sm),
        if (continueLesson == null)
          const _EmptyLearningPanel(
            message:
                'Start a lesson below. You can pick up where you left off.',
          )
        else
          _FeaturePanel(
            icon: Icons.play_circle_outline,
            eyebrow: 'IN PROGRESS',
            title: continueLesson.title,
            summary: continueLesson.summary,
            actionLabel: 'Continue lesson',
            onPressed: () =>
                widget.onNavigate('/learn/lesson/${continueLesson.lessonId}'),
          ),
        if (recommendation != null) ...[
          const SizedBox(height: AppSpacing.lg),
          const _SectionHeading(
            title: 'Recommended for You',
            subtitle: 'Build on what you have learned so far.',
          ),
          const SizedBox(height: AppSpacing.sm),
          _FeaturePanel(
            icon: Icons.auto_awesome_outlined,
            eyebrow: 'YOUR NEXT STEP',
            title: recommendation.title,
            summary: recommendation.summary,
            actionLabel:
                'Start ${recommendation.estimatedMinutes}-minute lesson',
            onPressed: () =>
                widget.onNavigate('/learn/lesson/${recommendation.lessonId}'),
          ),
        ],
        const SizedBox(height: AppSpacing.section),
        const _SectionHeading(
          title: 'Choose a learning path',
          subtitle: 'Move from calm safety habits to deeper technical ideas.',
        ),
        const SizedBox(height: AppSpacing.md),
        _ResponsiveGrid(
          children: [
            for (final path in [
              ...catalog.paths,
            ]..sort((a, b) => a.order - b.order))
              _PathCard(
                path: path,
                lessonCount: path.lessonIds.length,
                onOpen: () => widget.onNavigate('/learn/path/${path.wireId}'),
              ),
          ],
        ),
        const SizedBox(height: AppSpacing.section),
        const _SectionHeading(
          title: 'Practice and explore',
          subtitle: 'Review what you know or preview what comes next.',
        ),
        const SizedBox(height: AppSpacing.md),
        _ResponsiveGrid(
          children: [
            _SmallFeatureCard(
              icon: Icons.sports_esports_outlined,
              color: AppColors.learning,
              title: 'Games',
              summary:
                  'Find hidden clues. Beat the clock. Choose what happens next.',
              action: 'Play games',
              onTap: () => widget.onNavigate('/learn/games'),
            ),
            _SmallFeatureCard(
              icon: Icons.history_edu_outlined,
              color: AppColors.caution,
              title: 'History Lab',
              summary:
                  'Watch how one unexpected attachment became a worldwide event.',
              action: 'Open History Lab',
              onTap: () => widget.onNavigate('/learn/history'),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.section),
        _SkillsPanel(
          catalog: catalog,
          completed: widget.controller.completedLessonIds,
          totalXp:
              widget.controller.serverProgress?.totalXp ??
              widget.controller.completedLessonIds.length * 20,
          signedIn: widget.controller.signedIn,
        ),
        const SizedBox(height: AppSpacing.section),
        const _SectionHeading(
          title: 'Recently Learned',
          subtitle:
              'Completed lessons from this session or your signed-in account.',
        ),
        const SizedBox(height: AppSpacing.sm),
        if (widget.controller.completedLessonIds.isEmpty)
          const _EmptyLearningPanel(
            message: 'Finish a lesson to start your collection.',
          )
        else
          for (final lessonId
              in widget.controller.completedLessonIds.toList().reversed.take(3))
            if (catalog.lesson(lessonId) case final lesson?)
              _LessonRow(
                lesson: lesson,
                completed: true,
                onOpen: () =>
                    widget.onNavigate('/learn/lesson/${lesson.lessonId}'),
              ),
        if (widget.controller.progressMessage case final message?) ...[
          const SizedBox(height: AppSpacing.md),
          _StatusMessage(message: message),
        ],
      ],
    );
  }

  Widget _path(LearningCatalog catalog, String pathId) {
    final path = catalog.path(pathId);
    if (path == null) return _notFound('learning path');
    return ListView(
      key: Key('learning-path-${path.wireId}'),
      padding: const EdgeInsets.all(AppSpacing.lg),
      children: [
        _BackButton(onPressed: () => widget.onNavigate('/learn')),
        const SizedBox(height: AppSpacing.md),
        Text(
          path.title,
          style: Theme.of(
            context,
          ).textTheme.displaySmall?.copyWith(fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: AppSpacing.sm),
        Text(path.summary, style: const TextStyle(color: AppColors.textMuted)),
        const SizedBox(height: AppSpacing.lg),
        for (final lessonId in path.lessonIds) ...[
          if (catalog.lesson(lessonId) case final lesson?)
            _LessonRow(
              lesson: lesson,
              completed: widget.controller.completedLessonIds.contains(
                lesson.lessonId,
              ),
              onOpen: () =>
                  widget.onNavigate('/learn/lesson/${lesson.lessonId}'),
            ),
          const SizedBox(height: AppSpacing.sm),
        ],
      ],
    );
  }

  Widget _lesson(LearningCatalog catalog, String lessonId) {
    final lesson = catalog.lesson(lessonId);
    if (lesson == null) return _notFound('lesson');
    if (_useByte && casePlans.containsKey(lessonId)) {
      return CaseLessonPlayer(
        key: ValueKey((
          lessonId,
          lesson.version,
          widget.controller,
          widget.controller.signedIn,
        )),
        lesson: lesson,
        controller: widget.controller,
        onNavigate: _navigateWithByte,
      );
    }
    if (PrototypeLessonPlayer.supports(lesson.lessonId)) {
      return PrototypeLessonPlayer(
        lesson: lesson,
        controller: widget.controller,
        onBack: () => widget.onNavigate('/learn/path/${_wire(lesson.pathId)}'),
      );
    }
    if (AnchorLessonPlayer.supports(lesson.lessonId)) {
      return AnchorLessonPlayer(
        lesson: lesson,
        controller: widget.controller,
        onBack: () => widget.onNavigate('/learn/path/${_wire(lesson.pathId)}'),
      );
    }
    if (closureLessonPlans.containsKey(lesson.lessonId)) {
      return ClosureLessonPlayer(
        key: ValueKey('closure-${lesson.lessonId}'),
        lesson: lesson,
        controller: widget.controller,
        onBack: () => widget.onNavigate('/learn/path/${_wire(lesson.pathId)}'),
      );
    }
    return StandardLessonPlayer(
      lesson: lesson,
      controller: widget.controller,
      onBack: () => widget.onNavigate('/learn/path/${_wire(lesson.pathId)}'),
      onNavigate: widget.onNavigate,
    );
  }

  Widget _games() {
    final catalog = widget.controller.gameCatalog;
    if (catalog == null) {
      return _CenteredState(
        icon: Icons.sports_esports_outlined,
        title: 'Games could not open',
        message: 'The validated game catalog is unavailable.',
        action: OutlinedButton(
          onPressed: () => widget.onNavigate('/learn'),
          child: const Text('Back to Learn'),
        ),
      );
    }
    return LearningGameHomePage(
      catalog: catalog,
      controller: widget.controller,
      onBack: () => widget.onNavigate('/learn'),
      onNavigate: widget.onNavigate,
    );
  }

  Widget _game(String gameId) {
    final game = widget.controller.gameCatalog?.game(gameId);
    if (game == null) return _notFound('game');
    return LearningGamePlayPage(
      game: game,
      controller: widget.controller,
      onBack: () => widget.onNavigate('/learn/games'),
      initialChallengeId: _queryValue('scenario'),
    );
  }

  Widget _notFound(String kind) => _CenteredState(
    icon: Icons.search_off_outlined,
    title: 'That $kind was not found',
    message: 'Return to Learning Studio and choose an available activity.',
    action: FilledButton(
      onPressed: () => widget.onNavigate('/learn'),
      child: const Text('Back to Learn'),
    ),
  );
}

String _wire(LearningPathId id) => switch (id) {
  LearningPathId.foundations => 'foundations',
  LearningPathId.detectionSkills => 'detection_skills',
  LearningPathId.advanced => 'advanced',
};

class _Hero extends StatelessWidget {
  const _Hero({required this.offline, required this.signedIn});

  final bool offline;
  final bool signedIn;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      const AppPageIntro(
        icon: Icons.school_outlined,
        title: 'Learning Studio',
        description:
            'Small discoveries. Smarter decisions.\nExplore a lesson, play a story, or put your instincts to the test.',
      ),
      const SizedBox(height: AppSpacing.md),
      Wrap(
        spacing: AppSpacing.xs,
        runSpacing: AppSpacing.xs,
        children: [
          if (offline)
            const Chip(
              avatar: Icon(Icons.offline_bolt_outlined, size: 18),
              label: Text('Offline lessons'),
            ),
          Chip(
            avatar: Icon(
              signedIn ? Icons.cloud_done_outlined : Icons.lock_clock_outlined,
              size: 18,
            ),
            label: Text(
              signedIn
                  ? 'Progress saved to your account'
                  : 'Progress saves until you close the app',
            ),
          ),
        ],
      ),
    ],
  );
}

class _QuickChallenge extends StatelessWidget {
  const _QuickChallenge({
    required this.selectedAnswer,
    required this.onAnswer,
    required this.onOpenLesson,
  });

  final String? selectedAnswer;
  final ValueChanged<String> onAnswer;
  final VoidCallback onOpenLesson;

  @override
  Widget build(BuildContext context) {
    final answered = selectedAnswer != null;
    final correct = selectedAnswer == 'deadline';
    return Container(
      key: const Key('learning-quick-challenge'),
      padding: const EdgeInsets.all(AppSpacing.lg),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            AppColors.learning.withValues(alpha: 0.2),
            AppColors.caution.withValues(alpha: 0.08),
            AppColors.surfaceRaised,
          ],
        ),
        borderRadius: BorderRadius.circular(AppRadii.hero),
        border: Border.all(color: AppColors.learning.withValues(alpha: 0.7)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Wrap(
            crossAxisAlignment: WrapCrossAlignment.center,
            spacing: AppSpacing.xs,
            children: [
              Icon(Icons.bolt, color: AppColors.caution),
              Text(
                'QUICK CHALLENGE',
                style: TextStyle(
                  color: AppColors.caution,
                  fontSize: 12,
                  fontWeight: FontWeight.w900,
                  letterSpacing: 1.4,
                ),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            'Can you spot the pressure?',
            style: Theme.of(
              context,
            ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: AppSpacing.md),
          const Text(
            '“Your refund expires in 5 minutes. Sign in now.”',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: AppSpacing.md),
          Wrap(
            spacing: AppSpacing.sm,
            runSpacing: AppSpacing.sm,
            children: [
              _QuickChoice(
                key: const Key('quick-choice-refund'),
                label: 'Your refund',
                selected: selectedAnswer == 'refund',
                onTap: () => onAnswer('refund'),
              ),
              _QuickChoice(
                key: const Key('quick-choice-deadline'),
                label: '5 minutes',
                selected: selectedAnswer == 'deadline',
                onTap: () => onAnswer('deadline'),
              ),
              _QuickChoice(
                key: const Key('quick-choice-signin'),
                label: 'Sign in',
                selected: selectedAnswer == 'signin',
                onTap: () => onAnswer('signin'),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.md),
          LearningReveal(
            visible: answered,
            child: Semantics(
              liveRegion: true,
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    correct ? Icons.lightbulb_outline : Icons.search_outlined,
                    color: correct ? AppColors.protective : AppColors.caution,
                  ),
                  const SizedBox(width: AppSpacing.sm),
                  Expanded(
                    child: Text(
                      correct
                          ? 'Nice catch. The short deadline tries to rush the decision.'
                          : 'That part matters, but “5 minutes” is what creates the pressure.',
                      key: const Key('quick-challenge-feedback'),
                      style: TextStyle(
                        color: correct
                            ? AppColors.protective
                            : AppColors.caution,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          FilledButton.icon(
            onPressed: onOpenLesson,
            icon: const Icon(Icons.play_arrow),
            label: const Text('Try the full challenge'),
          ),
        ],
      ),
    );
  }
}

class _QuickChoice extends StatelessWidget {
  const _QuickChoice({
    required this.label,
    required this.selected,
    required this.onTap,
    super.key,
  });

  final String label;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: selected,
    child: FilterChip(
      label: Text(label),
      selected: selected,
      onSelected: (_) => onTap(),
      selectedColor: AppColors.learning.withValues(alpha: 0.28),
      side: BorderSide(
        color: selected ? AppColors.learning : AppColors.strongBorder,
      ),
    ),
  );
}

class _FeaturePanel extends StatelessWidget {
  const _FeaturePanel({
    required this.icon,
    required this.eyebrow,
    required this.title,
    required this.summary,
    required this.actionLabel,
    required this.onPressed,
  });

  final IconData icon;
  final String eyebrow;
  final String title;
  final String summary;
  final String actionLabel;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Card(
    color: AppColors.surfaceRaised,
    child: Padding(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: AppColors.caution, size: 30),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  eyebrow,
                  style: const TextStyle(
                    color: AppColors.caution,
                    fontWeight: FontWeight.w900,
                    letterSpacing: 1.2,
                    fontSize: 12,
                  ),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  title,
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(summary),
                const SizedBox(height: AppSpacing.md),
                FilledButton(onPressed: onPressed, child: Text(actionLabel)),
              ],
            ),
          ),
        ],
      ),
    ),
  );
}

class _SectionHeading extends StatelessWidget {
  const _SectionHeading({required this.title, required this.subtitle});

  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(
        title,
        style: Theme.of(
          context,
        ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
      ),
      const SizedBox(height: AppSpacing.xs),
      Text(subtitle, style: const TextStyle(color: AppColors.textMuted)),
    ],
  );
}

class _ResponsiveGrid extends StatelessWidget {
  const _ResponsiveGrid({required this.children});

  final List<Widget> children;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final columns = constraints.maxWidth >= 940
          ? 3
          : constraints.maxWidth >= 600
          ? 2
          : 1;
      final width =
          (constraints.maxWidth - (columns - 1) * AppSpacing.md) / columns;
      return Wrap(
        spacing: AppSpacing.md,
        runSpacing: AppSpacing.md,
        children: [
          for (final child in children) SizedBox(width: width, child: child),
        ],
      );
    },
  );
}

class _PathCard extends StatelessWidget {
  const _PathCard({
    required this.path,
    required this.lessonCount,
    required this.onOpen,
  });

  final LearningPath path;
  final int lessonCount;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) => Card(
    child: InkWell(
      key: Key('open-path-${path.wireId}'),
      onTap: onOpen,
      borderRadius: BorderRadius.circular(AppRadii.card),
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            CircleAvatar(
              backgroundColor: AppColors.action.withValues(alpha: 0.16),
              child: Text('${path.order}'),
            ),
            const SizedBox(height: AppSpacing.md),
            Text(
              path.title,
              style: Theme.of(
                context,
              ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(
              path.summary,
              style: const TextStyle(color: AppColors.textMuted),
            ),
            const SizedBox(height: AppSpacing.md),
            Text(
              '$lessonCount lessons',
              style: const TextStyle(color: AppColors.action),
            ),
          ],
        ),
      ),
    ),
  );
}

class _SmallFeatureCard extends StatelessWidget {
  const _SmallFeatureCard({
    required this.icon,
    required this.color,
    required this.title,
    required this.summary,
    required this.action,
    required this.onTap,
  });

  final IconData icon;
  final Color color;
  final String title;
  final String summary;
  final String action;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Card(
    child: InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(AppRadii.card),
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: color, size: 30),
            const SizedBox(height: AppSpacing.md),
            Text(
              title,
              style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 18),
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(summary, style: const TextStyle(color: AppColors.textMuted)),
            const SizedBox(height: AppSpacing.md),
            Text(
              action,
              style: const TextStyle(
                color: AppColors.action,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

class _SkillsPanel extends StatelessWidget {
  const _SkillsPanel({
    required this.catalog,
    required this.completed,
    required this.totalXp,
    required this.signedIn,
  });

  final LearningCatalog catalog;
  final Set<String> completed;
  final int totalXp;
  final bool signedIn;

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.insights_outlined, color: AppColors.protective),
              SizedBox(width: AppSpacing.sm),
              Text(
                'Your Skills',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            signedIn
                ? '$totalXp XP · ${completed.length} of ${catalog.lessons.length} ${_plural(catalog.lessons.length, 'lesson')} completed.'
                : 'This session: ${completed.length} of ${catalog.lessons.length} ${_plural(catalog.lessons.length, 'lesson')} completed.',
            style: const TextStyle(color: AppColors.textSecondary),
          ),
          const SizedBox(height: AppSpacing.md),
          for (final path in catalog.paths) ...[
            _SkillStatusRow(
              title: path.title,
              completed: path.lessonIds.where(completed.contains).length,
              total: path.lessonIds.length,
            ),
            if (path != catalog.paths.last)
              const SizedBox(height: AppSpacing.sm),
          ],
        ],
      ),
    ),
  );
}

class _LessonRow extends StatelessWidget {
  const _LessonRow({
    required this.lesson,
    required this.completed,
    required this.onOpen,
  });

  final LearningLesson lesson;
  final bool completed;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) => Card(
    child: ListTile(
      key: Key('open-lesson-${lesson.lessonId}'),
      onTap: onOpen,
      contentPadding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.lg,
        vertical: AppSpacing.md,
      ),
      leading: Icon(
        completed ? Icons.check_circle : Icons.play_circle_outline,
        color: completed ? AppColors.protective : AppColors.action,
      ),
      title: Text(
        lesson.title,
        style: const TextStyle(fontWeight: FontWeight.w800),
      ),
      subtitle: Text('${lesson.estimatedMinutes} min · ${lesson.summary}'),
      trailing: const Icon(Icons.chevron_right),
    ),
  );
}

class _SkillStatusRow extends StatelessWidget {
  const _SkillStatusRow({
    required this.title,
    required this.completed,
    required this.total,
  });

  final String title;
  final int completed;
  final int total;

  @override
  Widget build(BuildContext context) {
    final status = completed == 0
        ? 'Exploring'
        : completed >= total
        ? 'Completed'
        : 'Practicing';
    final color = completed == 0
        ? AppColors.learning
        : completed >= total
        ? AppColors.protective
        : AppColors.caution;
    return Semantics(
      label: '$title. $status. $completed of $total lessons completed.',
      child: Container(
        padding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.md,
          vertical: AppSpacing.sm,
        ),
        decoration: BoxDecoration(
          color: AppColors.surfaceInset,
          borderRadius: BorderRadius.circular(AppRadii.control),
          border: Border.all(color: AppColors.subtleBorder),
        ),
        child: Row(
          children: [
            Icon(Icons.school_outlined, color: color),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                  Text(
                    '$completed of $total ${_plural(total, 'lesson')}',
                    style: const TextStyle(
                      color: AppColors.textSecondary,
                      fontSize: 14,
                    ),
                  ),
                ],
              ),
            ),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 5),
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.13),
                borderRadius: BorderRadius.circular(AppRadii.pill),
                border: Border.all(color: color),
              ),
              child: Text(
                status,
                style: TextStyle(color: color, fontWeight: FontWeight.w800),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

String _plural(int count, String singular) =>
    count == 1 ? singular : '${singular}s';

class _BackButton extends StatelessWidget {
  const _BackButton({required this.onPressed});
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.centerLeft,
    child: TextButton.icon(
      onPressed: onPressed,
      icon: const Icon(Icons.arrow_back),
      label: const Text('Back'),
    ),
  );
}

class _StatusMessage extends StatelessWidget {
  const _StatusMessage({required this.message});
  final String message;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    child: Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: AppColors.surfaceInset,
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(color: AppColors.subtleBorder),
      ),
      child: Text(message),
    ),
  );
}

class _EmptyLearningPanel extends StatelessWidget {
  const _EmptyLearningPanel({required this.message});

  final String message;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.subtleBorder),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Icon(Icons.hourglass_empty, color: AppColors.textMuted),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Text(
            message,
            style: const TextStyle(color: AppColors.textMuted),
          ),
        ),
      ],
    ),
  );
}

class _CenteredState extends StatelessWidget {
  const _CenteredState({
    required this.icon,
    required this.title,
    required this.message,
    required this.action,
  });
  final IconData icon;
  final String title;
  final String message;
  final Widget action;

  @override
  Widget build(BuildContext context) => Center(
    child: ConstrainedBox(
      constraints: const BoxConstraints(maxWidth: 520),
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 48, color: AppColors.caution),
            const SizedBox(height: AppSpacing.md),
            Text(
              title,
              textAlign: TextAlign.center,
              style: Theme.of(
                context,
              ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              message,
              textAlign: TextAlign.center,
              style: const TextStyle(color: AppColors.textMuted),
            ),
            const SizedBox(height: AppSpacing.lg),
            action,
          ],
        ),
      ),
    ),
  );
}
