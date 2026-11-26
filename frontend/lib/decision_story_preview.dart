import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'features/learning_studio/domain/learning_game_models.dart';
import 'features/learning_studio/presentation/decision_stories/detailed_decision_story.dart';
import 'features/learning_studio/presentation/decision_stories/ensemble_scripts.dart';

/// Isolated visual review of the actual game component and bundled catalog.
/// No API client, login, provider, tracking, or saved-progress approximation.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final data =
      jsonDecode(
            await rootBundle.loadString(
              'assets/learning/v2/games.v1.snapshot.json',
            ),
          )
          as Map<String, dynamic>;
  final game = LearningGameCatalogSnapshot.fromJson(
    data,
  ).catalog.game('what_would_you_do')!;
  runApp(DecisionStoryPreviewApp(game: game));
}

class DecisionStoryPreviewApp extends StatelessWidget {
  const DecisionStoryPreviewApp({required this.game, super.key});
  final LearningGameDefinition game;
  @override
  Widget build(BuildContext context) => MaterialApp(
    debugShowCheckedModeBanner: false,
    title: 'What Would You Do · Story review',
    theme: ThemeData(
      brightness: Brightness.dark,
      useMaterial3: true,
      scaffoldBackgroundColor: const Color(0xff111820),
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xff85c4d9),
        brightness: Brightness.dark,
      ),
    ),
    home: _StoryReview(game),
  );
}

class _StoryReview extends StatefulWidget {
  const _StoryReview(this.game);
  final LearningGameDefinition game;
  @override
  State<_StoryReview> createState() => _StoryReviewState();
}

class _StoryReviewState extends State<_StoryReview> {
  LearningGameChallenge? _selected;
  bool _evaluated = false, _finished = false;
  int _attempt = 0;
  final _scroll = ScrollController();
  void _open(LearningGameChallenge? story) {
    setState(() {
      _selected = story;
      _attempt++;
      _evaluated = false;
      _finished = false;
    });
    if (_scroll.hasClients) _scroll.jumpTo(0);
  }

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('What Would You Do'),
      leading: _selected == null
          ? null
          : IconButton(
              key: const Key('story-gallery'),
              tooltip: 'All stories',
              onPressed: () => _open(null),
              icon: const Icon(Icons.arrow_back),
            ),
    ),
    body: SingleChildScrollView(
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(20, 12, 20, 30),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 1200),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_selected == null) ...[
                const Text(
                  'Choose a story',
                  style: TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 20),
                for (final story in widget.game.challenges)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: OutlinedButton(
                      key: Key('review-${story.id}'),
                      onPressed: () => _open(story),
                      style: OutlinedButton.styleFrom(
                        padding: const EdgeInsets.all(20),
                        alignment: Alignment.centerLeft,
                      ),
                      child: Row(
                        children: [
                          Icon(
                            story.id == 'wwyd_bank'
                                ? Icons.account_balance_outlined
                                : ensembleScripts[story.id]!.desktop
                                ? Icons.laptop_mac
                                : Icons.phone_android,
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  story.title,
                                  style: const TextStyle(
                                    fontSize: 18,
                                    fontWeight: FontWeight.w700,
                                  ),
                                ),
                                Text(
                                  story.id == 'wwyd_bank'
                                      ? 'Alex · Approved bank story'
                                      : ensembleScripts[story.id]!.name,
                                  style: const TextStyle(
                                    fontSize: 13,
                                    color: Color(0xffbecbd3),
                                  ),
                                ),
                              ],
                            ),
                          ),
                          const Icon(Icons.chevron_right),
                        ],
                      ),
                    ),
                  ),
              ] else ...[
                DetailedDecisionStory(
                  key: ValueKey(_attempt),
                  challenge: _selected!,
                  evaluated: _evaluated,
                  useApprovedBankScene: _selected!.id == 'wwyd_bank',
                  useEnsembleScene: _selected!.id != 'wwyd_bank',
                  onOutcome: (id) {
                    if (_evaluated) return;
                    _selected!.evaluate([id]);
                    setState(() => _evaluated = true);
                  },
                  onContinue: () => setState(() => _finished = true),
                ),
                if (_finished) ...[
                  const SizedBox(height: 18),
                  Wrap(
                    spacing: 12,
                    runSpacing: 10,
                    children: [
                      OutlinedButton.icon(
                        key: const Key('story-retry'),
                        onPressed: () => _open(_selected),
                        icon: const Icon(Icons.alt_route),
                        label: const Text('Try another path'),
                      ),
                      FilledButton.icon(
                        key: const Key('story-next'),
                        onPressed: () {
                          final index = widget.game.challenges.indexOf(
                            _selected!,
                          );
                          _open(
                            widget.game.challenges[(index + 1) %
                                widget.game.challenges.length],
                          );
                        },
                        icon: const Icon(Icons.arrow_forward),
                        label: const Text('Next story'),
                      ),
                    ],
                  ),
                ],
              ],
              const SizedBox(height: 24),
              const Text(
                'Story review · progress is not saved here',
                style: TextStyle(fontSize: 12, color: Color(0xffb3c0ca)),
              ),
            ],
          ),
        ),
      ),
    ),
  );
}
