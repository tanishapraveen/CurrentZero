import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/design_system/app_components.dart';
import 'package:security_analyzer_v1/core/design_system/app_mark.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';

double _contrastRatio(Color first, Color second) {
  final firstLuminance = first.computeLuminance();
  final secondLuminance = second.computeLuminance();
  final lighter = firstLuminance > secondLuminance
      ? firstLuminance
      : secondLuminance;
  final darker = firstLuminance > secondLuminance
      ? secondLuminance
      : firstLuminance;
  return (lighter + 0.05) / (darker + 0.05);
}

void main() {
  test('semantic text and accent roles meet contrast targets', () {
    expect(
      _contrastRatio(AppColors.textPrimary, AppColors.canvas),
      greaterThanOrEqualTo(4.5),
    );
    expect(
      _contrastRatio(AppColors.textMuted, AppColors.surface),
      greaterThanOrEqualTo(4.5),
    );
    for (final accent in [
      AppColors.action,
      AppColors.learning,
      AppColors.protective,
      AppColors.caution,
      AppColors.destructive,
    ]) {
      expect(_contrastRatio(accent, AppColors.canvas), greaterThanOrEqualTo(3));
    }
  });

  test('layout tokens preserve the approved minimum target and width', () {
    expect(AppLayout.minimumTapTarget, greaterThanOrEqualTo(48));
    expect(AppLayout.minSupportedWidth, 320);
    expect(AppLayout.railBreakpoint, greaterThan(AppLayout.minSupportedWidth));
  });

  testWidgets('temporary app mark is centralized and semantically named', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.dark,
        home: const Scaffold(body: AppMark()),
      ),
    );

    expect(find.byType(AppMark), findsOneWidget);
    expect(
      tester.getSemantics(find.byType(AppMark)).label,
      contains('CurrentZero application mark'),
    );
    semantics.dispose();
  });

  testWidgets('state card communicates status without color alone', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.dark,
        home: Scaffold(
          body: AppStateCard(
            title: 'Service temporarily unavailable',
            message: 'Try again in a moment.',
            tone: AppStateTone.error,
            action: TextButton(onPressed: () {}, child: const Text('Retry')),
          ),
        ),
      ),
    );

    expect(find.byIcon(Icons.error_outline), findsOneWidget);
    expect(find.text('Service temporarily unavailable'), findsOneWidget);
    expect(find.widgetWithText(TextButton, 'Retry'), findsOneWidget);
  });

  testWidgets('reduced motion makes semantic motion immediate', (tester) async {
    late BuildContext context;
    await tester.pumpWidget(
      MaterialApp(
        home: MediaQuery(
          data: const MediaQueryData(disableAnimations: true),
          child: Builder(
            builder: (value) {
              context = value;
              return const SizedBox();
            },
          ),
        ),
      ),
    );

    expect(AppMotion.duration(context, AppMotion.standard), Duration.zero);
  });
}
