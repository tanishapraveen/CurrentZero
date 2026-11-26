import 'package:flutter/material.dart';

abstract final class AppColors {
  static const canvas = Color(0xFF101625);
  static const surface = Color(0xFF1B263B);
  static const surfaceRaised = Color(0xFF243149);
  static const surfaceInset = Color(0xFF141D2E);
  static const surfaceInteractive = Color(0xFF2A3B56);
  static const surfaceDisabled = Color(0xFF202B3C);
  static const paper = Color(0xFFF3F1E9);

  static const textPrimary = Color(0xFFF8F8FA);
  static const textSecondary = Color(0xFFD4DEEB);
  static const textMuted = Color(0xFFB9C4D7);
  static const textDisabled = Color(0xFF858590);
  static const textInverse = canvas;

  static const action = Color(0xFFA8CBFF);
  static const learning = Color(0xFFFF78C5);
  static const protective = Color(0xFF64DB8A);
  static const caution = Color(0xFFFFD56A);
  static const destructive = Color(0xFFFF7668);

  static const cautionSurface = Color(0xFF2B250F);
  static const cautionBorder = Color(0xFFD7B947);
  static const selectionSurface = Color(0xFF332C12);
  static const subtleBorder = Color(0xFF3B4B64);
  static const strongBorder = Color(0xFF6D7F99);
  static const inputBorder = Color(0xFF687C98);
  static const overlay = Color(0xCC101625);

  // Backward-compatible semantic aliases while V1 widgets migrate gradually.
  static const background = canvas;
  static const raisedSurface = surfaceRaised;
  static const text = textPrimary;
  static const mutedText = textMuted;
  static const blue = action;
  static const green = protective;
  static const yellow = caution;
  static const pink = learning;
  static const highRisk = destructive;
  static const learningHighlight = caution;
  static const importantTakeaway = caution;
  static const selection = caution;
  static const uncertainty = caution;
  static const focus = caution;
}

abstract final class AppSpacing {
  static const xxs = 4.0;
  static const xs = 8.0;
  static const sm = 12.0;
  static const md = 16.0;
  static const lg = 24.0;
  static const xl = 32.0;
  static const xxl = 48.0;
  static const section = 40.0;
}

abstract final class AppRadii {
  static const compact = 12.0;
  static const control = 16.0;
  static const card = 20.0;
  static const hero = 28.0;
  static const pill = 999.0;
}

abstract final class AppLayout {
  static const minSupportedWidth = 320.0;
  static const extremeNavigationBreakpoint = 360.0;
  static const railBreakpoint = 840.0;
  static const contentMaxWidth = 1180.0;
  static const readingMaxWidth = 760.0;
  static const railWidth = 216.0;
  static const minimumTapTarget = 48.0;
}

abstract final class AppMotion {
  static const instant = Duration.zero;
  static const fast = Duration(milliseconds: 120);
  static const standard = Duration(milliseconds: 220);
  static const explanatory = Duration(milliseconds: 360);
  static const curve = Curves.easeOutCubic;

  static Duration duration(BuildContext context, Duration requested) =>
      MediaQuery.maybeOf(context)?.disableAnimations ?? false
      ? instant
      : requested;
}

abstract final class AppGradients {
  static const hero = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0x3BA8CBFF), Color(0x14FF78C5), Color(0x00101625)],
    stops: [0, 0.58, 1],
  );
}
