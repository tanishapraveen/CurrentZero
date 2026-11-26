import 'dart:collection';

import 'package:flutter/foundation.dart';

import '../domain/learning_game_models.dart';

enum GameSessionState {
  ready,
  answering,
  evaluated,
  explanation,
  next,
  complete,
}

final class ChallengeAttempt {
  const ChallengeAttempt({
    required this.challengeId,
    required this.selectedOptionIds,
    required this.evaluation,
  });

  final String challengeId;
  final List<String> selectedOptionIds;
  final AttemptEvaluation evaluation;
}

final class AttemptEvaluation {
  const AttemptEvaluation({
    required this.correct,
    required this.earnedPoints,
    required this.availablePoints,
  });

  final bool correct;
  final int earnedPoints;
  final int availablePoints;
}

final class ConceptResult {
  const ConceptResult({
    required this.conceptId,
    required this.earnedPoints,
    required this.availablePoints,
  });

  final String conceptId;
  final int earnedPoints;
  final int availablePoints;
}

final class GameFeedback {
  const GameFeedback({
    required this.message,
    required this.explanation,
    required this.safeHabit,
    required this.correct,
  });

  final String message;
  final String explanation;
  final String safeHabit;
  final bool correct;
}

final class GameSession {
  const GameSession({
    required this.gameId,
    required this.difficulty,
    required this.challengeIds,
    required this.attempts,
  });

  final String gameId;
  final LearningGameDifficulty difficulty;
  final List<String> challengeIds;
  final List<ChallengeAttempt> attempts;
}

final class LearningGameEngine extends ChangeNotifier {
  LearningGameEngine(this.definition);

  final LearningGameDefinition definition;

  GameSessionState state = GameSessionState.ready;
  LearningGameDifficulty difficulty = LearningGameDifficulty.beginner;
  int replayNumber = 0;
  int currentIndex = 0;
  List<LearningGameChallenge> sessionChallenges = const [];
  final SplayTreeSet<String> selectedOptionIds = SplayTreeSet<String>();
  final List<ChallengeAttempt> attempts = [];
  GameFeedback? feedback;
  final Map<String, int> _urlCaseVisits = {};

  LearningGameChallenge? get currentChallenge =>
      sessionChallenges.isEmpty ? null : sessionChallenges[currentIndex];

  int get earnedPoints => attempts.fold(
    0,
    (total, attempt) => total + attempt.evaluation.earnedPoints,
  );

  int get availablePoints => attempts.fold(
    0,
    (total, attempt) => total + attempt.evaluation.availablePoints,
  );

  int get completedCount => attempts.length;

  double get progress =>
      sessionChallenges.isEmpty ? 0 : completedCount / sessionChallenges.length;

  List<ConceptResult> get conceptResults {
    final totals = <String, List<int>>{};
    for (var index = 0; index < attempts.length; index++) {
      final challenge = sessionChallenges[index];
      final evaluation = attempts[index].evaluation;
      for (final conceptId in challenge.conceptIds) {
        final values = totals.putIfAbsent(conceptId, () => [0, 0]);
        values[0] += evaluation.earnedPoints;
        values[1] += evaluation.availablePoints;
      }
    }
    return [
      for (final entry in totals.entries)
        ConceptResult(
          conceptId: entry.key,
          earnedPoints: entry.value[0],
          availablePoints: entry.value[1],
        ),
    ];
  }

  GameSession get session => GameSession(
    gameId: definition.id,
    difficulty: difficulty,
    challengeIds: sessionChallenges.map((challenge) => challenge.id).toList(),
    attempts: List.unmodifiable(attempts),
  );

  void start({LearningGameDifficulty? mode, String? firstChallengeId}) {
    difficulty = mode ?? difficulty;
    final eligible = definition.challenges
        .where((challenge) => challenge.difficulty == difficulty)
        .toList(growable: false);
    final source = eligible.length >= definition.sessionSize
        ? eligible
        : definition.challenges;
    final shuffled = [...source]
      ..sort((left, right) {
        if (definition.id == 'url_detective') {
          final leastSeenFirst = (_urlCaseVisits[left.id] ?? 0).compareTo(
            _urlCaseVisits[right.id] ?? 0,
          );
          if (leastSeenFirst != 0) return leastSeenFirst;
        }
        return _rank(left.id).compareTo(_rank(right.id));
      });
    if (firstChallengeId != null) {
      LearningGameChallenge? forced;
      for (final challenge in definition.challenges) {
        if (challenge.id == firstChallengeId) forced = challenge;
      }
      if (forced != null) {
        shuffled
          ..removeWhere((challenge) => challenge.id == firstChallengeId)
          ..insert(0, forced);
      }
    }
    sessionChallenges = shuffled.take(definition.sessionSize).toList();
    if (definition.id == 'url_detective') {
      for (final challenge in sessionChallenges) {
        _urlCaseVisits.update(
          challenge.id,
          (count) => count + 1,
          ifAbsent: () => 1,
        );
      }
    }
    currentIndex = 0;
    attempts.clear();
    selectedOptionIds.clear();
    feedback = null;
    state = GameSessionState.answering;
    notifyListeners();
  }

  void select(String optionId) {
    if (state != GameSessionState.answering) return;
    final challenge = currentChallenge;
    if (challenge == null ||
        !challenge.options.any((option) => option.id == optionId)) {
      return;
    }
    if (challenge.kind == LearningGameKind.findClues) {
      if (!selectedOptionIds.remove(optionId)) {
        if (optionId.endsWith('_none')) {
          selectedOptionIds.clear();
        } else {
          selectedOptionIds.removeWhere((id) => id.endsWith('_none'));
        }
        selectedOptionIds.add(optionId);
      }
    } else {
      selectedOptionIds
        ..clear()
        ..add(optionId);
    }
    notifyListeners();
  }

  LearningGameEvaluation submit() {
    if (state != GameSessionState.answering || selectedOptionIds.isEmpty) {
      throw StateError('A game answer is not ready');
    }
    final challenge = currentChallenge!;
    final result = challenge.evaluate(selectedOptionIds);
    attempts.add(
      ChallengeAttempt(
        challengeId: challenge.id,
        selectedOptionIds: List.unmodifiable(selectedOptionIds),
        evaluation: AttemptEvaluation(
          correct: result.correct,
          earnedPoints: result.earnedPoints,
          availablePoints: result.availablePoints,
        ),
      ),
    );
    feedback = GameFeedback(
      message: result.feedback,
      explanation: result.explanation,
      safeHabit: result.safeHabit,
      correct: result.correct,
    );
    state = GameSessionState.evaluated;
    notifyListeners();
    return result;
  }

  LearningGameEvaluation submitDecisionOutcome(String optionId) {
    if (state != GameSessionState.answering ||
        currentChallenge?.kind != LearningGameKind.decision) {
      throw StateError('A decision outcome is not ready');
    }
    final challenge = currentChallenge!;
    final valid = challenge.decisionBranches
        .expand((branch) => branch.outcomes)
        .any((outcome) => outcome.id == optionId);
    if (!valid) throw StateError('Unknown decision outcome');
    selectedOptionIds
      ..clear()
      ..add(optionId);
    return submit();
  }

  void finishEarly() {
    if (state == GameSessionState.complete || state == GameSessionState.ready) {
      return;
    }
    state = GameSessionState.complete;
    notifyListeners();
  }

  void showExplanation() {
    if (state != GameSessionState.evaluated) return;
    state = GameSessionState.explanation;
    notifyListeners();
  }

  void prepareNext() {
    final inlineReviewed =
        state == GameSessionState.evaluated &&
        (currentChallenge?.kind == LearningGameKind.findClues ||
            currentChallenge?.kind == LearningGameKind.urlPart);
    if (state != GameSessionState.explanation && !inlineReviewed) return;
    if (currentIndex == sessionChallenges.length - 1) {
      state = GameSessionState.complete;
    } else {
      state = GameSessionState.next;
    }
    notifyListeners();
  }

  void continueFromNext() {
    if (state != GameSessionState.next) return;
    currentIndex += 1;
    selectedOptionIds.clear();
    feedback = null;
    state = GameSessionState.answering;
    notifyListeners();
  }

  void replay() {
    replayNumber += 1;
    start(mode: difficulty);
  }

  int _rank(String challengeId) {
    var hash = 0x811c9dc5;
    final material = '${definition.id}:$difficulty:$replayNumber:$challengeId';
    for (final unit in material.codeUnits) {
      hash ^= unit;
      hash = (hash * 0x01000193) & 0x7fffffff;
    }
    return hash;
  }
}
