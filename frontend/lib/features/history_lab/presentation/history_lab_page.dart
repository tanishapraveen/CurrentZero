import 'package:flutter/material.dart';
import '../../../core/design_system/app_components.dart';
import '../../../core/design_system/design_tokens.dart';
import '../data/history_film.dart';
import '../data/narrated_manifest.dart';
import 'narrated_film_player.dart';

/// Bundled historical film, independent of accounts and catalog/API availability.
class HistoryLabPage extends StatelessWidget {
  const HistoryLabPage({
    super.key,
    required this.location,
    required this.onNavigate,
  });
  final String location;
  final ValueChanged<String> onNavigate;

  @override
  Widget build(BuildContext context) {
    final path = location.split('?').first;
    final isFilm = path == HistoryFilm.route;
    final isHome = path == '/learn/history';
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Align(
          alignment: Alignment.centerLeft,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
            child: TextButton.icon(
              onPressed: () => onNavigate(isHome ? '/learn' : '/learn/history'),
              icon: const Icon(Icons.arrow_back),
              label: Text(isHome ? 'Back to Learn' : 'Back to History Lab'),
            ),
          ),
        ),
        Expanded(
          child: isFilm
              ? const NarratedFilmPlayer()
              : isHome
              ? _library(context)
              : const Center(child: Text('That film is not available.')),
        ),
      ],
    );
  }

  Widget _library(BuildContext context) => SingleChildScrollView(
    key: const Key('history-lab-home'),
    padding: const EdgeInsets.all(24),
    child: Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 960),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const AppPageIntro(
              icon: Icons.history_edu_outlined,
              title: 'History Lab',
              description:
                  'Real events. Small choices. Far-reaching consequences.',
            ),
            const SizedBox(height: 24),
            Card(
              clipBehavior: Clip.antiAlias,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  AspectRatio(
                    aspectRatio: 16 / 9,
                    child: Image.asset(
                      '${NarratedManifest.root}poster.jpg',
                      fit: BoxFit.cover,
                      excludeFromSemantics: true,
                      errorBuilder: (_, _, _) => const ColoredBox(
                        color: AppColors.surfaceRaised,
                        child: Icon(Icons.movie_outlined, size: 64),
                      ),
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          HistoryFilm.title,
                          style: Theme.of(context).textTheme.titleLarge,
                        ),
                        const SizedBox(height: 8),
                        const Text(
                          'An email promised a love letter. Follow the attachment that spread around the world—and the people trying to stop it.',
                        ),
                        const SizedBox(height: 12),
                        const Text(
                          '4 min 11 sec · Narrated film · Captions · Reduced motion',
                        ),
                        const SizedBox(height: 16),
                        FilledButton.icon(
                          key: const Key('watch-iloveyou'),
                          onPressed: () => onNavigate(HistoryFilm.route),
                          icon: const Icon(Icons.play_arrow),
                          label: const Text('Watch story'),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            const Text(HistoryFilm.credit),
          ],
        ),
      ),
    ),
  );
}
