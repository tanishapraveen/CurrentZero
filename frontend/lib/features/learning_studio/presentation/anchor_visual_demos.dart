import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import 'professional_character.dart';

class SocialPressureDemo extends StatefulWidget {
  const SocialPressureDemo({super.key});

  @override
  State<SocialPressureDemo> createState() => _SocialPressureDemoState();
}

class _SocialPressureDemoState extends State<SocialPressureDemo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 9600),
  );
  var _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
    } else if (!_started) {
      _started = true;
      _controller.forward();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _replay() {
    if (!MediaQuery.disableAnimationsOf(context)) {
      _controller.forward(from: 0);
    }
  }

  @override
  Widget build(BuildContext context) => Semantics(
    container: true,
    label:
        'Social engineering story. A person receives an urgent account message. The countdown pulls attention toward one action and makes other choices fade. The person pauses, the pressure loses power, and trusted verification choices return.',
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final narrow = constraints.maxWidth < 560;
            return SizedBox(
              key: const Key('social-pressure-animation'),
              height: narrow ? 740 : 430,
              child: ExcludeSemantics(
                child: AnimatedBuilder(
                  animation: _controller,
                  builder: (context, _) {
                    final value = _controller.value;
                    final messageIn = Curves.easeOutBack
                        .transform(_interval(value, 0.02, 0.17))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final pressure = Curves.easeInOut.transform(
                      _interval(value, 0.2, 0.43),
                    );
                    final pause = Curves.easeOutBack
                        .transform(_interval(value, 0.52, 0.7))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final safeRoute = Curves.easeOut.transform(
                      _interval(value, 0.77, 0.94),
                    );
                    final attention = pressure * (1 - pause);
                    final alternatives = math.max(1 - pressure, pause);
                    return Stack(
                      clipBehavior: Clip.none,
                      children: [
                        Positioned(
                          left: narrow ? 8 : 18 + (1 - messageIn) * 80,
                          right: narrow ? 8 : constraints.maxWidth * 0.55,
                          top: narrow ? 52 : 62,
                          child: Opacity(
                            opacity: messageIn,
                            child: _UrgentPhone(
                              pressure: attention,
                              countdown: pressure < 0.75 ? '10:00' : '09:41',
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? constraints.maxWidth / 2 - 71 : null,
                          right: narrow ? null : constraints.maxWidth * 0.08,
                          top: narrow ? 270 : 54,
                          child: _LearnerFigure(
                            key: const Key('social-learner-figure'),
                            concern: pressure,
                            stopGesture: pause,
                            caption: pause > 0.65
                                ? '“I can pause.”'
                                : pressure > 0.6
                                ? '“I have to act now!”'
                                : 'Reading the message',
                            accent: pause > 0.55
                                ? AppColors.protective
                                : pressure > 0.55
                                ? AppColors.caution
                                : AppColors.action,
                          ),
                        ),
                        Positioned(
                          left: narrow
                              ? constraints.maxWidth / 2 - 22
                              : constraints.maxWidth * 0.37,
                          top: narrow ? 228 : 118,
                          child: Opacity(
                            opacity: attention,
                            child: Transform.translate(
                              offset: Offset(attention * 12, 0),
                              child: const Icon(
                                Icons.double_arrow_rounded,
                                size: 44,
                                color: AppColors.caution,
                              ),
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 6 : constraints.maxWidth * 0.22,
                          right: narrow ? 6 : constraints.maxWidth * 0.16,
                          top: narrow ? 442 : 215,
                          child: _ChoiceRoutes(
                            pressure: attention,
                            alternatives: alternatives,
                          ),
                        ),
                        Positioned(
                          left: narrow ? 32 : constraints.maxWidth * 0.35,
                          right: narrow ? 32 : constraints.maxWidth * 0.22,
                          top: narrow ? 538 : 290,
                          child: Opacity(
                            opacity: pause,
                            child: _ActionCaption(
                              icon: Icons.pause_circle_outline,
                              color: AppColors.protective,
                              text: 'A pause brings the hidden choices back.',
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 18 : constraints.maxWidth * 0.36,
                          right: narrow ? 18 : constraints.maxWidth * 0.08,
                          top: narrow ? 602 : 335,
                          child: Opacity(
                            opacity: safeRoute,
                            child: const _ActionCaption(
                              icon: Icons.open_in_new,
                              color: AppColors.protective,
                              text:
                                  'Leave the message and open the school portal yourself.',
                            ),
                          ),
                        ),
                        Positioned(
                          left: 4,
                          right: 4,
                          bottom: 0,
                          child: _StoryProgress(
                            key: const Key('social-story-progress'),
                            value: value,
                            labels: const [
                              'Message',
                              'Pressure',
                              'Pause',
                              'Verify',
                            ],
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
            );
          },
        ),
        const SizedBox(height: AppSpacing.md),
        const _TeachingPoint(
          icon: Icons.psychology_alt_outlined,
          color: AppColors.learning,
          title: 'What this teaches',
          body:
              'Pressure makes the message\'s button feel like the only choice. Pausing restores the choices the message tried to hide, including opening a trusted route yourself.',
        ),
        _ReplayButton(onPressed: _replay),
      ],
    ),
  );
}

class UrlOwnershipDemo extends StatefulWidget {
  const UrlOwnershipDemo({super.key});

  @override
  State<UrlOwnershipDemo> createState() => _UrlOwnershipDemoState();
}

class _UrlOwnershipDemoState extends State<UrlOwnershipDemo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 10400),
  );
  var _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
    } else if (!_started) {
      _started = true;
      _controller.forward();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _replay() {
    if (!MediaQuery.disableAnimationsOf(context)) {
      _controller.forward(from: 0);
    }
  }

  @override
  Widget build(BuildContext context) => Semantics(
    container: true,
    label:
        'URL deception visual. A familiar name pulls a person toward a sign-in form, but the registered domain shows that a different site would receive the password. Checking the owner stops the password before it leaves and redirects the person to a site they open themselves.',
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final narrow = constraints.maxWidth < 560;
            return SizedBox(
              key: const Key('url-teaching-animation'),
              height: narrow ? 590 : 435,
              child: ExcludeSemantics(
                child: AnimatedBuilder(
                  animation: _controller,
                  builder: (context, _) {
                    final value = _controller.value;
                    final lure = Curves.easeOutBack
                        .transform(_interval(value, 0.02, 0.15))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final cursorTravel = Curves.easeInOut.transform(
                      _interval(value, 0.16, 0.3),
                    );
                    final browserReveal = Curves.easeOut.transform(
                      _interval(value, 0.22, 0.36),
                    );
                    final credentialTravel = Curves.easeInOut.transform(
                      _interval(value, 0.32, 0.5),
                    );
                    final ownerReveal = Curves.easeOutBack
                        .transform(_interval(value, 0.55, 0.7))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final stop = Curves.easeOutBack
                        .transform(_interval(value, 0.72, 0.82))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final reaction = Curves.easeOutBack
                        .transform(_interval(value, 0.78, 0.9))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final safeRoute = Curves.easeOut.transform(
                      _interval(value, 0.88, 1),
                    );

                    final start = narrow
                        ? const Offset(52, 330)
                        : Offset(constraints.maxWidth * 0.28, 205);
                    final end = narrow
                        ? Offset(constraints.maxWidth - 82, 330)
                        : Offset(constraints.maxWidth * 0.73, 205);
                    final credentialPosition = Offset.lerp(
                      start,
                      end,
                      credentialTravel * (1 - stop * 0.35),
                    )!;

                    return Stack(
                      clipBehavior: Clip.none,
                      children: [
                        Positioned(
                          left: narrow ? 8 : 14,
                          right: narrow ? 8 : constraints.maxWidth * 0.62,
                          top: 38,
                          child: Opacity(
                            opacity: lure,
                            child: Transform.scale(
                              alignment: Alignment.topLeft,
                              scale: 0.9 + lure * 0.1,
                              child: const _DemoPanel(
                                color: AppColors.learning,
                                icon: Icons.mark_email_unread_outlined,
                                title: 'Example Support',
                                body: 'Sign in now to keep your account open',
                                emphasized: true,
                              ),
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 8 : constraints.maxWidth * 0.41,
                          right: 8,
                          top: narrow ? 150 : 38,
                          child: Opacity(
                            opacity: browserReveal,
                            child: _UrlTrapBrowser(
                              ownerReveal: ownerReveal,
                              stopped: stop > 0.55,
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow
                              ? constraints.maxWidth - 74
                              : constraints.maxWidth *
                                    (0.28 + cursorTravel * 0.17),
                          top: narrow ? 120 + cursorTravel * 30 : 122,
                          child: Opacity(
                            opacity:
                                _interval(value, 0.12, 0.22) *
                                (1 - _interval(value, 0.42, 0.5)),
                            child: Transform.rotate(
                              angle: -0.22,
                              child: const Icon(
                                Icons.touch_app_outlined,
                                size: 38,
                                color: AppColors.caution,
                              ),
                            ),
                          ),
                        ),
                        Positioned(
                          left: credentialPosition.dx,
                          top: credentialPosition.dy,
                          child: Opacity(
                            opacity: _interval(value, 0.32, 0.42),
                            child: const _CredentialToken(),
                          ),
                        ),
                        Positioned(
                          left: narrow
                              ? constraints.maxWidth - 112
                              : constraints.maxWidth * 0.63,
                          top: narrow ? 309 : 183,
                          child: Opacity(
                            opacity: stop,
                            child: Transform.scale(
                              scale: 0.72 + stop * 0.28,
                              child: const _StopBarrier(),
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 2 : 18,
                          bottom: narrow ? 58 : 48,
                          child: _LearnerFigure(
                            key: const Key('url-learner-figure'),
                            concern: reaction,
                            stopGesture: stop,
                            caption: reaction > 0.55
                                ? '“Wait—that is the wrong owner.”'
                                : '“Example” looks familiar',
                            accent: reaction > 0.55
                                ? AppColors.protective
                                : AppColors.caution,
                          ),
                        ),
                        Positioned(
                          left: narrow
                              ? 74 + ownerReveal * 86
                              : constraints.maxWidth *
                                    (0.47 + ownerReveal * 0.22),
                          top: narrow ? 182 : 73,
                          child: Opacity(
                            opacity:
                                _interval(value, 0.5, 0.58) *
                                (1 - _interval(value, 0.74, 0.8)),
                            child: Transform.rotate(
                              angle: -0.18,
                              child: const Icon(
                                Icons.manage_search_rounded,
                                size: 42,
                                color: AppColors.protective,
                              ),
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 142 : constraints.maxWidth * 0.42,
                          right: 8,
                          bottom: narrow ? 68 : 58,
                          child: Opacity(
                            opacity: safeRoute,
                            child: const _SafeUrlRoute(),
                          ),
                        ),
                        Positioned(
                          left: 4,
                          right: 4,
                          bottom: 0,
                          child: _StoryProgress(
                            key: const Key('url-story-progress'),
                            value: value,
                            labels: const ['Notice', 'Follow', 'Check', 'Stop'],
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
            );
          },
        ),
        const SizedBox(height: AppSpacing.md),
        const _TeachingPoint(
          key: Key('url-owner-teaching-point'),
          icon: Icons.manage_search_outlined,
          color: AppColors.protective,
          title: 'The owner clue changes the decision',
          body:
              'The familiar words pull attention toward the sign-in form. But security-check.invalid is the registered domain, so that site—not Example Support—would receive anything entered there. Checking the owner stops the handoff before a password leaves your control.',
        ),
        _ReplayButton(onPressed: _replay),
      ],
    ),
  );
}

class _UrlTrapBrowser extends StatelessWidget {
  const _UrlTrapBrowser({required this.ownerReveal, required this.stopped});

  final double ownerReveal;
  final bool stopped;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.surfaceRaised,
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(
        color: ownerReveal > 0.5
            ? AppColors.destructive
            : AppColors.subtleBorder,
        width: ownerReveal > 0.5 ? 2 : 1,
      ),
      boxShadow: [
        BoxShadow(
          color:
              (ownerReveal > 0.5 ? AppColors.destructive : AppColors.learning)
                  .withValues(alpha: 0.16),
          blurRadius: 18,
        ),
      ],
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            for (final color in const [
              AppColors.destructive,
              AppColors.caution,
              AppColors.protective,
            ]) ...[
              Container(
                width: 7,
                height: 7,
                decoration: BoxDecoration(color: color, shape: BoxShape.circle),
              ),
              const SizedBox(width: 4),
            ],
            const Spacer(),
            Icon(
              stopped ? Icons.gpp_bad_outlined : Icons.lock_outline,
              size: 16,
              color: stopped ? AppColors.destructive : AppColors.textMuted,
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.sm),
        Container(
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.sm,
            vertical: AppSpacing.xs,
          ),
          decoration: BoxDecoration(
            color: AppColors.surfaceInteractive,
            borderRadius: BorderRadius.circular(AppRadii.control),
          ),
          child: FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Text.rich(
              TextSpan(
                style: const TextStyle(
                  fontFamily: 'monospace',
                  fontSize: 12,
                  color: AppColors.textSecondary,
                ),
                children: [
                  const TextSpan(text: 'support.example.com.'),
                  TextSpan(
                    text: 'security-check.invalid',
                    style: TextStyle(
                      color: Color.lerp(
                        AppColors.textSecondary,
                        AppColors.destructive,
                        ownerReveal,
                      ),
                      fontWeight: FontWeight.w900,
                      backgroundColor: AppColors.destructive.withValues(
                        alpha: ownerReveal * 0.18,
                      ),
                    ),
                  ),
                  const TextSpan(text: '/account'),
                ],
              ),
            ),
          ),
        ),
        const SizedBox(height: AppSpacing.sm),
        Row(
          children: [
            Expanded(
              child: Container(
                height: 30,
                alignment: Alignment.centerLeft,
                padding: const EdgeInsets.symmetric(horizontal: AppSpacing.sm),
                decoration: BoxDecoration(
                  color: AppColors.surfaceInteractive,
                  borderRadius: BorderRadius.circular(AppRadii.control),
                ),
                child: const Text(
                  'Password  ••••••••',
                  style: TextStyle(fontSize: 11, color: AppColors.textMuted),
                ),
              ),
            ),
            const SizedBox(width: AppSpacing.xs),
            Container(
              padding: const EdgeInsets.symmetric(
                horizontal: AppSpacing.sm,
                vertical: AppSpacing.xs,
              ),
              decoration: BoxDecoration(
                color: AppColors.action.withValues(alpha: 0.18),
                borderRadius: BorderRadius.circular(AppRadii.control),
              ),
              child: const Text(
                'Sign in',
                style: TextStyle(fontSize: 11, fontWeight: FontWeight.w900),
              ),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.xs),
        Opacity(
          opacity: ownerReveal,
          child: const Row(
            children: [
              Icon(
                Icons.location_city_outlined,
                size: 16,
                color: AppColors.destructive,
              ),
              SizedBox(width: 5),
              Expanded(
                child: Text(
                  'This different site would receive the password',
                  style: TextStyle(
                    color: AppColors.destructive,
                    fontSize: 11,
                    fontWeight: FontWeight.w900,
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _CredentialToken extends StatelessWidget {
  const _CredentialToken();

  @override
  Widget build(BuildContext context) => Container(
    key: const Key('url-credential-token'),
    padding: const EdgeInsets.symmetric(
      horizontal: AppSpacing.sm,
      vertical: AppSpacing.xs,
    ),
    decoration: BoxDecoration(
      color: AppColors.caution.withValues(alpha: 0.16),
      borderRadius: BorderRadius.circular(AppRadii.pill),
      border: Border.all(color: AppColors.caution),
    ),
    child: const Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(Icons.key_outlined, size: 16, color: AppColors.caution),
        SizedBox(width: 4),
        Text(
          'your password',
          style: TextStyle(fontSize: 10, fontWeight: FontWeight.w900),
        ),
      ],
    ),
  );
}

class _StopBarrier extends StatelessWidget {
  const _StopBarrier();

  @override
  Widget build(BuildContext context) => Container(
    key: const Key('url-stop-barrier'),
    width: 42,
    height: 58,
    decoration: BoxDecoration(
      color: AppColors.protective.withValues(alpha: 0.18),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.protective, width: 2),
    ),
    child: const Icon(Icons.pan_tool_alt_outlined, color: AppColors.protective),
  );
}

class _SafeUrlRoute extends StatelessWidget {
  const _SafeUrlRoute();

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.protective.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.protective),
    ),
    child: const Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(Icons.keyboard_alt_outlined, color: AppColors.protective),
        SizedBox(width: AppSpacing.sm),
        Flexible(
          child: Text(
            'Open the real site yourself',
            style: TextStyle(fontSize: 11, fontWeight: FontWeight.w900),
          ),
        ),
      ],
    ),
  );
}

class SupplyImpactDemo extends StatefulWidget {
  const SupplyImpactDemo({super.key});

  @override
  State<SupplyImpactDemo> createState() => _SupplyImpactDemoState();
}

class _SupplyImpactDemoState extends State<SupplyImpactDemo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 10200),
  );
  var _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
    } else if (!_started) {
      _started = true;
      _controller.forward();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _replay() {
    if (!MediaQuery.disableAnimationsOf(context)) {
      _controller.forward(from: 0);
    }
  }

  @override
  Widget build(BuildContext context) => Semantics(
    container: true,
    label:
        'Supply-chain story. A trusted vendor prepares a normal-looking update. It travels into a work computer, where a hidden change activates. The computer warns, work stops, files may lock, alerts appear, and the person reacts. The same supplier can reach several customers.',
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final narrow = constraints.maxWidth < 560;
            return SizedBox(
              key: const Key('supply-impact-animation'),
              height: narrow ? 620 : 455,
              child: ExcludeSemantics(
                child: AnimatedBuilder(
                  animation: _controller,
                  builder: (context, _) {
                    final value = _controller.value;
                    final sourceIn = Curves.easeOutBack
                        .transform(_interval(value, 0.02, 0.15))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final travel = Curves.easeInOut.transform(
                      _interval(value, 0.18, 0.38),
                    );
                    final hiddenChange = Curves.easeOutBack
                        .transform(_interval(value, 0.43, 0.57))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final warning = Curves.easeOutBack
                        .transform(_interval(value, 0.6, 0.72))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final effects = Curves.easeOut.transform(
                      _interval(value, 0.72, 0.88),
                    );
                    final reaction = Curves.easeOutBack
                        .transform(_interval(value, 0.72, 0.88))
                        .clamp(0.0, 1.0)
                        .toDouble();
                    final spread = Curves.easeOut.transform(
                      _interval(value, 0.8, 0.95),
                    );
                    final start = narrow
                        ? const Offset(58, 115)
                        : Offset(constraints.maxWidth * 0.16, 126);
                    final end = narrow
                        ? Offset(constraints.maxWidth - 82, 236)
                        : Offset(constraints.maxWidth * 0.58, 126);
                    final packet = Offset.lerp(start, end, travel)!;
                    return Stack(
                      clipBehavior: Clip.none,
                      children: [
                        Positioned(
                          left: narrow ? 18 : constraints.maxWidth * 0.08,
                          top: 48,
                          child: Opacity(
                            opacity: sourceIn,
                            child: Transform.scale(
                              scale: 0.86 + sourceIn * 0.14,
                              child: const _VendorSource(),
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 16 : constraints.maxWidth * 0.42,
                          top: narrow ? 176 : 58,
                          child: _WorkComputerScene(
                            hiddenChange: hiddenChange,
                            warning: warning,
                          ),
                        ),
                        Positioned(
                          left: packet.dx,
                          top: packet.dy,
                          child: Transform.rotate(
                            angle: travel * math.pi * 2,
                            child: const _UpdatePacket(),
                          ),
                        ),
                        Positioned(
                          left: narrow
                              ? constraints.maxWidth - 118
                              : constraints.maxWidth * 0.57,
                          top: narrow ? 238 : 124,
                          child: Opacity(
                            opacity: hiddenChange,
                            child: Transform.scale(
                              scale: 0.7 + hiddenChange * 0.3,
                              child: const _HiddenChange(),
                            ),
                          ),
                        ),
                        Positioned(
                          right: narrow ? 8 : constraints.maxWidth * 0.06,
                          top: narrow ? 328 : 62,
                          child: _LearnerFigure(
                            key: const Key('supply-learner-figure'),
                            concern: reaction,
                            stopGesture: 0,
                            caption: reaction > 0.55
                                ? '“Why did my work stop?”'
                                : 'Working normally',
                            accent: reaction > 0.55
                                ? AppColors.caution
                                : AppColors.action,
                          ),
                        ),
                        Positioned(
                          left: narrow ? 12 : constraints.maxWidth * 0.28,
                          right: narrow ? 12 : constraints.maxWidth * 0.22,
                          top: narrow ? 438 : 270,
                          child: Opacity(
                            opacity: effects,
                            child: Wrap(
                              alignment: WrapAlignment.center,
                              spacing: AppSpacing.sm,
                              runSpacing: AppSpacing.xs,
                              children: const [
                                _EffectChip(
                                  icon: Icons.work_off_outlined,
                                  label: 'Work stops',
                                ),
                                _EffectChip(
                                  icon: Icons.lock_outline,
                                  label: 'Files may lock',
                                ),
                                _EffectChip(
                                  icon: Icons.notification_important_outlined,
                                  label: 'Alerts appear',
                                ),
                              ],
                            ),
                          ),
                        ),
                        Positioned(
                          left: narrow ? 22 : constraints.maxWidth * 0.3,
                          right: narrow ? 22 : constraints.maxWidth * 0.18,
                          top: narrow ? 500 : 330,
                          child: Opacity(
                            opacity: spread,
                            child: const _CustomerSpread(),
                          ),
                        ),
                        Positioned(
                          left: 4,
                          right: 4,
                          bottom: 0,
                          child: _StoryProgress(
                            key: const Key('supply-story-progress'),
                            value: value,
                            labels: const [
                              'Trusted source',
                              'Update arrives',
                              'Hidden change',
                              'Impact',
                            ],
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
            );
          },
        ),
        const SizedBox(height: AppSpacing.md),
        const _TeachingPoint(
          icon: Icons.account_tree_outlined,
          color: AppColors.caution,
          title: 'The problem arrives inside something trusted',
          body:
              'The person did not choose a strange download. A supplier they trusted delivered the update. The same supplier may reach many customers.',
        ),
        _ReplayButton(onPressed: _replay),
      ],
    ),
  );
}

class _DemoPanel extends StatelessWidget {
  const _DemoPanel({
    required this.color,
    required this.icon,
    required this.title,
    required this.body,
    required this.emphasized,
  });

  final Color color;
  final IconData icon;
  final String title;
  final String body;
  final bool emphasized;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: color.withValues(alpha: emphasized ? 0.18 : 0.09),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: color, width: emphasized ? 2 : 1),
      boxShadow: emphasized
          ? [BoxShadow(color: color.withValues(alpha: 0.18), blurRadius: 18)]
          : const [],
    ),
    child: Row(
      children: [
        Icon(icon, color: color),
        const SizedBox(width: AppSpacing.sm),
        Flexible(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: const TextStyle(fontWeight: FontWeight.w900)),
              const SizedBox(height: 2),
              Text(
                body,
                style: const TextStyle(
                  color: AppColors.textSecondary,
                  fontSize: 12,
                ),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _LearnerFigure extends StatelessWidget {
  const _LearnerFigure({
    required this.concern,
    required this.stopGesture,
    required this.caption,
    required this.accent,
    super.key,
  });

  final double concern;
  final double stopGesture;
  final String caption;
  final Color accent;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 142,
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        CustomPaint(
          size: const Size(96, 118),
          painter: _LearnerPainter(
            concern: concern,
            stopGesture: stopGesture,
            accent: accent,
          ),
        ),
        const SizedBox(height: 2),
        Text(
          caption,
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
          textAlign: TextAlign.center,
          style: TextStyle(
            color: accent,
            fontSize: 11,
            fontWeight: FontWeight.w900,
          ),
        ),
      ],
    ),
  );
}

class _LearnerPainter extends CustomPainter {
  const _LearnerPainter({
    required this.concern,
    required this.stopGesture,
    required this.accent,
  });

  final double concern;
  final double stopGesture;
  final Color accent;

  @override
  void paint(Canvas canvas, Size size) {
    paintProfessionalCharacter(
      canvas,
      Offset(size.width * 0.5, size.height - 2),
      scale: 0.64,
      variant: 2,
      accent: accent,
      emotion: concern > 0.62
          ? CharacterEmotion.surprised
          : concern > 0.32
          ? CharacterEmotion.concerned
          : stopGesture > 0.55
          ? CharacterEmotion.relieved
          : CharacterEmotion.focused,
      pose: stopGesture > 0.45 ? CharacterPose.stop : CharacterPose.phone,
    );
  }

  @override
  bool shouldRepaint(covariant _LearnerPainter oldDelegate) =>
      oldDelegate.concern != concern ||
      oldDelegate.stopGesture != stopGesture ||
      oldDelegate.accent != accent;
}

class _UrgentPhone extends StatelessWidget {
  const _UrgentPhone({required this.pressure, required this.countdown});

  final double pressure;
  final String countdown;

  @override
  Widget build(BuildContext context) => Container(
    key: const Key('social-message-phone'),
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.surfaceRaised,
      borderRadius: BorderRadius.circular(24),
      border: Border.all(
        color: Color.lerp(
          AppColors.strongBorder,
          AppColors.destructive,
          pressure,
        )!,
        width: 2,
      ),
      boxShadow: [
        BoxShadow(
          color: AppColors.destructive.withValues(alpha: pressure * 0.35),
          blurRadius: 20,
        ),
      ],
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            const Icon(
              Icons.mark_unread_chat_alt_outlined,
              color: AppColors.learning,
              size: 18,
            ),
            const SizedBox(width: 5),
            const Expanded(
              child: Text(
                'School Support',
                style: TextStyle(fontSize: 11, fontWeight: FontWeight.w900),
              ),
            ),
            Text(
              countdown,
              style: const TextStyle(
                color: AppColors.destructive,
                fontSize: 12,
                fontWeight: FontWeight.w900,
              ),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.sm),
        const Text(
          'Your account will close.\nConfirm your password now.',
          style: TextStyle(fontSize: 12, height: 1.3),
        ),
        const SizedBox(height: AppSpacing.sm),
        Container(
          alignment: Alignment.center,
          padding: const EdgeInsets.symmetric(vertical: 7),
          decoration: BoxDecoration(
            color: AppColors.destructive.withValues(
              alpha: 0.14 + pressure * 0.2,
            ),
            borderRadius: BorderRadius.circular(AppRadii.control),
          ),
          child: const Text(
            'Confirm now',
            style: TextStyle(fontSize: 11, fontWeight: FontWeight.w900),
          ),
        ),
      ],
    ),
  );
}

class _ChoiceRoutes extends StatelessWidget {
  const _ChoiceRoutes({required this.pressure, required this.alternatives});

  final double pressure;
  final double alternatives;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      Expanded(
        child: _ChoiceRoute(
          icon: Icons.touch_app_outlined,
          label: 'Tap now',
          color: AppColors.destructive,
          opacity: 1,
          scale: 1 + pressure * 0.08,
        ),
      ),
      const SizedBox(width: AppSpacing.xs),
      Expanded(
        child: _ChoiceRoute(
          icon: Icons.schedule_outlined,
          label: 'Wait',
          color: AppColors.action,
          opacity: alternatives,
          scale: 1,
        ),
      ),
      const SizedBox(width: AppSpacing.xs),
      Expanded(
        child: _ChoiceRoute(
          icon: Icons.verified_user_outlined,
          label: 'Verify',
          color: AppColors.protective,
          opacity: alternatives,
          scale: 1,
        ),
      ),
    ],
  );
}

class _ChoiceRoute extends StatelessWidget {
  const _ChoiceRoute({
    required this.icon,
    required this.label,
    required this.color,
    required this.opacity,
    required this.scale,
  });

  final IconData icon;
  final String label;
  final Color color;
  final double opacity;
  final double scale;

  @override
  Widget build(BuildContext context) => Opacity(
    opacity: opacity.clamp(0.12, 1),
    child: Transform.scale(
      scale: scale,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, color: color, size: 24),
          Container(width: 2, height: 14, color: color.withValues(alpha: 0.7)),
          Text(
            label,
            style: TextStyle(
              color: color,
              fontSize: 10,
              fontWeight: FontWeight.w900,
            ),
          ),
        ],
      ),
    ),
  );
}

class _ActionCaption extends StatelessWidget {
  const _ActionCaption({
    required this.icon,
    required this.color,
    required this.text,
  });

  final IconData icon;
  final Color color;
  final String text;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisAlignment: MainAxisAlignment.center,
    children: [
      Icon(icon, color: color, size: 20),
      const SizedBox(width: AppSpacing.xs),
      Flexible(
        child: Text(
          text,
          textAlign: TextAlign.center,
          style: TextStyle(
            color: color,
            fontSize: 11,
            height: 1.25,
            fontWeight: FontWeight.w900,
          ),
        ),
      ),
    ],
  );
}

class _StoryProgress extends StatelessWidget {
  const _StoryProgress({required this.value, required this.labels, super.key});

  final double value;
  final List<String> labels;

  @override
  Widget build(BuildContext context) {
    final active = math.min(labels.length - 1, (value * labels.length).floor());
    return Row(
      children: [
        for (var i = 0; i < labels.length; i++)
          Expanded(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  height: 2,
                  color: i <= active
                      ? AppColors.learning
                      : AppColors.subtleBorder,
                ),
                const SizedBox(height: 4),
                AnimatedContainer(
                  duration: const Duration(milliseconds: 180),
                  width: i == active ? 18 : 12,
                  height: i == active ? 18 : 12,
                  decoration: BoxDecoration(
                    color: i <= active
                        ? AppColors.learning
                        : AppColors.surfaceInteractive,
                    shape: BoxShape.circle,
                    border: Border.all(
                      color: i <= active
                          ? AppColors.learning
                          : AppColors.strongBorder,
                    ),
                  ),
                ),
                const SizedBox(height: 3),
                Text(
                  labels[i],
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: i == active
                        ? AppColors.textPrimary
                        : AppColors.textMuted,
                    fontSize: 9,
                    fontWeight: i == active ? FontWeight.w900 : FontWeight.w700,
                  ),
                ),
              ],
            ),
          ),
      ],
    );
  }
}

class _VendorSource extends StatelessWidget {
  const _VendorSource();

  @override
  Widget build(BuildContext context) => const SizedBox(
    width: 132,
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        CustomPaint(size: Size(112, 78), painter: _VendorPainter()),
        Text(
          'Trusted vendor prepares an update',
          textAlign: TextAlign.center,
          style: TextStyle(
            color: AppColors.learning,
            fontSize: 11,
            fontWeight: FontWeight.w900,
          ),
        ),
      ],
    ),
  );
}

class _VendorPainter extends CustomPainter {
  const _VendorPainter();

  @override
  void paint(Canvas canvas, Size size) {
    final line = Paint()
      ..color = AppColors.learning
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..strokeJoin = StrokeJoin.round;
    final fill = Paint()..color = AppColors.learning.withValues(alpha: 0.18);
    final building = Path()
      ..moveTo(12, 68)
      ..lineTo(12, 31)
      ..lineTo(35, 18)
      ..lineTo(35, 31)
      ..lineTo(59, 18)
      ..lineTo(59, 68)
      ..close();
    canvas.drawPath(building, fill);
    canvas.drawPath(building, line);
    for (final x in [23.0, 43.0]) {
      canvas.drawRect(Rect.fromLTWH(x, 42, 8, 10), line);
    }
    canvas.drawCircle(const Offset(84, 34), 17, fill);
    canvas.drawCircle(const Offset(84, 34), 17, line);
    canvas.drawLine(const Offset(59, 48), const Offset(69, 39), line);
    canvas.drawLine(const Offset(81, 28), const Offset(87, 40), line);
    canvas.drawLine(const Offset(87, 40), const Offset(94, 27), line);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _WorkComputerScene extends StatelessWidget {
  const _WorkComputerScene({required this.hiddenChange, required this.warning});

  final double hiddenChange;
  final double warning;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 178,
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        CustomPaint(
          key: const Key('supply-work-computer'),
          size: const Size(176, 128),
          painter: _ComputerPainter(
            hiddenChange: hiddenChange,
            warning: warning,
          ),
        ),
        Text(
          warning > 0.5
              ? 'The computer warns and work stops'
              : hiddenChange > 0.5
              ? 'A hidden change activates inside'
              : 'The update enters normally',
          textAlign: TextAlign.center,
          style: TextStyle(
            color: warning > 0.5
                ? AppColors.destructive
                : hiddenChange > 0.5
                ? AppColors.caution
                : AppColors.protective,
            fontSize: 11,
            fontWeight: FontWeight.w900,
          ),
        ),
      ],
    ),
  );
}

class _ComputerPainter extends CustomPainter {
  const _ComputerPainter({required this.hiddenChange, required this.warning});

  final double hiddenChange;
  final double warning;

  @override
  void paint(Canvas canvas, Size size) {
    final screenColor = Color.lerp(
      AppColors.protective,
      AppColors.destructive,
      warning,
    )!;
    final line = Paint()
      ..color = screenColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3;
    final glow = Paint()
      ..color = screenColor.withValues(alpha: 0.12 + warning * 0.18);
    final screen = RRect.fromRectAndRadius(
      const Rect.fromLTWH(14, 8, 148, 91),
      const Radius.circular(12),
    );
    canvas.drawRRect(screen, glow);
    canvas.drawRRect(screen, line);
    canvas.drawLine(const Offset(88, 100), const Offset(88, 116), line);
    canvas.drawLine(const Offset(62, 117), const Offset(114, 117), line);
    final docPaint = Paint()
      ..color = AppColors.textSecondary.withValues(alpha: 0.7)
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;
    for (var i = 0; i < 3; i++) {
      canvas.drawLine(
        Offset(36, 32 + i * 13),
        Offset(111 - i * 7, 32 + i * 13),
        docPaint,
      );
    }
    if (hiddenChange > 0.25) {
      final bug = Paint()
        ..color = AppColors.caution.withValues(alpha: hiddenChange)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3;
      canvas.drawCircle(const Offset(127, 62), 12, bug);
      canvas.drawLine(const Offset(115, 62), const Offset(105, 56), bug);
      canvas.drawLine(const Offset(139, 62), const Offset(149, 56), bug);
      canvas.drawLine(const Offset(127, 50), const Offset(127, 74), bug);
    }
    if (warning > 0.25) {
      final warningPaint = Paint()
        ..color = AppColors.destructive.withValues(alpha: warning)
        ..strokeWidth = 5
        ..strokeCap = StrokeCap.round;
      canvas.drawLine(
        const Offset(29, 18),
        const Offset(149, 88),
        warningPaint,
      );
      canvas.drawLine(
        const Offset(149, 18),
        const Offset(29, 88),
        warningPaint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant _ComputerPainter oldDelegate) =>
      oldDelegate.hiddenChange != hiddenChange ||
      oldDelegate.warning != warning;
}

class _HiddenChange extends StatelessWidget {
  const _HiddenChange();

  @override
  Widget build(BuildContext context) => const Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      Icon(Icons.bug_report_outlined, color: AppColors.caution, size: 42),
      Text(
        'Hidden change',
        style: TextStyle(
          color: AppColors.caution,
          fontSize: 10,
          fontWeight: FontWeight.w900,
        ),
      ),
    ],
  );
}

class _CustomerSpread extends StatelessWidget {
  const _CustomerSpread();

  @override
  Widget build(BuildContext context) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          for (var i = 0; i < 3; i++) ...[
            if (i > 0)
              Container(
                width: 28,
                height: 2,
                color: AppColors.caution.withValues(alpha: 0.65),
              ),
            const Icon(
              Icons.desktop_windows_outlined,
              color: AppColors.caution,
              size: 24,
            ),
          ],
        ],
      ),
      const SizedBox(height: 3),
      const Text(
        'One supplier can reach several customers',
        textAlign: TextAlign.center,
        style: TextStyle(
          color: AppColors.caution,
          fontSize: 10,
          fontWeight: FontWeight.w900,
        ),
      ),
    ],
  );
}

class _UpdatePacket extends StatelessWidget {
  const _UpdatePacket();

  @override
  Widget build(BuildContext context) => Container(
    width: 50,
    height: 50,
    decoration: BoxDecoration(
      color: AppColors.learning,
      shape: BoxShape.circle,
      boxShadow: [
        BoxShadow(
          color: AppColors.learning.withValues(alpha: 0.4),
          blurRadius: 18,
        ),
      ],
    ),
    child: const Icon(Icons.system_update_alt, color: Colors.black),
  );
}

class _EffectChip extends StatelessWidget {
  const _EffectChip({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) => Container(
    constraints: const BoxConstraints(maxWidth: 180),
    padding: const EdgeInsets.symmetric(
      horizontal: AppSpacing.sm,
      vertical: AppSpacing.xs,
    ),
    decoration: BoxDecoration(
      color: AppColors.destructive.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(AppRadii.pill),
      border: Border.all(color: AppColors.destructive),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 16, color: AppColors.destructive),
        const SizedBox(width: 4),
        Flexible(
          child: Text(
            label,
            textAlign: TextAlign.center,
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
        ),
      ],
    ),
  );
}

class _TeachingPoint extends StatelessWidget {
  const _TeachingPoint({
    required this.icon,
    required this.color,
    required this.title,
    required this.body,
    super.key,
  });

  final IconData icon;
  final Color color;
  final String title;
  final String body;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: color.withValues(alpha: 0.1),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: color),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, color: color),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: const TextStyle(fontWeight: FontWeight.w900)),
              const SizedBox(height: 4),
              Text(body, style: const TextStyle(height: 1.35)),
            ],
          ),
        ),
      ],
    ),
  );
}

class _ReplayButton extends StatelessWidget {
  const _ReplayButton({required this.onPressed});

  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.centerRight,
    child: TextButton.icon(
      key: const Key('replay-learning-visual'),
      onPressed: onPressed,
      icon: const Icon(Icons.replay),
      label: const Text('Replay visual'),
    ),
  );
}

double _interval(double value, double start, double end) =>
    ((value - start) / (end - start)).clamp(0, 1).toDouble();
