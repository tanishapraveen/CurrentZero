typedef JsonObject = Map<String, Object?>;

const learningStudioSchemaVersion = '2.0.0';
const learningStudioCatalogVersion = 'learning-studio-catalog-2.0.0';
const expectedLearningCatalogDigest =
    'c8ded9ba4f1d086f4babe1462d7997aae5c7212073a5dd28eca75e66970b5367';

enum LearningPathId { foundations, detectionSkills, advanced }

enum LearningComponentKind {
  textBlock,
  keyIdea,
  rememberCard,
  diagram,
  interactiveExample,
  redFlagReveal,
  multipleChoice,
  scenarioDecision,
  flashcardSet,
  technicalDeepDive,
  tryThisSkill,
  historicalConnection,
  summary,
  knowledgeCheck,
}

LearningPathId _pathId(String value) => switch (value) {
  'foundations' => LearningPathId.foundations,
  'detection_skills' => LearningPathId.detectionSkills,
  'advanced' => LearningPathId.advanced,
  _ => throw FormatException('Unknown learning path: $value'),
};

LearningComponentKind _componentKind(String value) => switch (value) {
  'TEXT_BLOCK' => LearningComponentKind.textBlock,
  'KEY_IDEA' => LearningComponentKind.keyIdea,
  'REMEMBER_CARD' => LearningComponentKind.rememberCard,
  'DIAGRAM' => LearningComponentKind.diagram,
  'INTERACTIVE_EXAMPLE' => LearningComponentKind.interactiveExample,
  'RED_FLAG_REVEAL' => LearningComponentKind.redFlagReveal,
  'MULTIPLE_CHOICE' => LearningComponentKind.multipleChoice,
  'SCENARIO_DECISION' => LearningComponentKind.scenarioDecision,
  'FLASHCARD_SET' => LearningComponentKind.flashcardSet,
  'TECHNICAL_DEEP_DIVE' => LearningComponentKind.technicalDeepDive,
  'TRY_THIS_SKILL' => LearningComponentKind.tryThisSkill,
  'HISTORICAL_CONNECTION' => LearningComponentKind.historicalConnection,
  'SUMMARY' => LearningComponentKind.summary,
  'KNOWLEDGE_CHECK' => LearningComponentKind.knowledgeCheck,
  _ => throw FormatException('Unknown learning component: $value'),
};

final class LearningCatalogSnapshot {
  const LearningCatalogSnapshot({
    required this.schemaVersion,
    required this.catalogDigest,
    required this.catalog,
    required this.offline,
  });

  factory LearningCatalogSnapshot.fromJson(
    JsonObject json, {
    bool offline = false,
  }) {
    _expectKeys(json, const {'schema_version', 'catalog_digest', 'catalog'});
    final schemaVersion = _string(json, 'schema_version');
    final digest = _string(json, 'catalog_digest');
    if (schemaVersion != learningStudioSchemaVersion || digest.length != 64) {
      throw const FormatException('Unsupported Learning Studio snapshot');
    }
    return LearningCatalogSnapshot(
      schemaVersion: schemaVersion,
      catalogDigest: digest,
      catalog: LearningCatalog.fromJson(_object(json, 'catalog')),
      offline: offline,
    );
  }

  final String schemaVersion;
  final String catalogDigest;
  final LearningCatalog catalog;
  final bool offline;
}

final class LearningCatalog {
  const LearningCatalog({
    required this.catalogVersion,
    required this.concepts,
    required this.paths,
    required this.lessons,
    required this.flashcardDecks,
    required this.gamePreviews,
    required this.incidentPreviews,
  });

  factory LearningCatalog.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'schema_version',
      'catalog_version',
      'locale',
      'concepts',
      'paths',
      'lessons',
      'flashcard_decks',
      'game_previews',
      'incident_previews',
    });
    if (_string(json, 'schema_version') != learningStudioSchemaVersion ||
        _string(json, 'catalog_version') != learningStudioCatalogVersion ||
        _string(json, 'locale') != 'en-US') {
      throw const FormatException('Unsupported Learning Studio catalog');
    }
    final result = LearningCatalog(
      catalogVersion: _string(json, 'catalog_version'),
      concepts: _objects(
        json,
        'concepts',
      ).map(LearningConcept.fromJson).toList(),
      paths: _objects(json, 'paths').map(LearningPath.fromJson).toList(),
      lessons: _objects(json, 'lessons').map(LearningLesson.fromJson).toList(),
      flashcardDecks: _objects(
        json,
        'flashcard_decks',
      ).map(FlashcardDeck.fromJson).toList(),
      gamePreviews: _objects(
        json,
        'game_previews',
      ).map(LearningPreview.fromJson).toList(),
      incidentPreviews: _objects(
        json,
        'incident_previews',
      ).map(LearningPreview.fromJson).toList(),
    );
    final lessonIds = result.lessons.map((item) => item.lessonId).toSet();
    if (result.lessons.length < 18 ||
        result.paths.length != 3 ||
        lessonIds.length != result.lessons.length) {
      throw const FormatException('Incomplete Learning Studio catalog');
    }
    return result;
  }

  final String catalogVersion;
  final List<LearningConcept> concepts;
  final List<LearningPath> paths;
  final List<LearningLesson> lessons;
  final List<FlashcardDeck> flashcardDecks;
  final List<LearningPreview> gamePreviews;
  final List<LearningPreview> incidentPreviews;

  LearningLesson? lesson(String id) {
    for (final lesson in lessons) {
      if (lesson.lessonId == id) return lesson;
    }
    return null;
  }

  LearningPath? path(String id) {
    for (final path in paths) {
      if (path.wireId == id) return path;
    }
    return null;
  }

  FlashcardDeck? deck(String id) {
    for (final deck in flashcardDecks) {
      if (deck.deckId == id) return deck;
    }
    return null;
  }
}

final class LearningConcept {
  const LearningConcept({required this.id, required this.title});

  factory LearningConcept.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'concept_id',
      'title',
      'summary',
      'v1_concept_ids',
    });
    return LearningConcept(
      id: _string(json, 'concept_id'),
      title: _string(json, 'title'),
    );
  }

  final String id;
  final String title;
}

final class LearningPath {
  const LearningPath({
    required this.pathId,
    required this.title,
    required this.summary,
    required this.order,
    required this.lessonIds,
  });

  factory LearningPath.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'path_id',
      'title',
      'summary',
      'order',
      'lesson_ids',
    });
    return LearningPath(
      pathId: _pathId(_string(json, 'path_id')),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      order: _integer(json, 'order'),
      lessonIds: _strings(json, 'lesson_ids'),
    );
  }

  final LearningPathId pathId;
  final String title;
  final String summary;
  final int order;
  final List<String> lessonIds;

  String get wireId => switch (pathId) {
    LearningPathId.foundations => 'foundations',
    LearningPathId.detectionSkills => 'detection_skills',
    LearningPathId.advanced => 'advanced',
  };
}

final class LearningLesson {
  const LearningLesson({
    required this.lessonId,
    required this.version,
    required this.pathId,
    required this.order,
    required this.title,
    required this.summary,
    required this.estimatedMinutes,
    required this.prerequisiteIds,
    required this.components,
  });

  factory LearningLesson.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'lesson_id',
      'version',
      'path_id',
      'order',
      'title',
      'summary',
      'estimated_minutes',
      'prerequisite_ids',
      'concept_ids',
      'components',
      'game_links',
      'accessibility',
      'provenance',
    });
    return LearningLesson(
      lessonId: _string(json, 'lesson_id'),
      version: _string(json, 'version'),
      pathId: _pathId(_string(json, 'path_id')),
      order: _integer(json, 'order'),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      estimatedMinutes: _integer(json, 'estimated_minutes'),
      prerequisiteIds: _strings(json, 'prerequisite_ids'),
      components: _objects(
        json,
        'components',
      ).map(LearningComponent.fromJson).toList(),
    );
  }

  final String lessonId;
  final String version;
  final LearningPathId pathId;
  final int order;
  final String title;
  final String summary;
  final int estimatedMinutes;
  final List<String> prerequisiteIds;
  final List<LearningComponent> components;

  LearningComponent get completionComponent => components.firstWhere(
    (item) =>
        item.kind == LearningComponentKind.summary ||
        item.kind == LearningComponentKind.rememberCard,
  );
}

final class LearningComponent {
  const LearningComponent({
    required this.componentId,
    required this.kind,
    required this.conceptIds,
    required this.data,
  });

  factory LearningComponent.fromJson(JsonObject json) {
    const common = {'component_id', 'kind', 'concept_ids'};
    final kind = _componentKind(_string(json, 'kind'));
    final allowed = switch (kind) {
      LearningComponentKind.textBlock => {...common, 'heading', 'body'},
      LearningComponentKind.keyIdea => {...common, 'title', 'body'},
      LearningComponentKind.rememberCard => {...common, 'title', 'takeaway'},
      LearningComponentKind.diagram => {
        ...common,
        'title',
        'nodes',
        'edges',
        'text_alternative',
      },
      LearningComponentKind.interactiveExample => {
        ...common,
        'title',
        'prompt',
        'options',
        'best_answer_id',
        'explanation',
      },
      LearningComponentKind.redFlagReveal => {
        ...common,
        'title',
        'example_text',
        'targets',
        'text_alternative',
      },
      LearningComponentKind.multipleChoice => {
        ...common,
        'question',
        'options',
        'correct_answer_id',
        'explanation',
      },
      LearningComponentKind.scenarioDecision => {
        ...common,
        'title',
        'scenario',
        'options',
        'recommended_answer_id',
        'explanation',
      },
      LearningComponentKind.flashcardSet => {...common, 'title', 'cards'},
      LearningComponentKind.technicalDeepDive => {...common, 'title', 'body'},
      LearningComponentKind.tryThisSkill => {
        ...common,
        'title',
        'description',
        'action_label',
        'internal_route',
      },
      LearningComponentKind.historicalConnection => {
        ...common,
        'title',
        'body',
        'incident_id',
      },
      LearningComponentKind.summary => {...common, 'title', 'points'},
      LearningComponentKind.knowledgeCheck => {
        ...common,
        'question',
        'options',
        'correct_answer_id',
        'explanation',
      },
    };
    _expectKeys(json, allowed);
    final concepts = _strings(json, 'concept_ids');
    if (concepts.isEmpty) {
      throw const FormatException('Learning component has no concepts');
    }
    return LearningComponent(
      componentId: _string(json, 'component_id'),
      kind: kind,
      conceptIds: concepts,
      data: Map<String, Object?>.unmodifiable(json),
    );
  }

  final String componentId;
  final LearningComponentKind kind;
  final List<String> conceptIds;
  final JsonObject data;

  String string(String key) => _string(data, key);
  List<String> strings(String key) => _strings(data, key);
  List<JsonObject> objects(String key) => _objects(data, key);

  String? get correctAnswerId => switch (kind) {
    LearningComponentKind.interactiveExample => string('best_answer_id'),
    LearningComponentKind.multipleChoice ||
    LearningComponentKind.knowledgeCheck => string('correct_answer_id'),
    LearningComponentKind.scenarioDecision => string('recommended_answer_id'),
    _ => null,
  };
}

final class Flashcard {
  const Flashcard({
    required this.id,
    required this.front,
    required this.back,
    this.example,
    this.technicalDetail,
  });

  factory Flashcard.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'card_id',
      'concept_ids',
      'difficulty',
      'front',
      'back',
      'example',
      'technical_detail',
    });
    return Flashcard(
      id: _string(json, 'card_id'),
      front: _string(json, 'front'),
      back: _string(json, 'back'),
      example: _optionalString(json, 'example'),
      technicalDetail: _optionalString(json, 'technical_detail'),
    );
  }

  final String id;
  final String front;
  final String back;
  final String? example;
  final String? technicalDetail;
}

final class FlashcardDeck {
  const FlashcardDeck({
    required this.deckId,
    required this.title,
    required this.summary,
    required this.cards,
  });

  factory FlashcardDeck.fromJson(JsonObject json) {
    _expectKeys(json, const {
      'deck_id',
      'version',
      'title',
      'summary',
      'concept_ids',
      'cards',
      'accessibility',
      'provenance',
    });
    return FlashcardDeck(
      deckId: _string(json, 'deck_id'),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      cards: _objects(json, 'cards').map(Flashcard.fromJson).toList(),
    );
  }

  final String deckId;
  final String title;
  final String summary;
  final List<Flashcard> cards;
}

final class LearningPreview {
  const LearningPreview({
    required this.id,
    required this.title,
    required this.summary,
    required this.availability,
    this.year,
  });

  factory LearningPreview.fromJson(JsonObject json) {
    final idKey = json.containsKey('game_id') ? 'game_id' : 'incident_id';
    _expectKeys(json, {
      idKey,
      'version',
      'title',
      'summary',
      'concept_ids',
      'availability',
      if (idKey == 'incident_id') 'year',
    });
    return LearningPreview(
      id: _string(json, idKey),
      title: _string(json, 'title'),
      summary: _string(json, 'summary'),
      availability: _string(json, 'availability'),
      year: json['year'] as int?,
    );
  }

  final String id;
  final String title;
  final String summary;
  final String availability;
  final int? year;
}

final class LearningActivityProgress {
  const LearningActivityProgress({
    required this.activityId,
    this.contentVersion = '1.0.0',
    required this.status,
    required this.lastComponentId,
    required this.earnedPoints,
    required this.availablePoints,
    required this.xpAwarded,
  });

  factory LearningActivityProgress.fromJson(JsonObject json) =>
      LearningActivityProgress(
        activityId: _string(json, 'activity_id'),
        contentVersion: _string(json, 'content_version'),
        status: _string(json, 'status'),
        lastComponentId: _string(json, 'last_component_id'),
        earnedPoints: _integer(json, 'earned_points'),
        availablePoints: _integer(json, 'available_points'),
        xpAwarded: _integer(json, 'xp_awarded'),
      );

  final String activityId;
  final String contentVersion;
  final String status;
  final String lastComponentId;
  final int earnedPoints;
  final int availablePoints;
  final int xpAwarded;
}

final class LearningProgress {
  const LearningProgress({required this.totalXp, required this.activities});

  factory LearningProgress.fromJson(JsonObject json) {
    if (_string(json, 'schema_version') != learningStudioSchemaVersion ||
        _string(json, 'catalog_version') != learningStudioCatalogVersion) {
      throw const FormatException('Unsupported learning progress');
    }
    return LearningProgress(
      totalXp: _integer(json, 'total_xp'),
      activities: _objects(
        json,
        'activities',
      ).map(LearningActivityProgress.fromJson).toList(),
    );
  }

  final int totalXp;
  final List<LearningActivityProgress> activities;
}

JsonObject _object(JsonObject json, String key) {
  final value = json[key];
  if (value is Map<String, Object?>) return value;
  if (value is Map<String, dynamic>) return value.cast<String, Object?>();
  throw FormatException('$key must be an object');
}

List<JsonObject> _objects(JsonObject json, String key) {
  final value = json[key];
  if (value is! List<Object?>) throw FormatException('$key must be a list');
  return value.map((item) {
    if (item is Map<String, Object?>) return item;
    if (item is Map<String, dynamic>) return item.cast<String, Object?>();
    throw FormatException('$key contains a non-object');
  }).toList();
}

String _string(JsonObject json, String key) {
  final value = json[key];
  if (value is String && value.isNotEmpty) return value;
  throw FormatException('$key must be a non-empty string');
}

String? _optionalString(JsonObject json, String key) {
  final value = json[key];
  if (value == null) return null;
  if (value is String && value.isNotEmpty) return value;
  throw FormatException('$key must be null or a non-empty string');
}

int _integer(JsonObject json, String key) {
  final value = json[key];
  if (value is int) return value;
  throw FormatException('$key must be an integer');
}

List<String> _strings(JsonObject json, String key) {
  final value = json[key];
  if (value is! List<Object?>) throw FormatException('$key must be a list');
  if (value.any((item) => item is! String || item.isEmpty)) {
    throw FormatException('$key contains an invalid string');
  }
  return value.cast<String>();
}

void _expectKeys(JsonObject json, Set<String> allowed) {
  final unexpected = json.keys.toSet().difference(allowed);
  if (unexpected.isNotEmpty) {
    throw FormatException('Unexpected fields: ${unexpected.join(', ')}');
  }
}
