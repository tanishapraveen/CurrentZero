import 'package:flutter/material.dart';

import 'features/history_lab/presentation/history_motion_preview_page.dart';

/// Isolated media proof: no product router, accounts, API, telemetry or progress.
void main() => runApp(const HistoryMotionPreviewApp());

class HistoryMotionPreviewApp extends StatelessWidget {
  const HistoryMotionPreviewApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'History Lab — cinematic preview',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      fontFamilyFallback: const ['HistorySymbols'],
      scaffoldBackgroundColor: const Color(0xff07141e),
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xffcdb77d),
        brightness: Brightness.dark,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(minimumSize: const Size(48, 48)),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(minimumSize: const Size(48, 48)),
      ),
    ),
    home: const HistoryMotionPreviewPage(),
  );
}
