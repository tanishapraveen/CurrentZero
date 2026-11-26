import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';

double _contrastRatio(Color first, Color second) {
  final lighter = first.computeLuminance() > second.computeLuminance()
      ? first.computeLuminance()
      : second.computeLuminance();
  final darker = first.computeLuminance() > second.computeLuminance()
      ? second.computeLuminance()
      : first.computeLuminance();
  return (lighter + 0.05) / (darker + 0.05);
}

void main() {
  test('semantic yellow combinations meet the normal-text contrast target', () {
    expect(
      _contrastRatio(AppColors.text, AppColors.cautionSurface),
      greaterThanOrEqualTo(4.5),
    );
    expect(
      _contrastRatio(AppColors.selection, AppColors.background),
      greaterThanOrEqualTo(4.5),
    );
    expect(
      _contrastRatio(AppColors.background, AppColors.selection),
      greaterThanOrEqualTo(4.5),
    );
  });

  test('focus and selection use semantic tokens while actions stay blue', () {
    final theme = AppTheme.dark;
    final focusedBorder =
        theme.inputDecorationTheme.focusedBorder! as OutlineInputBorder;
    final selectedCheckbox = theme.checkboxTheme.fillColor!.resolve({
      WidgetState.selected,
    });
    final segmentedStyle = theme.segmentedButtonTheme.style!;
    final focusedSegmentSide = segmentedStyle.side!.resolve({
      WidgetState.focused,
    });
    final focusedSegmentOverlay = segmentedStyle.overlayColor!.resolve({
      WidgetState.focused,
    });

    expect(focusedBorder.borderSide.color, AppColors.focus);
    expect(
      focusedSegmentSide,
      const BorderSide(color: AppColors.focus, width: 2),
    );
    expect(focusedSegmentOverlay, AppColors.focus.withValues(alpha: 0.46));
    expect(selectedCheckbox, AppColors.selection);
    expect(theme.colorScheme.primary, AppColors.blue);
    expect(theme.colorScheme.secondary, AppColors.pink);
    expect(AppColors.caution, isNot(AppColors.highRisk));
    expect(AppColors.caution, isNot(AppColors.green));
  });
}
