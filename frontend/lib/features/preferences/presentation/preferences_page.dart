import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../../../core/preferences/presentation_preferences.dart';

class PreferencesPage extends StatelessWidget {
  const PreferencesPage({required this.controller, super.key});

  final PresentationPreferencesController controller;

  Future<void> _confirmReset(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Reset presentation preferences?'),
        content: const Text(
          'This resets the introduction prompt and reduced-motion override on this device. It does not delete account data, history, or analyses.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            key: const Key('confirm-preference-reset'),
            onPressed: () => Navigator.pop(dialogContext, true),
            child: const Text('Reset preferences'),
          ),
        ],
      ),
    );
    if (confirmed ?? false) await controller.reset();
  }

  @override
  Widget build(BuildContext context) {
    final preferences = controller.preferences;
    return SingleChildScrollView(
      key: const Key('preferences-page'),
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
                const AppPageIntro(
                  title: 'Presentation preferences',
                  icon: Icons.tune,
                  description: 'Make the app feel right for you.',
                ),
                const SizedBox(height: AppSpacing.lg),
                AppPanel(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Material(
                        color: Colors.transparent,
                        child: SwitchListTile.adaptive(
                          key: const Key('reduce-motion-setting'),
                          contentPadding: EdgeInsets.zero,
                          title: const Text('Reduce motion'),
                          subtitle: const Text(
                            'Use immediate transitions. Your operating-system reduced-motion setting is always respected.',
                          ),
                          value: preferences.reduceMotionOverride,
                          onChanged: controller.busy
                              ? null
                              : controller.setReduceMotionOverride,
                        ),
                      ),
                      const Divider(),
                      Material(
                        color: Colors.transparent,
                        child: ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: const Icon(
                            Icons.restart_alt,
                            color: AppColors.caution,
                          ),
                          title: const Text('Reset presentation preferences'),
                          subtitle: const Text(
                            'Show the introduction prompt again and follow the system motion setting.',
                          ),
                          trailing: const Icon(Icons.chevron_right),
                          enabled: !controller.busy,
                          onTap: controller.busy
                              ? null
                              : () => _confirmReset(context),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: AppSpacing.md),
                const AppStateCard(
                  title: 'Stored locally and kept separate',
                  message:
                      'Only the introduction version/status and reduced-motion override are stored here. These settings contain no account, analysis, history, progress, or raw-input identifiers and do not transfer when accounts change.',
                  tone: AppStateTone.information,
                ),
                if (controller.loadFailed) ...[
                  const SizedBox(height: AppSpacing.md),
                  AppStateCard(
                    key: const Key('presentation-preference-error'),
                    title: 'A local preference could not be saved',
                    message:
                        'The rest of the app still works. Try the preference again.',
                    tone: AppStateTone.caution,
                    action: TextButton(
                      onPressed: controller.busy ? null : controller.load,
                      child: const Text('Retry'),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
