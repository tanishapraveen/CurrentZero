import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../../../core/navigation/app_route.dart';
import '../../results_experience/presentation/result_discovery_widgets.dart';

class UnifiedAnalyzePage extends StatelessWidget {
  const UnifiedAnalyzePage({required this.onOpen, super.key});

  final ValueChanged<AppRoute> onOpen;
  static const screenshotEnabled = bool.fromEnvironment(
    'ENABLE_SCREENSHOT_ANALYSIS',
    defaultValue: false,
  );

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      key: const Key('unified-analyze-page'),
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
            maxWidth: AppLayout.contentMaxWidth,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const AppSectionHeader(
                title: 'What would you like to analyze?',
                description:
                    screenshotEnabled
                        ? 'A link, a message, a picture. Start with what you have.'
                        : 'A link, a message, a QR code. Start with what you have.',
              ),
              const SizedBox(height: AppSpacing.lg),
              LayoutBuilder(
                builder: (context, constraints) {
                  final columns = constraints.maxWidth >= 760 ? 2 : 1;
                  final width = columns == 2
                      ? (constraints.maxWidth - AppSpacing.md) / 2
                      : constraints.maxWidth;
                  return Wrap(
                    spacing: AppSpacing.md,
                    runSpacing: AppSpacing.md,
                    children: [
                      _AnalyzerCard(
                        key: const Key('analyze-link-card'),
                        width: width,
                        icon: Icons.link,
                        title: 'Check a Link',
                        description: 'Find the clues in a website address.',
                        accent: ResultPalette.blue,
                        onTap: () => onOpen(AppRoute.analyzeLink),
                      ),
                      _AnalyzerCard(
                        key: const Key('analyze-qr-card'),
                        width: width,
                        icon: Icons.qr_code_scanner,
                        title: 'Scan a QR Image',
                        description: 'See what is behind a QR code.',
                        accent: ResultPalette.yellow,
                        onTap: () => onOpen(AppRoute.analyzeQr),
                      ),
                      if (screenshotEnabled)
                        _AnalyzerCard(
                          key: const Key('analyze-screenshot-card'),
                          width: width,
                          icon: Icons.image_search_outlined,
                          title: 'Analyze a Screenshot',
                          description:
                              'Find clues in the words and links in a picture.',
                          accent: ResultPalette.blue,
                          onTap: () => onOpen(AppRoute.analyzeScreenshot),
                        ),
                      _AnalyzerCard(
                        key: const Key('analyze-email-card'),
                        width: width,
                        icon: Icons.email_outlined,
                        title: 'Analyze an Email',
                        description:
                            'Take a closer look at an email you received.',
                        accent: ResultPalette.paper,
                        onTap: () => onOpen(AppRoute.analyzeEmail),
                      ),
                      _AnalyzerCard(
                        key: const Key('analyze-sms-card'),
                        width: width,
                        icon: Icons.sms_outlined,
                        title: 'Analyze an SMS',
                        description: 'Make sense of a suspicious text message.',
                        accent: ResultPalette.yellow,
                        onTap: () => onOpen(AppRoute.analyzeSms),
                      ),
                    ],
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _AnalyzerCard extends StatelessWidget {
  const _AnalyzerCard({
    required this.width,
    required this.icon,
    required this.title,
    required this.description,
    required this.accent,
    required this.onTap,
    super.key,
  });

  final double width;
  final IconData icon;
  final String title;
  final String description;
  final Color accent;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: width,
      child: Semantics(
        button: true,
        label: '$title. $description',
        child: Card(
          color: accent,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(24),
          ),
          clipBehavior: Clip.antiAlias,
          child: InkWell(
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.lg),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(icon, color: ResultPalette.ink, size: 36),
                  const SizedBox(height: AppSpacing.md),
                  Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w800,
                      color: ResultPalette.ink,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    description,
                    style: const TextStyle(
                      color: ResultPalette.ink,
                      fontSize: 17,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.md),
                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(
                        'Open analyzer',
                        style: TextStyle(
                          color: ResultPalette.ink,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(width: AppSpacing.xs),
                      const Icon(
                        Icons.arrow_forward,
                        color: ResultPalette.ink,
                        size: 18,
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
