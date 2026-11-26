import 'dart:collection';

typedef GameJson = Map<String, Object?>;

const learningGameSchemaVersion = '1.1.0';
const learningGameCatalogVersion = 'learning-games-catalog-1.1.0';
const expectedLearningGameCatalogDigest =
    'b84f7daa3a179ee91ce7c84371bc1cab73dca8a0f78599f64b99ff3b4917db40';

enum LearningGameKind { classify, findClues, urlPart, decision }

enum LearningGameDifficulty { beginner, advanced }

enum LearningGameSurface { sms, email, url, qr, screenshot, scenario }

LearningGameKind _kind(String value) => switch (value) {
  'CLASSIFY' => LearningGameKind.classify,
  'FIND_CLUES' => LearningGameKind.findClues,
  'URL_PART' => LearningGameKind.urlPart,
  'DECISION' => LearningGameKind.decision,
  _ => throw FormatException('Unknown game kind: $value'),
};

LearningGameDifficulty _difficulty(String value) => switch (value) {
  'beginner' => LearningGameDifficulty.beginner,
  'advanced' => LearningGameDifficulty.advanced,
  _ => throw FormatException('Unknown game difficulty: $value'),
};

LearningGameSurface _surface(String value) => switch (value) {
  'sms' => LearningGameSurface.sms,
  'email' => LearningGameSurface.email,
  'url' => LearningGameSurface.url,
  'qr' => LearningGameSurface.qr,
  'screenshot' => LearningGameSurface.screenshot,
  'scenario' => LearningGameSurface.scenario,
  _ => throw FormatException('Unknown game surface: $value'),
};

final class LearningGameCatalogSnapshot {
  const LearningGameCatalogSnapshot({
    required this.schemaVersion,
    required this.catalogDigest,
    required this.catalog,
    required this.offline,
  });

  factory LearningGameCatalogSnapshot.fromJson(
    GameJson json, {
    bool offline = false,
  }) {
    _expectKeys(json, const {'schema_version', 'catalog_digest', 'catalog'});
    final schemaVersion = _string(json, 'schema_version');
    final digest = _string(json, 'catalog_digest');
    if (schemaVersion != learningGameSchemaVersion || digest.length != 64) {
      throw const FormatException('Unsupported game catalog snapshot');
    }
    return LearningGameCatalogSnapshot(
      schemaVersion: schemaVersion,
      catalogDigest: digest,
      catalog: LearningGameCatalog.fromJson(_object(json, 'catalog')),
      offline: offline,
    );
  }

  final String schemaVersion;
  final String catalogDigest;
  final LearningGameCatalog catalog;
  final bool offline;
}

final class LearningGameCatalog {
  const LearningGameCatalog({required this.version, required this.games});

  factory LearningGameCatalog.fromJson(GameJson json) {
    _expectKeys(json, const {
      'schema_version',
      'catalog_version',
      'locale',
      'games',
    });
    if (_string(json, 'schema_version') != learningGameSchemaVersion ||
        _string(json, 'catalog_version') != learningGameCatalogVersion ||
        _string(json, 'locale') != 'en-US') {
      throw const FormatException('Unsupported game catalog');
    }
    final games = _objects(
      json,
      'games',
    ).map(LearningGameDefinition.fromJson).toList(growable: false);
    if (games.length != 4 ||
        games.map((game) => game.id).toSet().length != games.length) {
      throw const FormatException('Incomplete game catalog');
    }
    return LearningGameCatalog(
      version: _string(json, 'catalog_version'),
      games: games,
    );
  }

  final String version;
  final List<LearningGameDefinition> games;

  LearningGameDefinition? game(String id) {
    for (final game in games) {
      if (game.id == id) return game;
    }
    return null;
  }
}

final class LearningGameDefinition {
  const LearningGameDefinition({
    required this.id,
    required this.version,
    required this.title,
    required this.summary,
    required this.instructions,
    required this.minutes,
    required this.motif,
    required this.conceptIds,
    required this.difficultyModes,
    required this.sessionSize,
    required this.challenges,
  });

  factory LearningGameDefinition.fromJson(GameJson json) {
    _expectKeys(json, const {
      'game_id',
      'version',
      'title',
      'summary',
      'instructions',
      'minutes',
      'motif',
      'concept_ids',
      'difficulty_modes',
      'session_size',
      'challenges',
    });
    final challenges = _objects(
      json,
      'challenges',
    ).map(LearningGameChallenge.fromJson).toList(growable: false);
    return LearningGameDefinition(
      id: _string(json, 'game_id'),
      version: _string(json, 'version'),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      instructions: _string(json, 'instructions'),
      minutes: _string(json, 'minutes'),
      motif: _string(json, 'motif'),
      conceptIds: _strings(json, 'concept_ids'),
      difficultyModes: _strings(
        json,
        'difficulty_modes',
      ).map(_difficulty).toList(growable: false),
      sessionSize: _integer(json, 'session_size'),
      challenges: challenges,
    );
  }

  final String id;
  final String version;
  final String title;
  final String summary;
  final String instructions;
  final String minutes;
  final String motif;
  final List<String> conceptIds;
  final List<LearningGameDifficulty> difficultyModes;
  final int sessionSize;
  final List<LearningGameChallenge> challenges;
}

final class LearningGameOption {
  const LearningGameOption({
    required this.id,
    required this.label,
    required this.detail,
  });

  factory LearningGameOption.fromJson(GameJson json) {
    _expectKeys(json, const {'option_id', 'label', 'detail'});
    return LearningGameOption(
      id: _string(json, 'option_id'),
      label: _string(json, 'label'),
      detail: _string(json, 'detail'),
    );
  }

  final String id;
  final String label;
  final String detail;
}

final class LearningGameDecisionOutcome {
  const LearningGameDecisionOutcome({
    required this.id,
    required this.label,
    required this.sceneChange,
    required this.success,
    required this.explanation,
  });

  factory LearningGameDecisionOutcome.fromJson(GameJson json) {
    _expectKeys(json, const {
      'option_id',
      'label',
      'scene_change',
      'outcome',
      'explanation',
    });
    final outcome = _string(json, 'outcome');
    if (outcome != 'SUCCESS' && outcome != 'FAIL') {
      throw const FormatException('Invalid decision outcome');
    }
    return LearningGameDecisionOutcome(
      id: _string(json, 'option_id'),
      label: _string(json, 'label'),
      sceneChange: _string(json, 'scene_change'),
      success: outcome == 'SUCCESS',
      explanation: _string(json, 'explanation'),
    );
  }

  final String id;
  final String label;
  final String sceneChange;
  final bool success;
  final String explanation;
}

final class LearningGameDecisionBranch {
  const LearningGameDecisionBranch({
    required this.choiceId,
    required this.consequence,
    required this.followUpPrompt,
    required this.outcomes,
  });

  factory LearningGameDecisionBranch.fromJson(GameJson json) {
    _expectKeys(json, const {
      'choice_id',
      'consequence',
      'follow_up_prompt',
      'outcomes',
    });
    final outcomes = _objects(
      json,
      'outcomes',
    ).map(LearningGameDecisionOutcome.fromJson).toList(growable: false);
    if (outcomes.length != 2 ||
        outcomes.map((item) => item.success).toSet().length != 2) {
      throw const FormatException('A decision branch requires two outcomes');
    }
    return LearningGameDecisionBranch(
      choiceId: _string(json, 'choice_id'),
      consequence: _string(json, 'consequence'),
      followUpPrompt: _string(json, 'follow_up_prompt'),
      outcomes: outcomes,
    );
  }

  final String choiceId;
  final String consequence;
  final String followUpPrompt;
  final List<LearningGameDecisionOutcome> outcomes;
}

final class LearningGameChallenge {
  const LearningGameChallenge({
    required this.id,
    required this.kind,
    required this.difficulty,
    required this.title,
    required this.prompt,
    required this.surface,
    required this.surfaceLines,
    required this.options,
    required this.correctOptionIds,
    required this.successFeedback,
    required this.retryFeedback,
    required this.explanation,
    required this.safeHabit,
    required this.conceptIds,
    required this.decisionBranches,
    this.technicalDetail,
  });

  factory LearningGameChallenge.fromJson(GameJson json) {
    _expectKeys(json, const {
      'challenge_id',
      'kind',
      'difficulty',
      'title',
      'prompt',
      'surface_kind',
      'surface_lines',
      'options',
      'correct_option_ids',
      'success_feedback',
      'retry_feedback',
      'explanation',
      'safe_habit',
      'concept_ids',
      'technical_detail',
      'decision_branches',
    });
    final options = _objects(
      json,
      'options',
    ).map(LearningGameOption.fromJson).toList(growable: false);
    final correct = _strings(json, 'correct_option_ids');
    final decisionBranches = _optionalObjects(
      json,
      'decision_branches',
    ).map(LearningGameDecisionBranch.fromJson).toList(growable: false);
    final optionIds = options.map((option) => option.id).toSet();
    final authorityIds = decisionBranches.isEmpty
        ? optionIds
        : decisionBranches
              .expand((branch) => branch.outcomes)
              .map((outcome) => outcome.id)
              .toSet();
    if (correct.isEmpty || !authorityIds.containsAll(correct)) {
      throw const FormatException('Invalid game answer authority');
    }
    return LearningGameChallenge(
      id: _string(json, 'challenge_id'),
      kind: _kind(_string(json, 'kind')),
      difficulty: _difficulty(_string(json, 'difficulty')),
      title: _string(json, 'title'),
      prompt: _string(json, 'prompt'),
      surface: _surface(_string(json, 'surface_kind')),
      surfaceLines: _strings(json, 'surface_lines'),
      options: options,
      correctOptionIds: correct,
      successFeedback: _string(json, 'success_feedback'),
      retryFeedback: _string(json, 'retry_feedback'),
      explanation: _string(json, 'explanation'),
      safeHabit: _string(json, 'safe_habit'),
      conceptIds: _strings(json, 'concept_ids'),
      decisionBranches: decisionBranches,
      technicalDetail: _optionalString(json, 'technical_detail'),
    );
  }

  final String id;
  final LearningGameKind kind;
  final LearningGameDifficulty difficulty;
  final String title;
  final String prompt;
  final LearningGameSurface surface;
  final List<String> surfaceLines;
  final List<LearningGameOption> options;
  final List<String> correctOptionIds;
  final String successFeedback;
  final String retryFeedback;
  final String explanation;
  final String safeHabit;
  final List<String> conceptIds;
  final List<LearningGameDecisionBranch> decisionBranches;
  final String? technicalDetail;

  LearningGameEvaluation evaluate(Iterable<String> selection) {
    final selected = SplayTreeSet<String>.from(selection);
    final authority = SplayTreeSet<String>.from(correctOptionIds);
    if (selected.isEmpty ||
        !(kind == LearningGameKind.decision
                ? decisionBranches
                      .expand((branch) => branch.outcomes)
                      .map((outcome) => outcome.id)
                      .toSet()
                : options.map((option) => option.id).toSet())
            .containsAll(selected)) {
      throw const FormatException('Invalid game selection');
    }
    final correct = kind == LearningGameKind.decision
        ? selected.length == 1 && authority.containsAll(selected)
        : _setsEqual(selected, authority);
    final (earned, available) = switch (kind) {
      LearningGameKind.findClues => (
        (selected.intersection(authority).length -
                selected.difference(authority).length)
            .clamp(0, authority.length),
        authority.length,
      ),
      _ => (correct ? 1 : 0, 1),
    };
    return LearningGameEvaluation(
      correct: correct,
      earnedPoints: earned,
      availablePoints: available,
      feedback: correct ? successFeedback : retryFeedback,
      explanation: explanation,
      safeHabit: safeHabit,
    );
  }
}

final class LearningGameEvaluation {
  const LearningGameEvaluation({
    required this.correct,
    required this.earnedPoints,
    required this.availablePoints,
    required this.feedback,
    required this.explanation,
    required this.safeHabit,
  });

  final bool correct;
  final int earnedPoints;
  final int availablePoints;
  final String feedback;
  final String explanation;
  final String safeHabit;
}

bool _setsEqual(Set<String> left, Set<String> right) =>
    left.length == right.length && left.containsAll(right);

GameJson _object(GameJson json, String key) {
  final value = json[key];
  if (value is Map<String, Object?>) return value;
  if (value is Map<String, dynamic>) return value.cast<String, Object?>();
  throw FormatException('$key must be an object');
}

List<GameJson> _objects(GameJson json, String key) {
  final value = json[key];
  if (value is! List<Object?>) throw FormatException('$key must be a list');
  return value
      .map((item) {
        if (item is Map<String, Object?>) return item;
        if (item is Map<String, dynamic>) return item.cast<String, Object?>();
        throw FormatException('$key contains a non-object');
      })
      .toList(growable: false);
}

List<GameJson> _optionalObjects(GameJson json, String key) {
  if (!json.containsKey(key)) return const [];
  return _objects(json, key);
}

String _string(GameJson json, String key) {
  final value = json[key];
  if (value is String && value.isNotEmpty) return value;
  throw FormatException('$key must be a non-empty string');
}

String? _optionalString(GameJson json, String key) {
  final value = json[key];
  if (value == null) return null;
  if (value is String && value.isNotEmpty) return value;
  throw FormatException('$key must be null or a non-empty string');
}

int _integer(GameJson json, String key) {
  final value = json[key];
  if (value is int) return value;
  throw FormatException('$key must be an integer');
}

List<String> _strings(GameJson json, String key) {
  final value = json[key];
  if (value is! List<Object?> ||
      value.any((item) => item is! String || item.isEmpty)) {
    throw FormatException('$key must contain non-empty strings');
  }
  return value.cast<String>();
}

void _expectKeys(GameJson json, Set<String> allowed) {
  final unexpected = json.keys.toSet().difference(allowed);
  if (unexpected.isNotEmpty) {
    throw FormatException('Unexpected game fields: ${unexpected.join(', ')}');
  }
}
