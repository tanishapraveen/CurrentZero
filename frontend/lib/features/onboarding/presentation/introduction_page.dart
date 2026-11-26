import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../../../core/preferences/presentation_preferences.dart';

class IntroductionPage extends StatefulWidget {
  const IntroductionPage({
    required this.preferences,
    required this.onFinished,
    super.key,
  });

  final PresentationPreferencesController preferences;
  final VoidCallback onFinished;

  @override
  State<IntroductionPage> createState() => _IntroductionPageState();
}

class _IntroductionPageState extends State<IntroductionPage> {
  static const _steps = <_IntroductionStep>[
    _IntroductionStep(
      icon: Icons.manage_search,
      eyebrow: 'DETECT',
      title: 'Check before you act',
      idea:
          'Paste a link, choose a QR image, or add email or SMS text. The app analyzes the content without opening the destination.',
      example:
          'Example: a link that looks like a delivery notice can be checked before you visit it.',
      takeaway: 'Takeaway: pause and check suspicious content first.',
    ),
    _IntroductionStep(
      icon: Icons.balance_outlined,
      eyebrow: 'UNDERSTAND THE RESULT',
      title: 'Risk and confidence answer different questions',
      idea:
          'Risk asks: “How concerning are the signs the app found?” Confidence asks: “How much useful evidence did the app have?”',
      example:
          'Example: High Risk with Moderate confidence means the observed signs are concerning, even though some checks were unavailable.',
      takeaway:
          'Takeaway: Low Risk with Low confidence does not mean the content is safe.',
    ),
    _IntroductionStep(
      icon: Icons.school_outlined,
      eyebrow: 'EXPLAIN AND PRACTICE',
      title: 'Learn from evidence the app actually found',
      idea:
          'Results separate suspicious signs, protective observations, unavailable checks, and uncertainty. The Investigator explains only supplied evidence.',
      example:
          'Example: a Knowledge Check can ask about a misleading subdomain only when that concept appears in the analysis evidence.',
      takeaway:
          'Takeaway: explanations support the detector; they never replace or change its classification.',
    ),
    _IntroductionStep(
      icon: Icons.privacy_tip_outlined,
      eyebrow: 'REMEMBER WITH CONTROL',
      title: 'Saving is optional and explicit',
      idea:
          'You can analyze without an account. Raw analyzer input is not automatically saved, and unfinished private input is cleared when you confirm leaving.',
      example:
          'Example: signing in does not silently attach earlier anonymous activity; you choose whether to transfer or save supported records.',
      takeaway:
          'Takeaway: use an account only when you want saved history and progress.',
    ),
  ];

  int _index = 0;

  Future<void> _finish() async {
    await widget.preferences.completeOnboarding();
    if (mounted) widget.onFinished();
  }

  @override
  Widget build(BuildContext context) {
    final step = _steps[_index];
    final last = _index == _steps.length - 1;
    return SingleChildScrollView(
      key: const Key('introduction-page'),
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
            maxWidth: AppLayout.readingMaxWidth,
          ),
          child: FocusTraversalGroup(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                AppSectionHeader(
                  title: 'Introduction',
                  description:
                      'A short guide to careful, explainable analysis.',
                  action: Text('${_index + 1} of ${_steps.length}'),
                ),
                const SizedBox(height: AppSpacing.md),
                LinearProgressIndicator(
                  value: (_index + 1) / _steps.length,
                  semanticsLabel:
                      'Introduction step ${_index + 1} of ${_steps.length}',
                ),
                const SizedBox(height: AppSpacing.lg),
                AppPanel(
                  key: Key('introduction-step-${_index + 1}'),
                  accent: _accentFor(_index),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(step.icon, color: _accentFor(_index), size: 40),
                      const SizedBox(height: AppSpacing.md),
                      Text(
                        step.eyebrow,
                        style: TextStyle(
                          color: _accentFor(_index),
                          fontSize: 12,
                          fontWeight: FontWeight.w900,
                          letterSpacing: 0.7,
                        ),
                      ),
                      const SizedBox(height: AppSpacing.xs),
                      Semantics(
                        header: true,
                        child: Text(
                          step.title,
                          style: Theme.of(context).textTheme.headlineSmall
                              ?.copyWith(fontWeight: FontWeight.w900),
                        ),
                      ),
                      const SizedBox(height: AppSpacing.md),
                      Text(step.idea),
                      const SizedBox(height: AppSpacing.md),
                      Text(
                        step.example,
                        style: const TextStyle(color: AppColors.textSecondary),
                      ),
                      const SizedBox(height: AppSpacing.md),
                      AppStateCard(
                        title: 'What to remember',
                        message: step.takeaway,
                        tone: AppStateTone.information,
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: AppSpacing.lg),
                Wrap(
                  alignment: WrapAlignment.spaceBetween,
                  spacing: AppSpacing.sm,
                  runSpacing: AppSpacing.sm,
                  children: [
                    OutlinedButton.icon(
                      key: const Key('introduction-back'),
                      onPressed: _index == 0
                          ? null
                          : () => setState(() => _index -= 1),
                      icon: const Icon(Icons.arrow_back),
                      label: const Text('Back'),
                    ),
                    FilledButton.icon(
                      key: Key(
                        last ? 'introduction-finish' : 'introduction-next',
                      ),
                      onPressed: widget.preferences.busy
                          ? null
                          : last
                          ? _finish
                          : () => setState(() => _index += 1),
                      icon: Icon(last ? Icons.check : Icons.arrow_forward),
                      label: Text(last ? 'Finish' : 'Next'),
                    ),
                  ],
                ),
                if (widget.preferences.loadFailed) ...[
                  const SizedBox(height: AppSpacing.md),
                  const AppStateCard(
                    key: Key('presentation-preference-error'),
                    title: 'The introduction could not be remembered',
                    message:
                        'You can continue using the app. The local presentation setting can be tried again later.',
                    tone: AppStateTone.caution,
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  Color _accentFor(int index) => switch (index) {
    0 => AppColors.action,
    1 => AppColors.caution,
    2 => AppColors.learning,
    _ => AppColors.protective,
  };
}

class _IntroductionStep {
  const _IntroductionStep({
    required this.icon,
    required this.eyebrow,
    required this.title,
    required this.idea,
    required this.example,
    required this.takeaway,
  });

  final IconData icon;
  final String eyebrow;
  final String title;
  final String idea;
  final String example;
  final String takeaway;
}
