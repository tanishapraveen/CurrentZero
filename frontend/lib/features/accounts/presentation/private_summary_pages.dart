import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../application/account_controller.dart';
import '../domain/account_models.dart';
import 'saved_analysis_dialog.dart';

class HistoryPage extends StatelessWidget {
  const HistoryPage({
    required this.controller,
    required this.onOpenAccount,
    super.key,
  });

  final AccountController? controller;
  final VoidCallback onOpenAccount;

  @override
  Widget build(BuildContext context) {
    final account = controller;
    return _PrivatePageFrame(
      key: const Key('history-page'),
      title: 'History',
      description: 'Keep the checks you want to come back to.',
      child: account == null || !account.signedIn
          ? AppStateCard(
              title: 'Sign in to view saved analyses',
              message:
                  'Anonymous analyses are not silently attached to an account.',
              action: FilledButton(
                onPressed: onOpenAccount,
                child: const Text('Sign in'),
              ),
            )
          : account.historyLoading
          ? const AppStateCard(
              title: 'Loading history…',
              message: 'Your saved analyses are on their way.',
            )
          : account.historyError != null
          ? AppStateCard(
              title: 'History could not load',
              message: 'Please try again.',
              action: FilledButton(
                onPressed: account.refresh,
                child: const Text('Try again'),
              ),
            )
          : account.history.isEmpty
          ? const AppStateCard(
              title: 'No saved analyses yet',
              message:
                  'Analyze something, then choose Save on a result you want to keep.',
            )
          : Column(
              children: [
                for (final item in account.history.take(20)) ...[
                  _HistoryItem(item: item, controller: account),
                  const SizedBox(height: AppSpacing.sm),
                ],
              ],
            ),
    );
  }
}

class ProgressPage extends StatelessWidget {
  const ProgressPage({
    required this.controller,
    required this.onOpenAccount,
    required this.onOpenLearn,
    super.key,
  });

  final AccountController? controller;
  final VoidCallback onOpenAccount;
  final VoidCallback onOpenLearn;

  @override
  Widget build(BuildContext context) {
    final account = controller;
    final progress = account?.progress;
    return _PrivatePageFrame(
      key: const Key('progress-page'),
      title: 'Progress',
      description: 'See the skills you are building, one check at a time.',
      child: account == null || !account.signedIn
          ? AppStateCard(
              title: 'Sign in to preserve learning progress',
              message:
                  'You can still use the analyzers and public lessons without an account.',
              action: FilledButton(
                onPressed: onOpenAccount,
                child: const Text('Sign in'),
              ),
            )
          : progress == null || progress.totalAttempts == 0
          ? AppStateCard(
              title: 'No learning progress yet',
              message:
                  'Start a public lesson or answer the Knowledge Check after an analysis.',
              action: FilledButton(
                onPressed: onOpenLearn,
                child: const Text('Browse lessons'),
              ),
            )
          : AppPanel(
              semanticLabel: 'Knowledge Check progress summary',
              child: Wrap(
                spacing: AppSpacing.xl,
                runSpacing: AppSpacing.md,
                children: [
                  _Metric(
                    label: 'Attempts',
                    value: '${progress.totalAttempts}',
                  ),
                  _Metric(
                    label: 'Correct',
                    value: '${progress.correctAttempts}',
                  ),
                  _Metric(
                    label: 'Topics started',
                    value: '${progress.topicsStarted}',
                  ),
                ],
              ),
            ),
    );
  }
}

class _PrivatePageFrame extends StatelessWidget {
  const _PrivatePageFrame({
    required this.title,
    required this.description,
    required this.child,
    super.key,
  });

  final String title;
  final String description;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.md,
        AppSpacing.lg,
        AppSpacing.md,
        AppSpacing.xxl,
      ),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(
            maxWidth: AppLayout.readingMaxWidth,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              AppPageIntro(
                title: title,
                description: description,
                icon: title == 'History'
                    ? Icons.history
                    : Icons.insights_outlined,
              ),
              const SizedBox(height: AppSpacing.lg),
              child,
            ],
          ),
        ),
      ),
    );
  }
}

class _HistoryItem extends StatelessWidget {
  const _HistoryItem({required this.item, required this.controller});

  final AnalysisHistoryItem item;
  final AccountController controller;

  @override
  Widget build(BuildContext context) {
    final type = switch (item.inputType) {
      'url' => 'Link analysis',
      'qr' => 'QR analysis',
      'email' => 'Email analysis',
      'sms' => 'SMS analysis',
      'screenshot' => 'Screenshot analysis',
      _ => 'Saved analysis',
    };
    return AppPanel(
      padding: const EdgeInsets.all(AppSpacing.md),
      semanticLabel: '$type. ${savedResultLabel(item.risk)}.',
      child: Material(
        color: Colors.transparent,
        child: ListTile(
          key: Key('history-item-${item.analysisId}'),
          leading: const Icon(
            Icons.description_outlined,
            color: AppColors.action,
          ),
          title: Text(
            type,
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          subtitle: Text(
            '${savedResultLabel(item.risk)} · ${savedResultLabel(item.confidence)} confidence',
          ),
          trailing: const Icon(Icons.chevron_right),
          onTap: () =>
              openSavedAnalysisDialog(context, controller, item.analysisId),
        ),
      ),
    );
  }
}

class _Metric extends StatelessWidget {
  const _Metric({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 150,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            value,
            style: Theme.of(context).textTheme.headlineMedium?.copyWith(
              fontWeight: FontWeight.w900,
              color: AppColors.protective,
            ),
          ),
          Text(label, style: const TextStyle(color: AppColors.textMuted)),
        ],
      ),
    );
  }
}
