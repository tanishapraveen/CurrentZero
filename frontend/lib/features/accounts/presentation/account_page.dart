import 'dart:convert';

import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/theme/app_theme.dart';
import '../application/account_controller.dart';
import '../domain/account_models.dart';
import 'saved_analysis_dialog.dart';

class AccountPage extends StatefulWidget {
  const AccountPage({required this.controller, super.key});

  final AccountController controller;

  @override
  State<AccountPage> createState() => _AccountPageState();
}

class _AccountPageState extends State<AccountPage> {
  var _formKey = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _emailFocus = FocusNode();
  final _passwordFocus = FocusNode();
  bool _registrationAccepted = false;
  bool _returningFromRegistration = false;
  bool _loginFailedAfterRegistration = false;
  bool _passwordVisible = false;

  @override
  void initState() {
    super.initState();
    widget.controller.addListener(_changed);
  }

  @override
  void dispose() {
    widget.controller.removeListener(_changed);
    _email.dispose();
    _password.dispose();
    _emailFocus.dispose();
    _passwordFocus.dispose();
    super.dispose();
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final controller = widget.controller;
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 48),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 860),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              AppPageIntro(
                compact: true,
                icon: Icons.account_circle_outlined,
                title: controller.signedIn
                    ? 'Your account'
                    : 'Save your learning',
                description: controller.signedIn
                    ? 'Review saved analyses and the concepts you practiced.'
                    : 'You can analyze and learn without an account. Sign in only when you want to save progress.',
              ),
              const SizedBox(height: 20),
              if (controller.busy)
                Semantics(
                  liveRegion: true,
                  label: 'Account action in progress',
                  child: const LinearProgressIndicator(),
                ),
              if (controller.message != null &&
                  !_registrationAccepted &&
                  !_returningFromRegistration) ...[
                const SizedBox(height: 12),
                _Notice(text: controller.message!, color: AppColors.green),
              ],
              if (controller.errorMessage != null) ...[
                const SizedBox(height: 12),
                _Notice(text: controller.errorMessage!, color: AppColors.pink),
              ],
              const SizedBox(height: 16),
              if (controller.signedIn)
                _signedIn(controller)
              else
                _signedOut(controller),
            ],
          ),
        ),
      ),
    );
  }

  Widget _signedOut(AccountController controller) {
    return _AccountCard(
      title: _registrationAccepted
          ? 'Account request accepted'
          : 'Sign in or create an account',
      icon: Icons.person_outline,
      child: _registrationAccepted
          ? _RegistrationConfirmation(onReturnToSignIn: _returnToSignIn)
          : Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (_returningFromRegistration) ...[
                    _SignInAfterRegistrationNotice(
                      loginFailed: _loginFailedAfterRegistration,
                      onResetPassword: () => _resetPassword(controller),
                    ),
                    const SizedBox(height: 16),
                  ],
                  TextFormField(
                    key: const Key('account-email'),
                    controller: _email,
                    focusNode: _emailFocus,
                    keyboardType: TextInputType.emailAddress,
                    textInputAction: TextInputAction.next,
                    autofillHints: const [AutofillHints.email],
                    autovalidateMode: AutovalidateMode.onUserInteraction,
                    onChanged: (_) => controller.clearFieldError('email'),
                    validator: (value) => _emailError(
                      value ?? '',
                      controller.fieldError('email'),
                    ),
                    onFieldSubmitted: (_) => _passwordFocus.requestFocus(),
                    decoration: const InputDecoration(labelText: 'Email'),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    key: const Key('account-password'),
                    controller: _password,
                    focusNode: _passwordFocus,
                    obscureText: !_passwordVisible,
                    enableSuggestions: false,
                    autocorrect: false,
                    textInputAction: TextInputAction.done,
                    autofillHints: const [AutofillHints.password],
                    autovalidateMode: AutovalidateMode.onUserInteraction,
                    onChanged: (_) => controller.clearFieldError('password'),
                    validator: (value) => _passwordError(
                      value ?? '',
                      controller.fieldError('password'),
                    ),
                    onFieldSubmitted: (_) => _submitLogin(controller),
                    decoration: InputDecoration(
                      labelText: 'Password',
                      helperText:
                          'Use at least 8 characters. A longer password or passphrase '
                          'is stronger. Maximum 256 characters and 1,024 UTF-8 bytes. '
                          'Spaces and pasted passwords are kept exactly.',
                      suffixIcon: IconButton(
                        key: const Key('toggle-account-password'),
                        tooltip: _passwordVisible
                            ? 'Hide password'
                            : 'Show password',
                        onPressed: () => setState(
                          () => _passwordVisible = !_passwordVisible,
                        ),
                        icon: Icon(
                          _passwordVisible
                              ? Icons.visibility_off_outlined
                              : Icons.visibility_outlined,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
                    children: [
                      FilledButton(
                        key: const Key('account-login'),
                        onPressed: controller.busy
                            ? null
                            : () => _submitLogin(controller),
                        child: const Text('Sign in'),
                      ),
                      OutlinedButton(
                        key: const Key('account-register'),
                        onPressed: controller.busy
                            ? null
                            : () => _submitRegistration(controller),
                        child: const Text('Create account'),
                      ),
                    ],
                  ),
                  Align(
                    alignment: Alignment.centerLeft,
                    child: TextButton(
                      key: const Key('password-reset'),
                      onPressed: controller.busy
                          ? null
                          : () => _resetPassword(controller),
                      child: const Text('Forgot password?'),
                    ),
                  ),
                ],
              ),
            ),
    );
  }

  Future<void> _submitRegistration(AccountController controller) async {
    if (!_validateCredentials(controller)) return;
    await controller.register(_email.text.trim(), _password.text);
    if (!mounted) return;
    if (controller.errorMessage != null) {
      _showBackendFieldErrors(controller);
      return;
    }
    _password.clear();
    setState(() {
      _formKey = GlobalKey<FormState>();
      _registrationAccepted = true;
      _returningFromRegistration = false;
      _loginFailedAfterRegistration = false;
      _passwordVisible = false;
    });
  }

  Future<void> _submitLogin(AccountController controller) async {
    if (!_validateCredentials(controller)) return;
    await controller.login(_email.text.trim(), _password.text);
    if (!mounted) return;
    if (controller.errorMessage != null) {
      if (_returningFromRegistration) {
        setState(() => _loginFailedAfterRegistration = true);
      }
      _showBackendFieldErrors(controller);
      return;
    }
    _password.clear();
    _formKey = GlobalKey<FormState>();
    _returningFromRegistration = false;
    _loginFailedAfterRegistration = false;
    _passwordVisible = false;
  }

  bool _validateCredentials(AccountController controller) {
    final valid = _formKey.currentState?.validate() ?? false;
    if (!valid) _focusFirstInvalid(controller);
    return valid;
  }

  void _showBackendFieldErrors(AccountController controller) {
    _formKey.currentState?.validate();
    _focusFirstInvalid(controller);
  }

  void _focusFirstInvalid(AccountController controller) {
    if (_emailError(_email.text, controller.fieldError('email')) != null) {
      _emailFocus.requestFocus();
    } else {
      _passwordFocus.requestFocus();
    }
  }

  void _returnToSignIn() {
    setState(() {
      _registrationAccepted = false;
      _returningFromRegistration = true;
      _loginFailedAfterRegistration = false;
      _formKey = GlobalKey<FormState>();
    });
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _passwordFocus.requestFocus();
    });
  }

  Widget _signedIn(AccountController controller) {
    final user = controller.user!;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _AccountCard(
          title: user.email,
          icon: Icons.person_outline,
          child: Wrap(
            spacing: 12,
            runSpacing: 12,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Chip(label: const Text('Signed in')),
              OutlinedButton.icon(
                key: const Key('account-logout'),
                onPressed: controller.busy ? null : controller.logout,
                icon: const Icon(Icons.logout),
                label: const Text('Log out'),
              ),
            ],
          ),
        ),
        if (controller.transferCandidates.isNotEmpty) ...[
          const SizedBox(height: 16),
          _TransferCard(controller: controller),
        ],
        const SizedBox(height: 16),
        _ProgressCard(progress: controller.progress),
        const SizedBox(height: 16),
        _HistoryCard(controller: controller, items: controller.history),
        const SizedBox(height: 16),
        _AccountCard(
          title: 'Settings and privacy',
          icon: Icons.settings_outlined,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Deleting your account removes its saved analyses and learning progress. This cannot be undone.',
              ),
              const SizedBox(height: 12),
              OutlinedButton.icon(
                key: const Key('delete-account'),
                onPressed: controller.busy
                    ? null
                    : () => _confirmDelete(controller),
                icon: const Icon(Icons.delete_outline),
                label: const Text('Delete account'),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Future<void> _confirmDelete(AccountController controller) async {
    var password = '';
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Delete your account?'),
        content: TextField(
          key: const Key('delete-password'),
          onChanged: (value) => password = value,
          obscureText: true,
          decoration: const InputDecoration(labelText: 'Enter your password'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Keep account'),
          ),
          FilledButton(
            key: const Key('confirm-delete-account'),
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Delete my account'),
          ),
        ],
      ),
    );
    if (confirmed == true) await controller.deleteAccount(password);
  }

  Future<void> _resetPassword(AccountController controller) async {
    if (_returningFromRegistration) {
      setState(() {
        _returningFromRegistration = false;
        _loginFailedAfterRegistration = false;
      });
    }
    var code = '';
    var newPassword = '';
    String? newPasswordError;
    await controller.requestPasswordReset(_email.text);
    if (!mounted) return;
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          title: const Text('Enter your reset code'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                key: const Key('password-reset-code'),
                onChanged: (value) => code = value,
                decoration: const InputDecoration(labelText: 'One-time code'),
              ),
              TextField(
                key: const Key('password-reset-new-password'),
                onChanged: (value) => newPassword = value,
                obscureText: true,
                maxLength: 256,
                decoration: InputDecoration(
                  labelText: 'New password',
                  helperText:
                      'Use at least 8 characters. A longer password or passphrase is stronger.',
                  errorText: newPasswordError,
                ),
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Cancel'),
            ),
            FilledButton(
              key: const Key('password-reset-update'),
              onPressed: () {
                final error = _passwordError(newPassword, null);
                if (error != null) {
                  setDialogState(() => newPasswordError = error);
                  return;
                }
                Navigator.pop(context, true);
              },
              child: const Text('Update password'),
            ),
          ],
        ),
      ),
    );
    if (confirmed == true) {
      await controller.completePasswordReset(code, newPassword);
    }
  }
}

class _RegistrationConfirmation extends StatelessWidget {
  const _RegistrationConfirmation({required this.onReturnToSignIn});

  final VoidCallback onReturnToSignIn;

  @override
  Widget build(BuildContext context) => Semantics(
    key: const Key('registration-confirmation'),
    liveRegion: true,
    container: true,
    label: 'Account request accepted. Continue to sign in.',
    child: Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.green.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.green),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Continue to sign in',
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          const Text(
            'For privacy, account creation always returns the same response. '
            'If this email was new, the account is ready. Your password was '
            'cleared from this screen and was not saved in the app.',
          ),
          const SizedBox(height: 8),
          const Text(
            'Choose Go to sign in, then enter the exact same email and password. '
            'If you used this email before, creating another account does not '
            'replace its password; use Forgot password instead.',
          ),
          const SizedBox(height: 12),
          FilledButton(
            key: const Key('return-to-sign-in'),
            onPressed: onReturnToSignIn,
            child: const Text('Go to sign in'),
          ),
        ],
      ),
    ),
  );
}

class _SignInAfterRegistrationNotice extends StatelessWidget {
  const _SignInAfterRegistrationNotice({
    required this.loginFailed,
    required this.onResetPassword,
  });

  final bool loginFailed;
  final VoidCallback onResetPassword;

  @override
  Widget build(BuildContext context) => Semantics(
    key: const Key('sign-in-after-registration'),
    container: true,
    child: Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.blue.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppColors.blue),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            loginFailed
                ? 'That password did not work'
                : 'Sign in with the password you chose',
            style: Theme.of(
              context,
            ).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 6),
          Text(
            loginFailed
                ? 'This email may already have had an account. Creating an '
                      'account again never replaces its password. Reset the '
                      'password to regain access.'
                : 'Your password was cleared after the account request. If '
                      'this email already had an account, use its existing '
                      'password or reset it.',
          ),
          if (loginFailed) ...[
            const SizedBox(height: 10),
            OutlinedButton.icon(
              key: const Key('reset-after-registration'),
              onPressed: onResetPassword,
              icon: const Icon(Icons.lock_reset_outlined),
              label: const Text('Reset password'),
            ),
          ],
        ],
      ),
    ),
  );
}

class _TransferCard extends StatelessWidget {
  const _TransferCard({required this.controller});

  final AccountController controller;

  @override
  Widget build(BuildContext context) {
    return _AccountCard(
      title: 'Choose anonymous activity to save',
      icon: Icons.move_to_inbox_outlined,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text('Nothing is selected automatically.'),
          const SizedBox(height: 8),
          for (final item in controller.transferCandidates)
            Material(
              color: Colors.transparent,
              child: CheckboxListTile(
                value: controller.selectedTransferIds.contains(item.analysisId),
                onChanged: (selected) => controller.setTransferSelected(
                  item.analysisId,
                  selected ?? false,
                ),
                title: Text('${_label(item.inputType)} analysis'),
                subtitle: Text(_formatDate(item.createdAt)),
                controlAffinity: ListTileControlAffinity.leading,
              ),
            ),
          FilledButton(
            key: const Key('transfer-selected'),
            onPressed: controller.busy || controller.selectedTransferIds.isEmpty
                ? null
                : controller.transferSelected,
            child: const Text('Save selected activity'),
          ),
        ],
      ),
    );
  }
}

class _ProgressCard extends StatelessWidget {
  const _ProgressCard({required this.progress});

  final ProgressSummary? progress;

  @override
  Widget build(BuildContext context) {
    final value = progress;
    return _AccountCard(
      title: 'Learning progress',
      icon: Icons.insights_outlined,
      child: value == null || value.totalAttempts == 0
          ? const Text('Complete a Knowledge Check to begin tracking topics.')
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${value.correctAttempts} of ${value.totalAttempts} answered correctly across ${value.topicsStarted} topics.',
                ),
                const SizedBox(height: 12),
                for (final topic in value.topics)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Text(
                      '${_label(topic.conceptId)}: ${topic.correctAttempts}/${topic.attempts}',
                    ),
                  ),
              ],
            ),
    );
  }
}

class _HistoryCard extends StatelessWidget {
  const _HistoryCard({required this.controller, required this.items});

  final AccountController controller;
  final List<AnalysisHistoryItem> items;

  @override
  Widget build(BuildContext context) {
    return _AccountCard(
      title: 'Saved analysis history',
      icon: Icons.history,
      child: items.isEmpty
          ? const Text('No analyses have been saved yet.')
          : Column(
              children: [
                for (final item in items)
                  Material(
                    color: Colors.transparent,
                    child: ListTile(
                      leading: const Icon(Icons.shield_outlined),
                      title: Text(
                        '${_label(item.inputType)} · ${_label(item.risk ?? 'no score')}',
                      ),
                      subtitle: Text(
                        '${_formatDate(item.createdAt)} · Confidence: ${_label(item.confidence ?? 'unavailable')}',
                      ),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => openSavedAnalysisDialog(
                        context,
                        controller,
                        item.analysisId,
                      ),
                    ),
                  ),
              ],
            ),
    );
  }
}

class _AccountCard extends StatelessWidget {
  const _AccountCard({
    required this.title,
    required this.icon,
    required this.child,
  });

  final String title;
  final IconData icon;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: AppColors.raisedSurface,
        borderRadius: BorderRadius.circular(22),
        border: Border.all(color: AppColors.blue.withValues(alpha: 0.5)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Icon(icon, color: AppColors.blue),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  title,
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700),
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          child,
        ],
      ),
    );
  }
}

class _Notice extends StatelessWidget {
  const _Notice({required this.text, required this.color});

  final String text;
  final Color color;

  @override
  Widget build(BuildContext context) => Semantics(
    liveRegion: true,
    label: text,
    child: Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: color),
      ),
      child: Text(text),
    ),
  );
}

String _label(String value) => value
    .split('_')
    .map(
      (word) =>
          word.isEmpty ? word : '${word[0].toUpperCase()}${word.substring(1)}',
    )
    .join(' ');

String _formatDate(DateTime value) =>
    '${value.toLocal().year}-${value.toLocal().month.toString().padLeft(2, '0')}-${value.toLocal().day.toString().padLeft(2, '0')}';

String? _emailError(String value, String? backendError) {
  if (backendError != null) return backendError;
  final email = value.trim();
  if (email.isEmpty) return 'Enter your email address.';
  if (email.runes.length > 320 || email.split('@').length != 2) {
    return 'Enter a valid email address.';
  }
  final parts = email.split('@');
  final local = parts.first;
  final domain = parts.last;
  if (local.isEmpty ||
      local.runes.length > 64 ||
      local.startsWith('.') ||
      local.endsWith('.') ||
      local.contains('..') ||
      domain.isEmpty ||
      domain.endsWith('.') ||
      email.runes.any((rune) => rune < 32) ||
      email.contains(RegExp(r'\s')) ||
      local.contains(RegExp(r'["(),:;<>\[\\\]]'))) {
    return 'Enter a valid email address.';
  }
  return null;
}

String? _passwordError(String value, String? backendError) {
  if (backendError != null) return backendError;
  final characterCount = value.runes.length;
  if (characterCount < 8) {
    return 'Use at least 8 characters.';
  }
  if (characterCount > 256) {
    return 'Use no more than 256 characters.';
  }
  if (utf8.encode(value).length > 1024) {
    return 'Use no more than 1,024 UTF-8 bytes.';
  }
  return null;
}
