import 'package:flutter/material.dart';

import '../../../core/config/product_identity.dart';
import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../../../core/navigation/app_route.dart';
import '../../accounts/application/account_controller.dart';
import '../../accounts/domain/account_models.dart';
import '../../education/data/education_api.dart';
import '../../education/domain/learn_models.dart';

class HomePage extends StatefulWidget {
  const HomePage({
    required this.learnGateway,
    required this.onAnalyze,
    required this.onOpenAnalyzer,
    required this.onOpenLearn,
    required this.onOpenLesson,
    required this.onOpenProgress,
    required this.onOpenHistory,
    required this.onOpenAccount,
    required this.showIntroductionPrompt,
    required this.onOpenIntroduction,
    required this.onDismissIntroduction,
    this.accountController,
    super.key,
  });

  final LearnGateway learnGateway;
  final VoidCallback onAnalyze;
  final ValueChanged<AppRoute> onOpenAnalyzer;
  final VoidCallback onOpenLearn;
  final ValueChanged<String> onOpenLesson;
  final VoidCallback onOpenProgress;
  final VoidCallback onOpenHistory;
  final VoidCallback onOpenAccount;
  final bool showIntroductionPrompt;
  final VoidCallback onOpenIntroduction;
  final Future<void> Function() onDismissIntroduction;
  final AccountController? accountController;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  LearnTopicList? _catalog;
  bool _catalogLoading = true;
  String? _catalogError;

  @override
  void initState() {
    super.initState();
    _loadCatalog();
  }

  Future<void> _loadCatalog() async {
    setState(() {
      _catalogLoading = true;
      _catalogError = null;
    });
    try {
      final catalog = await widget.learnGateway.loadTopics();
      if (!mounted) return;
      setState(() => _catalog = catalog);
    } on Object {
      if (!mounted) return;
      setState(() {
        _catalog = null;
        _catalogError = 'Some learning content could not load.';
      });
    } finally {
      if (mounted) setState(() => _catalogLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      key: const Key('home-page'),
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.md,
        AppSpacing.md,
        AppSpacing.md,
        AppSpacing.xxl,
      ),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(
            maxWidth: AppLayout.contentMaxWidth,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _Hero(onAnalyze: widget.onAnalyze, onLearn: widget.onOpenLearn),
              const SizedBox(height: AppSpacing.md),
              _AnalyzerShortcuts(onOpen: widget.onOpenAnalyzer),
              const SizedBox(height: AppSpacing.md),
              const _TrustStatement(),
              if (widget.showIntroductionPrompt) ...[
                const SizedBox(height: AppSpacing.md),
                _IntroductionPrompt(
                  onStart: widget.onOpenIntroduction,
                  onDismiss: widget.onDismissIntroduction,
                ),
              ],
              const SizedBox(height: AppSpacing.section),
              _dashboard(),
            ],
          ),
        ),
      ),
    );
  }

  Widget _dashboard() {
    final account = widget.accountController;
    final signedIn = account?.signedIn ?? false;
    final hasActivity =
        signedIn &&
        (account!.history.isNotEmpty ||
            (account.progress?.totalAttempts ?? 0) > 0);
    final catalog = _catalog;

    return Column(
      key: const Key('home-dashboard'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (_catalogLoading)
          const AppStateCard(
            key: Key('home-learning-loading'),
            title: 'Loading reviewed learning content',
            message: 'Your analyzers are already available above.',
            tone: AppStateTone.information,
            liveRegion: true,
          )
        else if (_catalogError != null)
          AppStateCard(
            key: const Key('home-learning-error'),
            title: _catalogError!,
            message:
                'The analyzers still work. Try the learning catalog again.',
            action: TextButton(
              onPressed: _loadCatalog,
              child: const Text('Retry'),
            ),
          ),
        if (account != null &&
            (account.historyError != null ||
                account.progressError != null)) ...[
          if (!_catalogLoading || _catalogError == null)
            const SizedBox(height: AppSpacing.md),
          AppStateCard(
            key: const Key('home-dashboard-warning'),
            title: 'Some dashboard information could not load',
            message:
                'Available sections are shown below. Retry without resubmitting any analysis.',
            action: TextButton(
              onPressed: account.busy ? null : account.refresh,
              child: const Text('Retry'),
            ),
          ),
        ],
        if (_catalogLoading ||
            _catalogError != null ||
            (account != null &&
                (account.historyError != null ||
                    account.progressError != null)))
          const SizedBox(height: AppSpacing.lg),
        if (!signedIn)
          _SignedOutDashboard(
            starter: _starterTopic(catalog),
            accountAvailable: account != null && account.initialized,
            onOpenLesson: widget.onOpenLesson,
            onOpenAccount: widget.onOpenAccount,
          )
        else if (!hasActivity)
          _EmptyAccountDashboard(
            starter: _starterTopic(catalog),
            loading: account!.historyLoading || account.progressLoading,
            onAnalyze: widget.onAnalyze,
            onOpenLesson: widget.onOpenLesson,
          )
        else
          _ActiveAccountDashboard(
            account: account,
            catalog: catalog,
            onOpenLesson: widget.onOpenLesson,
            onOpenHistory: widget.onOpenHistory,
            onOpenProgress: widget.onOpenProgress,
          ),
      ],
    );
  }
}

class _IntroductionPrompt extends StatelessWidget {
  const _IntroductionPrompt({required this.onStart, required this.onDismiss});

  final VoidCallback onStart;
  final Future<void> Function() onDismiss;

  @override
  Widget build(BuildContext context) {
    return AppStateCard(
      key: const Key('home-introduction-prompt'),
      title: 'New here? Start with a short introduction',
      message:
          'Learn how risk, confidence, evidence, privacy, and optional saving work.',
      tone: AppStateTone.information,
      action: Wrap(
        spacing: AppSpacing.sm,
        runSpacing: AppSpacing.xs,
        children: [
          FilledButton(
            key: const Key('start-introduction'),
            onPressed: onStart,
            child: const Text('Start introduction'),
          ),
          TextButton(
            key: const Key('dismiss-introduction'),
            onPressed: onDismiss,
            child: const Text('Not now'),
          ),
        ],
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero({required this.onAnalyze, required this.onLearn});

  final VoidCallback onAnalyze;
  final VoidCallback onLearn;

  @override
  Widget build(BuildContext context) {
    return Container(
      key: const Key('home-hero'),
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.xs,
        AppSpacing.lg,
        AppSpacing.xs,
        AppSpacing.md,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Wrap(
            spacing: AppSpacing.sm,
            runSpacing: AppSpacing.xs,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              _EditorialRule(),
              Text(
                'Check first. Act with context.',
                style: TextStyle(
                  color: AppColors.caution,
                  fontSize: 14,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.md),
          Semantics(
            header: true,
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 760),
              child: Text(
                'Something feel off? Take a closer look before you act.',
                style: Theme.of(context).textTheme.displaySmall?.copyWith(
                  fontWeight: FontWeight.w800,
                  height: 1.08,
                  letterSpacing: -0.5,
                ),
              ),
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 720),
            child: const Text(
              'Bring a link, QR image, email, or text message. We will show '
              'what stood out, what could not be checked, and what to do next.',
              style: TextStyle(color: AppColors.textSecondary, fontSize: 17),
            ),
          ),
          const SizedBox(height: AppSpacing.lg),
          Wrap(
            spacing: AppSpacing.sm,
            runSpacing: AppSpacing.sm,
            children: [
              FilledButton.icon(
                key: const Key('home-analyze-button'),
                onPressed: onAnalyze,
                icon: const Icon(Icons.manage_search),
                label: const Text('Analyze something'),
              ),
              OutlinedButton.icon(
                onPressed: onLearn,
                icon: const Icon(Icons.school_outlined),
                label: const Text('Browse lessons'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _EditorialRule extends StatelessWidget {
  const _EditorialRule();

  @override
  Widget build(BuildContext context) => Container(
    width: 36,
    height: 4,
    decoration: BoxDecoration(
      color: AppColors.caution,
      borderRadius: BorderRadius.circular(AppRadii.pill),
    ),
  );
}

class _AnalyzerShortcuts extends StatelessWidget {
  const _AnalyzerShortcuts({required this.onOpen});

  final ValueChanged<AppRoute> onOpen;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(
          header: true,
          child: Text(
            'What do you want to check?',
            style: Theme.of(
              context,
            ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
          ),
        ),
        const SizedBox(height: AppSpacing.sm),
        Container(
          key: const Key('home-shortcut-group'),
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: AppColors.surfaceInset,
            borderRadius: BorderRadius.circular(AppRadii.control),
            border: Border.all(color: AppColors.subtleBorder),
          ),
          child: LayoutBuilder(
            builder: (context, constraints) {
              final wide = constraints.maxWidth >= 760;
              final shortcuts = [
                _Shortcut(
                  key: const Key('home-shortcut-link'),
                  icon: Icons.link,
                  title: 'A link',
                  detail: 'Review its address without visiting it',
                  accent: AppColors.action,
                  onTap: () => onOpen(AppRoute.analyzeLink),
                  compact: !wide,
                ),
                _Shortcut(
                  key: const Key('home-shortcut-qr'),
                  icon: Icons.qr_code_scanner,
                  title: 'A QR image',
                  detail: 'Decode it without opening its destination',
                  accent: AppColors.caution,
                  onTap: () => onOpen(AppRoute.analyzeQr),
                  compact: !wide,
                ),
                _Shortcut(
                  key: const Key('home-shortcut-message'),
                  icon: Icons.mark_email_unread_outlined,
                  title: 'An email or text',
                  detail: 'Review links and social-engineering signs',
                  accent: AppColors.learning,
                  onTap: () => onOpen(AppRoute.analyze),
                  compact: !wide,
                ),
              ];
              if (!wide) {
                return Column(
                  children: [
                    for (var index = 0; index < shortcuts.length; index++) ...[
                      shortcuts[index],
                      if (index != shortcuts.length - 1)
                        const Divider(height: 1),
                    ],
                  ],
                );
              }
              return IntrinsicHeight(
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    for (var index = 0; index < shortcuts.length; index++) ...[
                      Expanded(child: shortcuts[index]),
                      if (index != shortcuts.length - 1)
                        const VerticalDivider(width: 1),
                    ],
                  ],
                ),
              );
            },
          ),
        ),
      ],
    );
  }
}

class _Shortcut extends StatelessWidget {
  const _Shortcut({
    required this.icon,
    required this.title,
    required this.detail,
    required this.accent,
    required this.onTap,
    required this.compact,
    super.key,
  });

  final IconData icon;
  final String title;
  final String detail;
  final Color accent;
  final VoidCallback onTap;
  final bool compact;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        child: ConstrainedBox(
          constraints: BoxConstraints(minHeight: compact ? 80 : 116),
          child: Padding(
            padding: EdgeInsets.all(compact ? AppSpacing.sm : AppSpacing.lg),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(AppSpacing.xs),
                  decoration: BoxDecoration(
                    color: accent.withValues(alpha: 0.1),
                    borderRadius: BorderRadius.circular(AppRadii.compact),
                  ),
                  child: Icon(icon, color: accent, size: compact ? 26 : 30),
                ),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        title,
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                      const SizedBox(height: AppSpacing.xxs),
                      Text(
                        detail,
                        style: const TextStyle(
                          color: AppColors.textMuted,
                          fontSize: 13,
                        ),
                      ),
                    ],
                  ),
                ),
                const Icon(
                  Icons.chevron_right,
                  color: AppColors.textMuted,
                  size: 20,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TrustStatement extends StatelessWidget {
  const _TrustStatement();

  @override
  Widget build(BuildContext context) {
    return Container(
      key: const Key('home-trust'),
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.xs,
        vertical: AppSpacing.md,
      ),
      decoration: const BoxDecoration(
        border: Border(
          top: BorderSide(color: AppColors.subtleBorder),
          bottom: BorderSide(color: AppColors.subtleBorder),
        ),
      ),
      child: Semantics(
        label: 'Development and privacy limitations',
        child: const Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.science_outlined, color: AppColors.learning, size: 21),
            SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Text(
                '${ProductIdentity.releaseTitle}. Passive checks only; classification '
                'uses a deterministic development predictor. Results never verify '
                'safety, and raw inputs are not automatically saved.',
                style: TextStyle(
                  color: AppColors.textSecondary,
                  fontSize: 13.5,
                  height: 1.4,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SignedOutDashboard extends StatelessWidget {
  const _SignedOutDashboard({
    required this.starter,
    required this.accountAvailable,
    required this.onOpenLesson,
    required this.onOpenAccount,
  });

  final LearnTopicSummary? starter;
  final bool accountAvailable;
  final ValueChanged<String> onOpenLesson;
  final VoidCallback onOpenAccount;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const AppSectionHeader(title: 'Learn one useful pattern'),
        const SizedBox(height: AppSpacing.md),
        if (starter != null)
          _LessonCard(
            key: const Key('home-general-lesson'),
            label: 'START HERE',
            topic: starter!,
            reason: starter!.summary,
            onOpen: () => onOpenLesson(starter!.topicId),
          ),
        if (accountAvailable) ...[
          const SizedBox(height: AppSpacing.md),
          AppStateCard(
            key: const Key('home-account-prompt'),
            title: 'Use an account only if you want saved progress',
            message:
                'Analysis works without signing in. An account adds explicit Save, history, and learning progress.',
            action: TextButton(
              onPressed: onOpenAccount,
              child: const Text('Sign in or create an account'),
            ),
          ),
        ],
      ],
    );
  }
}

class _EmptyAccountDashboard extends StatelessWidget {
  const _EmptyAccountDashboard({
    required this.starter,
    required this.loading,
    required this.onAnalyze,
    required this.onOpenLesson,
  });

  final LearnTopicSummary? starter;
  final bool loading;
  final VoidCallback onAnalyze;
  final ValueChanged<String> onOpenLesson;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const AppSectionHeader(
          title: 'Your learning dashboard',
          description:
              'Nothing is filled in until you choose to save or answer.',
        ),
        const SizedBox(height: AppSpacing.md),
        if (loading)
          const AppStateCard(
            key: Key('home-private-loading'),
            title: 'Loading your dashboard',
            message: 'No analysis is being submitted.',
            tone: AppStateTone.information,
          )
        else
          AppStateCard(
            key: const Key('home-empty-progress'),
            title: 'No saved activity yet',
            message:
                'Analyze suspicious content or begin a reviewed lesson when you are ready.',
            action: FilledButton(
              onPressed: onAnalyze,
              child: const Text('Analyze Something'),
            ),
          ),
        if (starter != null) ...[
          const SizedBox(height: AppSpacing.md),
          _LessonCard(
            label: 'GENERAL STARTING LESSON',
            topic: starter!,
            reason: starter!.summary,
            onOpen: () => onOpenLesson(starter!.topicId),
          ),
        ],
      ],
    );
  }
}

class _ActiveAccountDashboard extends StatelessWidget {
  const _ActiveAccountDashboard({
    required this.account,
    required this.catalog,
    required this.onOpenLesson,
    required this.onOpenHistory,
    required this.onOpenProgress,
  });

  final AccountController account;
  final LearnTopicList? catalog;
  final ValueChanged<String> onOpenLesson;
  final VoidCallback onOpenHistory;
  final VoidCallback onOpenProgress;

  @override
  Widget build(BuildContext context) {
    final missed = _firstMissedAttempt(account.progress);
    final missedTopic = _topicForConcept(catalog, missed?.conceptId);
    final general = _starterTopic(catalog);
    final recommendation = missedTopic ?? general;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        AppSectionHeader(
          title: 'Recent Analyses',
          description:
              'Only minimized analyses explicitly saved to your account.',
          action: TextButton(
            onPressed: onOpenHistory,
            child: const Text('View history'),
          ),
        ),
        const SizedBox(height: AppSpacing.md),
        if (account.history.isEmpty)
          const AppStateCard(
            title: 'No saved analyses yet',
            message: 'Your learning activity is shown below.',
          )
        else
          _RecentAnalyses(items: account.history.take(3).toList()),
        if (recommendation != null) ...[
          const SizedBox(height: AppSpacing.lg),
          _LessonCard(
            key: Key(
              missedTopic == null
                  ? 'home-general-recommendation'
                  : 'home-missed-review',
            ),
            label: missedTopic == null
                ? 'GENERAL RECOMMENDATION'
                : 'REVIEW SOMETHING YOU MISSED',
            topic: recommendation,
            reason: missedTopic == null
                ? 'A general lesson from the reviewed catalog — not personalized.'
                : 'Based on a Knowledge Check you answered incorrectly.',
            onOpen: () => onOpenLesson(recommendation.topicId),
          ),
        ],
        const SizedBox(height: AppSpacing.lg),
        _ProgressPreview(progress: account.progress, onOpen: onOpenProgress),
      ],
    );
  }
}

class _RecentAnalyses extends StatelessWidget {
  const _RecentAnalyses({required this.items});

  final List<AnalysisHistoryItem> items;

  @override
  Widget build(BuildContext context) {
    return AppPanel(
      padding: EdgeInsets.zero,
      child: Column(
        children: [
          for (var index = 0; index < items.length; index++) ...[
            _RecentAnalysisRow(item: items[index]),
            if (index != items.length - 1) const Divider(height: 1),
          ],
        ],
      ),
    );
  }
}

class _RecentAnalysisRow extends StatelessWidget {
  const _RecentAnalysisRow({required this.item});

  final AnalysisHistoryItem item;

  @override
  Widget build(BuildContext context) {
    final type = switch (item.inputType) {
      'url' => 'Link analysis',
      'qr' => 'QR analysis',
      'email' => 'Email analysis',
      'sms' => 'SMS analysis',
      _ => 'Saved analysis',
    };
    final date = item.createdAt.toLocal();
    final saved =
        '${date.year}-${date.month.toString().padLeft(2, '0')}-'
        '${date.day.toString().padLeft(2, '0')}';
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.md),
      child: Row(
        children: [
          const Icon(Icons.description_outlined, color: AppColors.action),
          const SizedBox(width: AppSpacing.sm),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(type, style: const TextStyle(fontWeight: FontWeight.w800)),
                const SizedBox(height: AppSpacing.xxs),
                Text(
                  '${item.risk ?? 'No score'} · ${item.confidence ?? 'No confidence'} confidence · $saved',
                  style: const TextStyle(color: AppColors.textMuted),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _ProgressPreview extends StatelessWidget {
  const _ProgressPreview({required this.progress, required this.onOpen});

  final ProgressSummary? progress;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) {
    final value = progress;
    return AppPanel(
      semanticLabel: 'Learning progress preview',
      child: Row(
        children: [
          const Icon(Icons.insights, color: AppColors.protective, size: 32),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Knowledge Check progress',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: AppSpacing.xxs),
                Text(
                  value == null
                      ? 'Progress is temporarily unavailable.'
                      : '${value.correctAttempts} correct of ${value.totalAttempts} attempts across ${value.topicsStarted} topics.',
                  style: const TextStyle(color: AppColors.textMuted),
                ),
              ],
            ),
          ),
          TextButton(onPressed: onOpen, child: const Text('View')),
        ],
      ),
    );
  }
}

class _LessonCard extends StatelessWidget {
  const _LessonCard({
    required this.label,
    required this.topic,
    required this.reason,
    required this.onOpen,
    super.key,
  });

  final String label;
  final LearnTopicSummary topic;
  final String reason;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) {
    return AppPanel(
      accent: AppColors.learning.withValues(alpha: 0.7),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            label,
            style: const TextStyle(
              color: AppColors.learning,
              fontSize: 12,
              fontWeight: FontWeight.w900,
              letterSpacing: 0.6,
            ),
          ),
          const SizedBox(height: AppSpacing.xs),
          Text(
            topic.title,
            style: Theme.of(
              context,
            ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: AppSpacing.xs),
          Text(reason, style: const TextStyle(color: AppColors.textMuted)),
          const SizedBox(height: AppSpacing.md),
          FilledButton.icon(
            onPressed: onOpen,
            icon: const Icon(Icons.school_outlined),
            label: const Text('Open lesson'),
          ),
        ],
      ),
    );
  }
}

LearnTopicSummary? _starterTopic(LearnTopicList? catalog) {
  if (catalog == null || catalog.topics.isEmpty) return null;
  return catalog.topics.firstWhere(
    (topic) => topic.topicId == 'understanding_url_structure',
    orElse: () => catalog.topics.first,
  );
}

LearnTopicSummary? _topicForConcept(
  LearnTopicList? catalog,
  String? conceptId,
) {
  if (catalog == null || conceptId == null) return null;
  const mapping = {
    'url_structure': 'understanding_url_structure',
    'suspicious_domains': 'registered_domains_and_subdomains',
    'qr_code_risks': 'qr_code_risks',
    'urgency_and_social_engineering': 'urgency_and_social_engineering',
    'credential_requests': 'credential_and_code_requests',
    'safe_verification': 'safe_independent_verification',
    'development_limitations': 'safe_independent_verification',
  };
  final topicId = mapping[conceptId];
  if (topicId == null) return null;
  return catalog.topics.cast<LearnTopicSummary?>().firstWhere(
    (topic) => topic?.topicId == topicId,
    orElse: () => null,
  );
}

KnowledgeAttemptItem? _firstMissedAttempt(ProgressSummary? progress) {
  if (progress == null) return null;
  for (final attempt in progress.recentAttempts) {
    if (!attempt.correct) return attempt;
  }
  return null;
}
