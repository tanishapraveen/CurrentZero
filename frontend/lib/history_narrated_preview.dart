import 'package:flutter/material.dart';
import 'features/history_lab/data/narrated_manifest.dart';
import 'features/history_lab/presentation/narrated_film_player.dart';

void main() => runApp(
  MaterialApp(
    title: 'Cyber History Lab — narrated review',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      brightness: Brightness.dark,
      useMaterial3: true,
      fontFamilyFallback: const ['HistorySymbols'],
      scaffoldBackgroundColor: const Color(0xff071820),
      colorSchemeSeed: const Color(0xff87baaf),
    ),
    home: const NarratedReviewPage(),
  ),
);

/// Standalone review now exercises the same player as the platform.
class NarratedReviewPage extends StatelessWidget {
  const NarratedReviewPage({super.key, this.initialManifest});
  final NarratedManifest? initialManifest;

  @override
  Widget build(BuildContext context) =>
      Scaffold(body: NarratedFilmPlayer(initialManifest: initialManifest));
}
