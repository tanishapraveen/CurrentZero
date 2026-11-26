import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'features/learning_studio/domain/learning_game_models.dart';
import 'features/learning_studio/presentation/decision_stories/detailed_decision_story.dart';

/// Human-review entrypoint for the same bank component used by the real game.
/// Uses the real bundled catalog/scoring; no API/auth, fixtures or saved progress.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final json =
      jsonDecode(
            await rootBundle.loadString(
              'assets/learning/v2/games.v1.snapshot.json',
            ),
          )
          as Map<String, dynamic>;
  final catalog = LearningGameCatalogSnapshot.fromJson(json).catalog;
  final challenge = catalog
      .game('what_would_you_do')!
      .challenges
      .singleWhere((c) => c.id == 'wwyd_bank');
  runApp(BankStoryPreviewApp(challenge: challenge));
}

class BankStoryPreviewApp extends StatelessWidget {
  const BankStoryPreviewApp({required this.challenge, super.key});
  final LearningGameChallenge challenge;
  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'What Would You Do · Bank story review',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      brightness: Brightness.dark,
      useMaterial3: true,
      scaffoldBackgroundColor: const Color(0xff111820),
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xff85c4d9),
        brightness: Brightness.dark,
      ),
    ),
    home: _Review(challenge),
  );
}

class _Review extends StatefulWidget {
  const _Review(this.challenge);
  final LearningGameChallenge challenge;
  @override
  State<_Review> createState() => _ReviewState();
}

class _ReviewState extends State<_Review> {
  int _attempt = 0;
  bool _evaluated = false;
  bool _finished = false;
  final _scroll = ScrollController();
  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('What Would You Do')),
    body: SingleChildScrollView(
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 1200),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              DetailedDecisionStory(
                key: ValueKey(_attempt),
                challenge: widget.challenge,
                useApprovedBankScene: true,
                evaluated: _evaluated,
                onOutcome: (id) {
                  if (_evaluated) return;
                  // Validate through the same governed challenge, not a preview key.
                  widget.challenge.evaluate([id]);
                  setState(() => _evaluated = true);
                },
                onContinue: () => setState(() => _finished = true),
              ),
              if (_finished) ...[
                const SizedBox(height: 18),
                OutlinedButton.icon(
                  key: const Key('bank-try-another-path'),
                  onPressed: () {
                    setState(() {
                      _attempt++;
                      _evaluated = false;
                      _finished = false;
                    });
                    _scroll.jumpTo(0);
                  },
                  icon: const Icon(Icons.alt_route),
                  label: const Text('Try another path'),
                ),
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
