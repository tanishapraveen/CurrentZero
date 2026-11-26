import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';

/// A readable lesson masthead; each lesson keeps its own activities and scenes.
class LessonHeading extends StatelessWidget {
  const LessonHeading({
    required this.title,
    required this.onBack,
    this.subtitle,
    this.progress,
    this.backKey,
    this.backTooltip = 'Back to learning path',
    super.key,
  });

  final String title;
  final String? subtitle;
  final Widget? progress;
  final VoidCallback onBack;
  final Key? backKey;
  final String backTooltip;

  @override
  Widget build(BuildContext context) => Container(
    key: const Key('lesson-paper-heading'),
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      color: AppColors.paper,
      borderRadius: BorderRadius.circular(AppRadii.hero),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          spacing: 12,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            IconButton.filledTonal(
              key: backKey,
              tooltip: backTooltip,
              onPressed: onBack,
              style: IconButton.styleFrom(
                backgroundColor: AppColors.action,
                foregroundColor: AppColors.canvas,
              ),
              icon: const Icon(Icons.arrow_back),
            ),
            if (progress != null)
              DefaultTextStyle.merge(
                style: const TextStyle(
                  color: AppColors.surfaceRaised,
                  fontWeight: FontWeight.w600,
                ),
                child: progress!,
              ),
          ],
        ),
        const SizedBox(height: 20),
        Semantics(
          header: true,
          child: Text(
            title,
            style: const TextStyle(
              color: AppColors.canvas,
              fontSize: 32,
              fontWeight: FontWeight.w800,
              height: 1.15,
              letterSpacing: -0.8,
            ),
          ),
        ),
        if (subtitle != null) ...[
          const SizedBox(height: 12),
          Text(
            subtitle!,
            style: const TextStyle(
              color: AppColors.surfaceRaised,
              fontSize: 18,
              height: 1.5,
            ),
          ),
        ],
      ],
    ),
  );
}
