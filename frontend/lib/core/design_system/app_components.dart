import 'package:flutter/material.dart';

import 'design_tokens.dart';

class AppPanel extends StatelessWidget {
  const AppPanel({
    required this.child,
    this.padding = const EdgeInsets.all(AppSpacing.lg),
    this.accent,
    this.semanticLabel,
    super.key,
  });

  final Widget child;
  final EdgeInsetsGeometry padding;
  final Color? accent;
  final String? semanticLabel;

  @override
  Widget build(BuildContext context) {
    final panel = Container(
      padding: padding,
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(AppRadii.card),
        border: Border.all(color: accent ?? AppColors.subtleBorder),
      ),
      child: child,
    );
    if (semanticLabel == null) return panel;
    return Semantics(container: true, label: semanticLabel, child: panel);
  }
}

class AppSectionHeader extends StatelessWidget {
  const AppSectionHeader({
    required this.title,
    this.description,
    this.action,
    super.key,
  });

  final String title;
  final String? description;
  final Widget? action;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Semantics(
                header: true,
                child: Text(
                  title,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
              if (description != null) ...[
                const SizedBox(height: AppSpacing.xs),
                Text(
                  description!,
                  style: Theme.of(
                    context,
                  ).textTheme.bodyMedium?.copyWith(color: AppColors.textMuted),
                ),
              ],
            ],
          ),
        ),
        if (action != null) ...[const SizedBox(width: AppSpacing.md), action!],
      ],
    );
  }
}

enum AppStateTone { neutral, information, success, caution, error }

/// Editorial page opening shared by secondary destinations. Content remains
/// in the route's own scroll view so large text and small screens can reflow.
class AppPageIntro extends StatelessWidget {
  const AppPageIntro({
    required this.title,
    required this.description,
    this.icon = Icons.auto_awesome_outlined,
    this.compact = false,
    super.key,
  });
  final String title;
  final String description;
  final IconData icon;
  final bool compact;

  @override
  Widget build(BuildContext context) => Container(
    padding: EdgeInsets.all(compact ? 20 : 28),
    decoration: BoxDecoration(
      color: AppColors.paper,
      borderRadius: BorderRadius.circular(28),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (!compact) ...[
          Icon(icon, color: AppColors.canvas, size: 30),
          const SizedBox(height: 20),
        ],
        Semantics(
          header: true,
          child: Text(
            title,
            style: TextStyle(
              color: AppColors.canvas,
              fontSize: compact ? 30 : 38,
              height: 1.12,
              letterSpacing: -1,
              fontWeight: FontWeight.w800,
            ),
          ),
        ),
        const SizedBox(height: 14),
        Text(
          description,
          style: const TextStyle(
            color: Color(0xff33445e),
            fontSize: 18,
            height: 1.5,
          ),
        ),
      ],
    ),
  );
}

class AppStateCard extends StatelessWidget {
  const AppStateCard({
    required this.title,
    required this.message,
    this.tone = AppStateTone.neutral,
    this.action,
    this.liveRegion = false,
    super.key,
  });

  final String title;
  final String message;
  final AppStateTone tone;
  final Widget? action;
  final bool liveRegion;

  (IconData, Color) get _appearance => switch (tone) {
    AppStateTone.neutral => (Icons.info_outline, AppColors.textSecondary),
    AppStateTone.information => (Icons.info_outline, AppColors.action),
    AppStateTone.success => (Icons.check_circle_outline, AppColors.protective),
    AppStateTone.caution => (Icons.warning_amber_rounded, AppColors.caution),
    AppStateTone.error => (Icons.error_outline, AppColors.destructive),
  };

  @override
  Widget build(BuildContext context) {
    final (icon, accent) = _appearance;
    return Semantics(
      container: true,
      liveRegion: liveRegion,
      child: AppPanel(
        accent: accent.withValues(alpha: 0.72),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: accent),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  Text(message),
                  if (action != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    action!,
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
