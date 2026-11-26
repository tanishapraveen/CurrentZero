import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';

class LearningStageTransition extends StatelessWidget {
  const LearningStageTransition({
    required this.stageKey,
    required this.child,
    super.key,
  });

  final Object stageKey;
  final Widget child;

  @override
  Widget build(BuildContext context) => AnimatedSwitcher(
    duration: AppMotion.duration(context, AppMotion.explanatory),
    switchInCurve: AppMotion.curve,
    switchOutCurve: Curves.easeInCubic,
    transitionBuilder: (child, animation) {
      if (MediaQuery.disableAnimationsOf(context)) return child;
      return FadeTransition(
        opacity: animation,
        child: SlideTransition(
          position: Tween<Offset>(
            begin: const Offset(0.035, 0),
            end: Offset.zero,
          ).animate(CurvedAnimation(parent: animation, curve: AppMotion.curve)),
          child: child,
        ),
      );
    },
    child: KeyedSubtree(key: ValueKey(stageKey), child: child),
  );
}

class LearningReveal extends StatelessWidget {
  const LearningReveal({required this.visible, required this.child, super.key});

  final bool visible;
  final Widget child;

  @override
  Widget build(BuildContext context) => AnimatedSwitcher(
    duration: AppMotion.duration(context, AppMotion.standard),
    switchInCurve: AppMotion.curve,
    child: visible
        ? KeyedSubtree(key: const ValueKey('visible'), child: child)
        : const SizedBox.shrink(key: ValueKey('hidden')),
  );
}

class LearningAttentionSurface extends StatelessWidget {
  const LearningAttentionSurface({
    required this.active,
    required this.color,
    required this.child,
    this.padding = const EdgeInsets.all(AppSpacing.md),
    super.key,
  });

  final bool active;
  final Color color;
  final Widget child;
  final EdgeInsetsGeometry padding;

  @override
  Widget build(BuildContext context) => AnimatedScale(
    scale: active && !MediaQuery.disableAnimationsOf(context) ? 1.015 : 1,
    duration: AppMotion.duration(context, AppMotion.fast),
    curve: AppMotion.curve,
    child: AnimatedContainer(
      duration: AppMotion.duration(context, AppMotion.standard),
      curve: AppMotion.curve,
      padding: padding,
      decoration: BoxDecoration(
        color: active ? color.withValues(alpha: 0.13) : AppColors.surfaceInset,
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(
          color: active ? color : AppColors.subtleBorder,
          width: active ? 2 : 1,
        ),
        boxShadow: active && !MediaQuery.disableAnimationsOf(context)
            ? [BoxShadow(color: color.withValues(alpha: 0.15), blurRadius: 18)]
            : const [],
      ),
      child: child,
    ),
  );
}
