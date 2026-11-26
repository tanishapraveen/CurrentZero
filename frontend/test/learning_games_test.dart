import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_game_engine.dart';
import 'package:security_analyzer_v1/features/learning_studio/application/learning_studio_controller.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_game_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/domain/learning_studio_models.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/decision_stories/story_plans.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_game_pages.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/learning_game_scenes.dart';
import 'package:security_analyzer_v1/features/learning_studio/presentation/spot_scenes/spot_scene_plans.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late LearningCatalogSnapshot lessonSnapshot;
  late LearningGameCatalogSnapshot gameSnapshot;

  setUpAll(() {
    lessonSnapshot = LearningCatalogSnapshot.fromJson(
      _jsonFile('assets/learning/v2/catalog.v2.snapshot.json'),
    );
    gameSnapshot = LearningGameCatalogSnapshot.fromJson(
      _jsonFile('assets/learning/v2/games.v1.snapshot.json'),
      offline: true,
    );
  });

  test('bundled game catalog is strict, complete, balanced, and inert', () {
    expect(gameSnapshot.catalogDigest, expectedLearningGameCatalogDigest);
    expect(gameSnapshot.catalog.games, hasLength(4));
    expect(
      {
        for (final game in gameSnapshot.catalog.games)
          game.id: game.challenges.length,
      },
      {
        'phish_or_legit': 24,
        'spot_the_red_flags': 12,
        'url_detective': 12,
        'what_would_you_do': 8,
      },
    );
    final classify = gameSnapshot.catalog.game('phish_or_legit')!;
    final authorities = classify.challenges
        .map((challenge) => challenge.correctOptionIds.single)
        .toList();
    expect(authorities.where((id) => id == 'phish'), hasLength(8));
    expect(authorities.where((id) => id == 'suspicious'), hasLength(8));
    expect(authorities.where((id) => id == 'likely_benign'), hasLength(8));

    final rendered = File(
      'assets/learning/v2/games.v1.snapshot.json',
    ).readAsStringSync();
    expect(rendered, isNot(contains('https://example.com')));
    expect(rendered.toLowerCase(), isNot(contains('todo')));

    final malformed = _jsonFile('assets/learning/v2/games.v1.snapshot.json');
    final catalog = malformed['catalog']! as Map<String, dynamic>;
    final games = catalog['games']! as List<dynamic>;
    final challenges =
        (games.first as Map<String, dynamic>)['challenges']! as List<dynamic>;
    (challenges.first as Map<String, dynamic>)['kind'] = 'UNTRUSTED_GAME';
    expect(
      () => LearningGameCatalogSnapshot.fromJson(malformed),
      throwsFormatException,
    );
  });

  test('shared engine follows the frozen states and deterministic shuffle', () {
    final game = gameSnapshot.catalog.game('phish_or_legit')!;
    final first = LearningGameEngine(game)..start();
    final second = LearningGameEngine(game)..start();

    expect(first.state, GameSessionState.answering);
    expect(first.session.challengeIds, second.session.challengeIds);
    expect(first.session.challengeIds, hasLength(game.sessionSize));
    final challenge = first.currentChallenge!;
    first.select(challenge.correctOptionIds.single);
    final result = first.submit();
    expect(first.state, GameSessionState.evaluated);
    expect(result.correct, isTrue);
    expect((result.earnedPoints, result.availablePoints), (1, 1));
    first.showExplanation();
    expect(first.state, GameSessionState.explanation);
    first.prepareNext();
    expect(first.state, GameSessionState.next);
    first.continueFromNext();
    expect(first.state, GameSessionState.answering);

    first.replay();
    expect(first.replayNumber, 1);
    expect(first.attempts, isEmpty);
    first.dispose();
    second.dispose();
  });

  test(
    'review routes can pin one governed challenge without changing scoring',
    () {
      final game = gameSnapshot.catalog.game('spot_the_red_flags')!;
      final engine = LearningGameEngine(game)
        ..start(firstChallengeId: 'rf_school');

      expect(engine.currentChallenge?.id, 'rf_school');
      expect(engine.sessionChallenges, hasLength(game.sessionSize));
      final answer = engine.currentChallenge!.correctOptionIds;
      for (final optionId in answer) {
        engine.select(optionId);
      }
      expect(engine.submit().correct, isTrue);
      engine.dispose();
    },
  );

  test('local red-flag scoring matches the server scoring rule', () {
    final challenge = gameSnapshot.catalog
        .game('spot_the_red_flags')!
        .challenges
        .firstWhere((item) => item.id == 'rf_delivery');

    final exact = challenge.evaluate(challenge.correctOptionIds);
    final mixed = challenge.evaluate([
      'rf_delivery_deadline',
      'rf_delivery_tracking',
    ]);

    expect(
      (exact.correct, exact.earnedPoints, exact.availablePoints),
      (true, 3, 3),
    );
    expect(
      (mixed.correct, mixed.earnedPoints, mixed.availablePoints),
      (false, 0, 3),
    );
    expect(() => challenge.evaluate(const []), throwsFormatException);
    expect(() => challenge.evaluate(const ['not_real']), throwsFormatException);
  });

  test(
    'URL replay deals unseen cases first and keeps difficulties separate',
    () {
      final game = gameSnapshot.catalog.game('url_detective')!;
      final engine = LearningGameEngine(game)..start();
      final firstRound = engine.session.challengeIds.toSet();
      final unseen = game.challenges
          .where(
            (c) =>
                c.difficulty == LearningGameDifficulty.beginner &&
                !firstRound.contains(c.id),
          )
          .map((c) => c.id)
          .toSet();
      engine.replay();
      expect(unseen, contains(engine.currentChallenge!.id));
      expect(engine.session.challengeIds.toSet(), hasLength(5));
      expect(
        engine.sessionChallenges.every(
          (c) => c.difficulty == LearningGameDifficulty.beginner,
        ),
        isTrue,
      );
      final visited = {...firstRound, ...engine.session.challengeIds};
      expect(visited, hasLength(6));
      engine.start(mode: LearningGameDifficulty.advanced);
      expect(
        engine.sessionChallenges.every(
          (c) => c.difficulty == LearningGameDifficulty.advanced,
        ),
        isTrue,
      );
      engine.start(firstChallengeId: 'url_encoding');
      expect(engine.currentChallenge!.id, 'url_encoding');
      engine.prepareNext();
      expect(engine.state, GameSessionState.answering);
      engine.select('url10_encoded');
      expect(engine.submit().correct, isTrue);
      engine.prepareNext();
      engine.continueFromNext();
      expect(engine.state, GameSessionState.answering);
      expect(engine.selectedOptionIds, isEmpty);
      expect(engine.feedback, isNull);
      engine.dispose();
    },
  );

  for (final id in [
    'url_real_domain_1',
    'url_subdomain_1',
    'url_brand_trap_1',
    'url_ip_host',
    'url_path_words',
    'url_compare_1',
    'url_homoglyph_l',
    'url_homoglyph_zero',
    'url_userinfo',
    'url_encoding',
    'url_deep_subdomain',
    'url_redirect_word',
  ]) {
    testWidgets('$id reveals the actual answer inline at 320px and 200% text', (
      tester,
    ) async {
      tester.view.physicalSize = const Size(640, 1800);
      tester.view.devicePixelRatio = 2;
      addTearDown(tester.view.reset);
      final game = gameSnapshot.catalog.game('url_detective')!;
      final challenge = game.challenges.singleWhere((c) => c.id == id);
      final controller = LearningStudioController(
        _GameGateway(
          lessonSnapshot: lessonSnapshot,
          gameSnapshot: gameSnapshot,
        ),
        () => false,
      );
      await _pumpGame(
        tester,
        game: game,
        controller: controller,
        initialChallengeId: id,
        textScale: 2,
        reducedMotion: true,
      );
      expect(tester.takeException(), isNull, reason: 'Ready screen layout');
      await _scrollTo(tester, find.byKey(const Key('game-start')));
      await tester.tap(find.byKey(const Key('game-start')));
      await tester.pumpAndSettle();
      expect(
        tester.takeException(),
        isNull,
        reason: 'Unanswered puzzle layout',
      );
      expect(find.byKey(const Key('url-answer-revealed')), findsNothing);
      final wrong = challenge.options.firstWhere(
        (o) => !challenge.correctOptionIds.contains(o.id),
      );
      final option = find.byKey(Key('game-option-${wrong.id}'));
      await _scrollTo(tester, option);
      await tester.tap(option);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('url-answer-revealed')), findsOneWidget);
      expect(find.byKey(const Key('game-see-why')), findsNothing);
      expect(find.text(challenge.explanation), findsOneWidget);
      final answer = challenge.options
          .singleWhere((o) => challenge.correctOptionIds.contains(o.id))
          .label;
      var highlighted = 0;
      for (var index = 0; index < challenge.surfaceLines.length; index++) {
        final text = tester.widget<SelectableText>(
          find.descendant(
            of: find.byKey(Key('url-clue-$id-$index')),
            matching: find.byType(SelectableText),
          ),
        );
        expect(text.textSpan!.toPlainText(), challenge.surfaceLines[index]);
        for (final span in text.textSpan!.children!.whereType<TextSpan>()) {
          if (span.style?.decoration == TextDecoration.underline) {
            expect(span.text, answer);
            highlighted++;
          }
        }
      }
      expect(highlighted, 1);
      await _scrollTo(tester, find.byKey(const Key('game-next')));
      await tester.tap(find.byKey(const Key('game-next')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('url-answer-revealed')), findsNothing);
      expect(tester.takeException(), isNull);
    });
  }

  test(
    'Spot none is exclusive and inline feedback advances only after scoring',
    () {
      final engine = LearningGameEngine(
        gameSnapshot.catalog.game('spot_the_red_flags')!,
      )..start(firstChallengeId: 'rf_delivery');
      engine.prepareNext();
      expect(engine.state, GameSessionState.answering);
      engine.select('rf_delivery_deadline');
      engine.select('rf_delivery_payment');
      expect(engine.selectedOptionIds.length, 2);
      engine.select('rf_delivery_none');
      expect(engine.selectedOptionIds, {'rf_delivery_none'});
      engine.select('rf_delivery_deadline');
      expect(engine.selectedOptionIds, {'rf_delivery_deadline'});
      engine.select('rf_delivery_deadline');
      expect(engine.selectedOptionIds, isEmpty);
      engine.select('rf_delivery_none');
      engine.submit();
      engine.prepareNext();
      expect(engine.state, GameSessionState.next);
      expect(engine.attempts.length, 1);
      engine.continueFromNext();
      expect(engine.selectedOptionIds, isEmpty);
      expect(engine.feedback, isNull);
      engine.dispose();

      final other = LearningGameEngine(
        gameSnapshot.catalog.game('phish_or_legit')!,
      )..start();
      other.select(other.currentChallenge!.correctOptionIds.first);
      other.submit();
      other.prepareNext();
      expect(other.state, GameSessionState.evaluated);
      other.dispose();
    },
  );

  test('red-flag rounds vary clue counts and include zero-clue controls', () {
    final challenges = gameSnapshot.catalog
        .game('spot_the_red_flags')!
        .challenges;
    final counts = challenges
        .map((challenge) => challenge.correctOptionIds.length)
        .toSet();

    expect(counts, containsAll({1, 2, 3, 4}));
    expect(
      challenges
          .where((challenge) => challenge.id.startsWith('rf_benign_'))
          .every(
            (challenge) => challenge.correctOptionIds.single.endsWith('none'),
          ),
      isTrue,
    );
  });

  test('decision scoring uses the terminal path rather than the first tap', () {
    final challenge = gameSnapshot.catalog
        .game('what_would_you_do')!
        .challenges
        .first;
    final branch = challenge.decisionBranches.first;
    final success = branch.outcomes.firstWhere((item) => item.success);
    final failed = branch.outcomes.firstWhere((item) => !item.success);

    expect(challenge.evaluate([success.id]).correct, isTrue);
    expect(challenge.evaluate([failed.id]).correct, isFalse);
    expect(() => challenge.evaluate([branch.choiceId]), throwsFormatException);
  });

  testWidgets('the two pilot scenes now show complete inspectable messages', (
    tester,
  ) async {
    final game = gameSnapshot.catalog.game('spot_the_red_flags')!;
    for (final id in ['rf_delivery', 'rf_school']) {
      final challenge = game.challenges.firstWhere((item) => item.id == id);
      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(useMaterial3: true),
          home: Scaffold(
            body: SingleChildScrollView(
              child: SpotRedFlagScene(
                challenge: challenge,
                selected: const {},
                evaluated: false,
                onSelect: (_) {},
              ),
            ),
          ),
        ),
      );
      await tester.pumpAndSettle();
      await _scrollTo(tester, find.byKey(Key('spot-open-$id')));
      await tester.tap(find.byKey(Key('spot-open-$id')));
      await tester.pumpAndSettle();
      expect(find.byKey(Key('spot-scene-$id')), findsOneWidget);
      expect(
        find.byKey(Key('scene-region-${challenge.options.first.id}')),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets(
    'two decision design-proof scenes render distinct story surfaces',
    (tester) async {
      final game = gameSnapshot.catalog.game('what_would_you_do')!;
      for (final id in ['wwyd_package', 'wwyd_school']) {
        final challenge = game.challenges.firstWhere((item) => item.id == id);
        await tester.pumpWidget(
          MaterialApp(
            theme: ThemeData.dark(useMaterial3: true),
            home: Scaffold(
              body: BranchingDecisionStory(
                challenge: challenge,
                evaluated: false,
                onOutcome: (_) {},
                onContinue: () {},
              ),
            ),
          ),
        );
        await tester.pump(const Duration(seconds: 1));
        expect(find.byKey(Key('prototype-decision-scene-$id')), findsOneWidget);
        expect(tester.takeException(), isNull);
      }
    },
  );

  test(
    'offline fallback loads both catalogs and never persists progress',
    () async {
      final remote = _GameGateway(
        lessonSnapshot: lessonSnapshot,
        gameSnapshot: gameSnapshot,
        failCatalogs: true,
      );
      final bundled = _GameGateway(
        lessonSnapshot: LearningCatalogSnapshot(
          schemaVersion: lessonSnapshot.schemaVersion,
          catalogDigest: lessonSnapshot.catalogDigest,
          catalog: lessonSnapshot.catalog,
          offline: true,
        ),
        gameSnapshot: gameSnapshot,
      );
      final resilient = ResilientLearningStudioGateway(
        remote: remote,
        bundled: bundled,
      );

      expect((await resilient.loadCatalog()).offline, isTrue);
      expect((await resilient.loadGameCatalog()).offline, isTrue);
      final controller = LearningStudioController(resilient, () => false);
      await controller.load();
      final game = controller.gameCatalog!.games.first;
      await controller.recordGameChallenge(
        game,
        game.challenges.first,
        game.challenges.first.correctOptionIds,
      );
      await controller.completeGame(game);
      expect(remote.gameEvents, 0);
      expect(controller.completedGameIds, contains(game.id));
      expect(controller.progressMessage, contains('session'));
    },
  );

  test(
    'old game completion is retained but does not complete revised content',
    () async {
      final gateway = _GameGateway(
        lessonSnapshot: lessonSnapshot,
        gameSnapshot: gameSnapshot,
      );
      gateway.storedProgress = const LearningProgress(
        totalXp: 7,
        activities: [
          LearningActivityProgress(
            activityId: 'spot_the_red_flags',
            contentVersion: '1.1.0',
            status: 'completed',
            lastComponentId: 'session_complete',
            earnedPoints: 1,
            availablePoints: 1,
            xpAwarded: 7,
          ),
        ],
      );
      final controller = LearningStudioController(gateway, () => true);
      await controller.load();
      expect(
        controller.completedGameIds,
        isNot(contains('spot_the_red_flags')),
      );
      expect(
        controller.serverProgress!.activities.single.contentVersion,
        '1.1.0',
      );
      final game = gameSnapshot.catalog.game('spot_the_red_flags')!;
      expect(game.version, '1.4.0');
      await controller.completeGame(game);
      expect(controller.completedGameIds, contains(game.id));
      expect(
        controller.serverProgress!.activities
            .map((item) => item.contentVersion)
            .toSet(),
        {'1.1.0', '1.4.0'},
      );
    },
  );

  testWidgets(
    'game home is distinct and works at 320px, 200%, reduced motion',
    (tester) async {
      tester.view.physicalSize = const Size(640, 1800);
      tester.view.devicePixelRatio = 2;
      addTearDown(tester.view.reset);
      final controller = LearningStudioController(
        _GameGateway(
          lessonSnapshot: lessonSnapshot,
          gameSnapshot: gameSnapshot,
        ),
        () => false,
      );
      String? destination;

      await tester.pumpWidget(
        MaterialApp(
          theme: ThemeData.dark(),
          builder: (context, child) => MediaQuery(
            data: MediaQuery.of(context).copyWith(
              textScaler: const TextScaler.linear(2),
              disableAnimations: true,
            ),
            child: child!,
          ),
          home: Scaffold(
            body: LearningGameHomePage(
              catalog: gameSnapshot.catalog,
              controller: controller,
              onBack: () {},
              onNavigate: (route) => destination = route,
            ),
          ),
        ),
      );
      await tester.pump();

      expect(find.byKey(const Key('learning-game-home')), findsOneWidget);
      for (final game in gameSnapshot.catalog.games) {
        await _scrollTo(tester, find.byKey(Key('game-card-${game.id}')));
        expect(find.text(game.title), findsOneWidget);
      }
      expect(tester.takeException(), isNull);
      await _scrollTo(tester, find.byKey(const Key('game-card-url_detective')));
      await tester.tap(find.byKey(const Key('game-card-url_detective')));
      expect(destination, '/learn/games/url_detective');
    },
  );

  testWidgets(
    'bank remains approved; all other product stories select the new ensemble',
    (tester) async {
      final game = gameSnapshot.catalog.game('what_would_you_do')!;
      for (final id in game.challenges.map((story) => story.id)) {
        final controller = LearningStudioController(
          _GameGateway(
            lessonSnapshot: lessonSnapshot,
            gameSnapshot: gameSnapshot,
          ),
          () => false,
        );
        await _pumpGame(
          tester,
          game: game,
          controller: controller,
          initialChallengeId: id,
        );
        await _scrollTo(tester, find.byKey(const Key('game-start')));
        await tester.tap(find.byKey(const Key('game-start')));
        await tester.pumpAndSettle();
        expect(
          find.byKey(const Key('bank-approved-character')),
          id == 'wwyd_bank' ? findsOneWidget : findsNothing,
        );
        expect(
          find.byKey(const Key('bank-phone-close-up')),
          id == 'wwyd_bank' ? findsOneWidget : findsNothing,
        );
        expect(
          find.byKey(Key('ensemble-scene-$id')),
          id == 'wwyd_bank' ? findsNothing : findsOneWidget,
        );
        expect(tester.takeException(), isNull);
        await tester.pumpWidget(const SizedBox());
      }
    },
  );

  for (final storyId in [
    'wwyd_package',
    'wwyd_school',
    'wwyd_bank',
    'wwyd_reset',
    'wwyd_qr',
    'wwyd_support',
    'wwyd_social',
    'wwyd_verify',
  ]) {
    for (final success in [true, false]) {
      testWidgets(
        '$storyId product flow records only the ${success ? 'success' : 'failure'} ending',
        (tester) async {
          final gateway = _GameGateway(
            lessonSnapshot: lessonSnapshot,
            gameSnapshot: gameSnapshot,
          );
          final controller = LearningStudioController(gateway, () => true);
          await controller.load();
          final game = gameSnapshot.catalog.game('what_would_you_do')!;
          final story = game.challenges.singleWhere(
            (item) => item.id == storyId,
          );
          await _pumpGame(
            tester,
            game: game,
            controller: controller,
            initialChallengeId: storyId,
          );
          await _scrollTo(tester, find.byKey(const Key('game-start')));
          await tester.tap(find.byKey(const Key('game-start')));
          await tester.pumpAndSettle();
          final branch = story.decisionBranches.first;
          final firstChoice = find.byKey(
            Key('decision-opening-${branch.choiceId}'),
          );
          await _scrollTo(tester, firstChoice);
          await tester.tap(firstChoice);
          await tester.pumpAndSettle();
          expect(
            gateway.gameEvents,
            0,
            reason: 'An opening choice is not a scored ending',
          );
          final ending = branch.outcomes.singleWhere(
            (item) => item.success == success,
          );
          final finalChoice = find.byKey(Key('decision-outcome-${ending.id}'));
          await _scrollTo(tester, finalChoice);
          await tester.tap(finalChoice);
          await tester.pumpAndSettle();
          expect(
            find.byKey(Key(success ? 'decision-success' : 'decision-fail')),
            findsOneWidget,
          );
          expect(gateway.recordedChoices, hasLength(1));
          expect(gateway.recordedChoices.single.$1, game.version);
          expect(gateway.recordedChoices.single.$2, storyId);
          expect(gateway.recordedChoices.single.$3, [ending.id]);
          expect(
            controller.serverProgress!.activities.single.contentVersion,
            game.version,
          );
          final replay = find.byKey(const Key('decision-motion-toggle'));
          await _scrollTo(tester, replay);
          await tester.tap(replay);
          await tester.pumpAndSettle();
          expect(
            gateway.gameEvents,
            1,
            reason: 'Replaying art does not resubmit progress',
          );
          final review = find.byKey(const Key('decision-review-path'));
          await _scrollTo(tester, review);
          await tester.tap(review);
          await tester.pumpAndSettle();
          expect(find.byKey(Key('game-explanation-$storyId')), findsOneWidget);
          final next = find.byKey(const Key('game-next'));
          await _scrollTo(tester, next);
          await tester.tap(next);
          await tester.pumpAndSettle();
          expect(_visibleChallenge(game, tester).id, isNot(storyId));
          expect(gateway.gameEvents, 1);
          expect(tester.takeException(), isNull);
        },
      );
    }
  }

  testWidgets('classification message has readable non-editable semantics', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    final controller = LearningStudioController(
      _GameGateway(lessonSnapshot: lessonSnapshot, gameSnapshot: gameSnapshot),
      () => false,
    );
    final game = gameSnapshot.catalog.game('phish_or_legit')!;
    await _pumpGame(tester, game: game, controller: controller);
    await tester.tap(find.text('Learning · untimed'));
    await tester.pump();
    await _scrollTo(tester, find.byKey(const Key('game-start')));
    await tester.tap(find.byKey(const Key('game-start')));
    await tester.pumpAndSettle();
    final challenge = _visibleChallenge(game, tester);
    for (final line in challenge.surfaceLines) {
      expect(find.bySemanticsLabel(line), findsOneWidget);
      expect(
        tester.getSemantics(find.bySemanticsLabel(line)),
        matchesSemantics(label: line),
      );
    }
    semantics.dispose();
  });

  for (final gameId in [
    'phish_or_legit',
    'spot_the_red_flags',
    'url_detective',
    'what_would_you_do',
  ]) {
    testWidgets('$gameId plays a full short round with grounded feedback', (
      tester,
    ) async {
      final controller = LearningStudioController(
        _GameGateway(
          lessonSnapshot: lessonSnapshot,
          gameSnapshot: gameSnapshot,
        ),
        () => false,
      );
      final game = gameSnapshot.catalog.game(gameId)!;
      await _pumpGame(tester, game: game, controller: controller);
      if (gameId == 'phish_or_legit') {
        await tester.tap(find.text('Learning · untimed'));
        await tester.pump();
      }
      await _scrollTo(tester, find.byKey(const Key('game-start')));
      await tester.tap(find.byKey(const Key('game-start')));
      await tester.pumpAndSettle();

      for (var index = 0; index < game.sessionSize; index++) {
        final challenge =
            find.byKey(const Key('game-start')).evaluate().isNotEmpty
            ? throw StateError('Game did not start')
            : _visibleChallenge(game, tester);
        if (challenge.kind == LearningGameKind.decision) {
          final branch = challenge.decisionBranches.first;
          await _scrollTo(
            tester,
            find.byKey(Key('decision-opening-${branch.choiceId}')),
          );
          await tester.tap(
            find.byKey(Key('decision-opening-${branch.choiceId}')),
          );
          await tester.pumpAndSettle();
          final success = branch.outcomes.firstWhere((item) => item.success);
          await _scrollTo(
            tester,
            find.byKey(Key('decision-outcome-${success.id}')),
          );
          await tester.tap(find.byKey(Key('decision-outcome-${success.id}')));
          await tester.pumpAndSettle();
          expect(find.byKey(const Key('decision-success')), findsOneWidget);
          await _scrollTo(
            tester,
            find.byKey(const Key('decision-review-path')),
          );
          await tester.tap(find.byKey(const Key('decision-review-path')));
          await tester.pumpAndSettle();
        } else {
          final openScene = find.byKey(Key('spot-open-${challenge.id}'));
          if (openScene.evaluate().isNotEmpty) {
            await _scrollTo(tester, openScene);
            await tester.tap(openScene);
            await tester.pumpAndSettle();
          }
          for (final optionId in challenge.correctOptionIds) {
            final option = challenge.kind == LearningGameKind.findClues
                ? find.byKey(Key('scene-region-$optionId'))
                : find.byKey(Key('game-option-$optionId'));
            await _scrollTo(tester, option);
            await _activateChoice(tester, option);
            await tester.pumpAndSettle();
          }
        }
        if (challenge.kind == LearningGameKind.findClues) {
          await _scrollTo(tester, find.byKey(const Key('game-submit-clues')));
          await tester.tap(find.byKey(const Key('game-submit-clues')));
          await tester.pumpAndSettle();
        }
        if (challenge.kind != LearningGameKind.decision) {
          expect(
            find.byKey(const Key('game-immediate-feedback')),
            findsOneWidget,
          );
          if (challenge.kind == LearningGameKind.findClues) {
            expect(find.byKey(const Key('game-see-why')), findsNothing);
            expect(
              find.byKey(const Key('game-consequence-scene')),
              findsNothing,
            );
            expect(find.text('What each detail means'), findsOneWidget);
          } else if (challenge.kind == LearningGameKind.urlPart) {
            expect(find.byKey(const Key('game-see-why')), findsNothing);
            expect(
              find.byKey(const Key('url-answer-revealed')),
              findsOneWidget,
            );
            expect(find.text(challenge.explanation), findsOneWidget);
          } else {
            await _scrollTo(tester, find.byKey(const Key('game-see-why')));
            await tester.tap(find.byKey(const Key('game-see-why')));
            await tester.pumpAndSettle();
            expect(
              find.byKey(const Key('game-consequence-scene')),
              findsOneWidget,
            );
          }
        }
        await _scrollTo(tester, find.byKey(const Key('game-next')));
        await tester.tap(find.byKey(const Key('game-next')));
        await tester.pumpAndSettle();
        if (gameId == 'spot_the_red_flags') {
          final scroll = tester.state<ScrollableState>(
            find
                .descendant(
                  of: find.byKey(Key('learning-game-$gameId')),
                  matching: find.byType(Scrollable),
                )
                .first,
          );
          expect(scroll.position.pixels, 0);
        }
      }

      expect(find.byKey(const Key('game-complete')), findsOneWidget);
      expect(find.text('Play another round'), findsOneWidget);
      expect(controller.completedGameIds, contains(gameId));
      expect(tester.takeException(), isNull);
    });
  }

  for (final id in detailedSpotPlans.keys) {
    testWidgets(
      '$id keeps inspected content open through real game submission',
      (tester) async {
        final controller = LearningStudioController(
          _GameGateway(
            lessonSnapshot: lessonSnapshot,
            gameSnapshot: gameSnapshot,
          ),
          () => false,
        );
        final game = gameSnapshot.catalog.game('spot_the_red_flags')!;
        final challenge = game.challenges.singleWhere((item) => item.id == id);
        await _pumpGame(
          tester,
          game: game,
          controller: controller,
          initialChallengeId: id,
        );
        await _scrollTo(tester, find.byKey(const Key('game-start')));
        await tester.tap(find.byKey(const Key('game-start')));
        await tester.pumpAndSettle();
        await _scrollTo(tester, find.byKey(Key('spot-open-$id')));
        await tester.tap(find.byKey(Key('spot-open-$id')));
        await tester.pumpAndSettle();
        final answer = find.byKey(
          Key('scene-region-${challenge.correctOptionIds.first}'),
        );
        await _scrollTo(tester, answer);
        await _activateChoice(tester, answer);
        await tester.pumpAndSettle();
        await _scrollTo(tester, find.byKey(const Key('game-submit-clues')));
        await tester.tap(find.byKey(const Key('game-submit-clues')));
        await tester.pumpAndSettle();
        expect(find.byKey(Key('spot-open-$id')), findsNothing);
        expect(
          find.byKey(const Key('game-immediate-feedback')),
          findsOneWidget,
        );
        for (final option in challenge.options) {
          if (option.id.endsWith('_none') &&
              !challenge.correctOptionIds.contains(option.id)) {
            continue;
          }
          expect(find.byKey(Key('scene-region-${option.id}')), findsOneWidget);
          expect(find.text(option.detail), findsOneWidget);
        }
        expect(tester.takeException(), isNull);
      },
    );
  }

  testWidgets('advanced URL mode and keyboard activation remain playable', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _GameGateway(lessonSnapshot: lessonSnapshot, gameSnapshot: gameSnapshot),
      () => false,
    );
    final game = gameSnapshot.catalog.game('url_detective')!;
    await _pumpGame(tester, game: game, controller: controller);
    await tester.tap(find.text('Advanced'));
    await tester.tap(find.byKey(const Key('game-start')));
    await tester.pumpAndSettle();
    final challenge = _visibleChallenge(game, tester);
    expect(challenge.difficulty, LearningGameDifficulty.advanced);

    final option = find.byKey(
      Key('game-option-${challenge.correctOptionIds.single}'),
    );
    await _scrollTo(tester, option);
    for (var index = 0; index < 20; index++) {
      if (_focusedWithin(option.evaluate().single.widget.key)) break;
      await tester.sendKeyEvent(LogicalKeyboardKey.tab);
      await tester.pump();
    }
    expect(_focusedWithin(option.evaluate().single.widget.key), isTrue);
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('game-immediate-feedback')), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'rapid mode has a visible working clock and separate speed stars',
    (tester) async {
      final controller = LearningStudioController(
        _GameGateway(
          lessonSnapshot: lessonSnapshot,
          gameSnapshot: gameSnapshot,
        ),
        () => false,
      );
      final game = gameSnapshot.catalog.game('phish_or_legit')!;
      await _pumpGame(tester, game: game, controller: controller);
      expect(find.text('Rapid · 35 sec'), findsOneWidget);
      expect(find.text('Start 35-second round'), findsOneWidget);
      await _scrollTo(tester, find.byKey(const Key('game-start')));
      await tester.tap(find.byKey(const Key('game-start')));
      await tester.pump();
      expect(find.text('35s'), findsOneWidget);

      await tester.pump(const Duration(seconds: 2));
      expect(find.text('33s'), findsOneWidget);
      final challenge = _visibleChallenge(game, tester);
      final option = find.byKey(
        Key('game-option-${challenge.correctOptionIds.single}'),
      );
      await _scrollTo(tester, option);
      await tester.tap(option);
      await tester.pump();
      expect(find.byKey(const Key('game-immediate-feedback')), findsOneWidget);
      final pausedTime = tester
          .widget<Text>(find.byKey(const Key('game-timer')))
          .data;
      await tester.pump(const Duration(seconds: 10));
      expect(
        tester.widget<Text>(find.byKey(const Key('game-timer'))).data,
        pausedTime,
      );
      expect(tester.takeException(), isNull);
    },
  );

  for (final answerCorrectly in [true, false]) {
    testWidgets('rapid speed stars require correct answers: $answerCorrectly', (
      tester,
    ) async {
      final controller = LearningStudioController(
        _GameGateway(
          lessonSnapshot: lessonSnapshot,
          gameSnapshot: gameSnapshot,
        ),
        () => false,
      );
      final game = gameSnapshot.catalog.game('phish_or_legit')!;
      await _pumpGame(tester, game: game, controller: controller);
      await _scrollTo(tester, find.byKey(const Key('game-start')));
      await tester.tap(find.byKey(const Key('game-start')));
      await tester.pumpAndSettle();
      for (var round = 0; round < game.sessionSize; round++) {
        final challenge = _visibleChallenge(game, tester);
        final selected = challenge.options.firstWhere(
          (option) =>
              challenge.correctOptionIds.contains(option.id) == answerCorrectly,
        );
        final option = find.byKey(Key('game-option-${selected.id}'));
        await _scrollTo(tester, option);
        await tester.tap(option);
        await tester.pumpAndSettle();
        await _scrollTo(tester, find.byKey(const Key('game-see-why')));
        await tester.tap(find.byKey(const Key('game-see-why')));
        await tester.pumpAndSettle();
        await _scrollTo(tester, find.byKey(const Key('game-next')));
        await tester.tap(find.byKey(const Key('game-next')));
        await tester.pumpAndSettle();
      }
      expect(
        find.text('${answerCorrectly ? game.sessionSize : 0} speed stars'),
        findsOneWidget,
      );
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('rapid round expires at 35 seconds and replay resets the clock', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _GameGateway(lessonSnapshot: lessonSnapshot, gameSnapshot: gameSnapshot),
      () => false,
    );
    final game = gameSnapshot.catalog.game('phish_or_legit')!;
    await _pumpGame(tester, game: game, controller: controller);
    await _scrollTo(tester, find.byKey(const Key('game-start')));
    await tester.tap(find.byKey(const Key('game-start')));
    await tester.pump();
    await tester.pump(const Duration(seconds: 34));
    expect(find.text('1s'), findsOneWidget);
    expect(find.byKey(const Key('game-complete')), findsNothing);
    await tester.pump(const Duration(seconds: 1));
    await tester.pumpAndSettle();
    expect(find.text('0s'), findsOneWidget);
    expect(find.text('Round complete'), findsOneWidget);
    await _scrollTo(tester, find.byKey(const Key('game-replay')));
    await tester.tap(find.byKey(const Key('game-replay')));
    await tester.pump();
    expect(find.text('35s'), findsOneWidget);
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('34s'), findsOneWidget);
    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pump(const Duration(seconds: 40));
    expect(tester.takeException(), isNull);
  });

  testWidgets('learning pace stays untimed beyond 35 seconds', (tester) async {
    final controller = LearningStudioController(
      _GameGateway(lessonSnapshot: lessonSnapshot, gameSnapshot: gameSnapshot),
      () => false,
    );
    final game = gameSnapshot.catalog.game('phish_or_legit')!;
    await _pumpGame(tester, game: game, controller: controller);
    await _scrollTo(tester, find.text('Learning · untimed'));
    await tester.tap(find.text('Learning · untimed'));
    await tester.pumpAndSettle();
    expect(find.text('Start untimed round'), findsOneWidget);
    await _scrollTo(tester, find.byKey(const Key('game-start')));
    await tester.tap(find.byKey(const Key('game-start')));
    await tester.pump();
    await tester.pump(const Duration(seconds: 40));
    expect(find.byKey(const Key('game-timer')), findsNothing);
    expect(find.text('Round complete'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('decision story hides verdict until the second choice', (
    tester,
  ) async {
    final controller = LearningStudioController(
      _GameGateway(lessonSnapshot: lessonSnapshot, gameSnapshot: gameSnapshot),
      () => false,
    );
    final game = gameSnapshot.catalog.game('what_would_you_do')!;
    await _pumpGame(tester, game: game, controller: controller);
    await tester.tap(find.byKey(const Key('game-start')));
    await tester.pumpAndSettle();
    final challenge = _visibleChallenge(game, tester);
    final branch = challenge.decisionBranches.first;
    final opening = find.byKey(Key('decision-opening-${branch.choiceId}'));
    await _scrollTo(tester, opening);
    await tester.tap(opening);
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('decision-follow-up-prompt')), findsOneWidget);
    expect(find.byKey(const Key('decision-success')), findsNothing);
    expect(find.byKey(const Key('decision-fail')), findsNothing);

    final failed = branch.outcomes.firstWhere((item) => !item.success);
    final outcome = find.byKey(Key('decision-outcome-${failed.id}'));
    await _scrollTo(tester, outcome);
    await tester.tap(outcome);
    await tester.pump();
    final detailed = decisionStoryPlans.containsKey(challenge.id);
    if (detailed) {
      expect(find.byKey(const Key('decision-fail')), findsNothing);
      await tester.pumpAndSettle();
    }
    expect(find.byKey(const Key('decision-fail')), findsOneWidget);
    expect(
      find.text(detailed ? 'FAIL' : 'THERE IS A SAFER OPTION'),
      findsOneWidget,
    );
  });
}

bool _focusedWithin(Key? key) {
  final context = FocusManager.instance.primaryFocus?.context;
  if (context == null) return false;
  return context.findAncestorWidgetOfExactType<InkWell>()?.key == key;
}

Map<String, Object?> _jsonFile(String path) {
  final decoded = jsonDecode(File(path).readAsStringSync());
  return (decoded as Map<String, dynamic>).cast<String, Object?>();
}

LearningGameChallenge _visibleChallenge(
  LearningGameDefinition game,
  WidgetTester tester,
) {
  for (final challenge in game.challenges) {
    if (find
        .byKey(Key('game-challenge-${challenge.id}'))
        .evaluate()
        .isNotEmpty) {
      return challenge;
    }
  }
  throw StateError('No visible challenge');
}

Future<void> _pumpGame(
  WidgetTester tester, {
  required LearningGameDefinition game,
  required LearningStudioController controller,
  String? initialChallengeId,
  double textScale = 1,
  bool reducedMotion = false,
}) async {
  await tester.pumpWidget(
    MaterialApp(
      theme: ThemeData.dark(),
      builder: (context, child) => MediaQuery(
        data: MediaQuery.of(context).copyWith(
          textScaler: TextScaler.linear(textScale),
          disableAnimations: reducedMotion,
        ),
        child: child!,
      ),
      home: Scaffold(
        body: LearningGamePlayPage(
          game: game,
          controller: controller,
          initialChallengeId: initialChallengeId,
          onBack: () {},
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

Future<void> _scrollTo(WidgetTester tester, Finder finder) async {
  await tester.scrollUntilVisible(
    finder,
    260,
    scrollable: find.byType(Scrollable).first,
  );
  await tester.pumpAndSettle();
}

Future<void> _activateChoice(WidgetTester tester, Finder finder) async {
  final widget = tester.widget(finder);
  if (widget is Focus) {
    widget.focusNode!.requestFocus();
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.enter);
  } else {
    await tester.tap(finder);
  }
}

final class _GameGateway implements LearningStudioGateway, LearningGameGateway {
  _GameGateway({
    required this.lessonSnapshot,
    required this.gameSnapshot,
    this.failCatalogs = false,
  });

  final LearningCatalogSnapshot lessonSnapshot;
  final LearningGameCatalogSnapshot gameSnapshot;
  final bool failCatalogs;
  int gameEvents = 0;
  final recordedChoices = <(String, String, List<String>)>[];
  LearningProgress storedProgress = const LearningProgress(
    totalXp: 0,
    activities: [],
  );

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async {
    if (failCatalogs) throw StateError('offline');
    return lessonSnapshot;
  }

  @override
  Future<LearningGameCatalogSnapshot> loadGameCatalog() async {
    if (failCatalogs) throw StateError('offline');
    return gameSnapshot;
  }

  @override
  Future<LearningProgress> loadProgress() async => storedProgress;

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) async => const LearningProgress(totalXp: 0, activities: []);

  @override
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  }) async {
    gameEvents++;
    recordedChoices.add((
      game.version,
      challenge.id,
      List.of(selectedOptionIds),
    ));
    return LearningProgress(
      totalXp: 2,
      activities: [
        LearningActivityProgress(
          activityId: game.id,
          contentVersion: game.version,
          status: 'in_progress',
          lastComponentId: challenge.id,
          earnedPoints: 1,
          availablePoints: 1,
          xpAwarded: 2,
        ),
      ],
    );
  }

  @override
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  }) async {
    gameEvents++;
    return LearningProgress(
      totalXp: 7,
      activities: [
        LearningActivityProgress(
          activityId: game.id,
          contentVersion: game.version,
          status: 'completed',
          lastComponentId: 'session_complete',
          earnedPoints: 1,
          availablePoints: 1,
          xpAwarded: 7,
        ),
      ],
    );
  }
}
