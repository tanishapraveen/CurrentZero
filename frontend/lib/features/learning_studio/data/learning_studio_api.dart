import 'dart:convert';

import 'package:flutter/services.dart';

import '../../../core/network/analysis_api_client.dart';
import '../domain/learning_game_models.dart';
import '../domain/learning_studio_models.dart';

abstract interface class LearningStudioGateway {
  Future<LearningCatalogSnapshot> loadCatalog();
  Future<LearningProgress> loadProgress();
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  });
}

abstract interface class LearningGameGateway {
  Future<LearningGameCatalogSnapshot> loadGameCatalog();
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  });
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  });
}

final class HttpLearningStudioGateway
    implements LearningStudioGateway, LearningGameGateway {
  const HttpLearningStudioGateway(this._client);

  final AnalysisApiClient _client;

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async =>
      LearningCatalogSnapshot.fromJson(
        await _client.getPublic('/api/v2/learning/catalog'),
      );

  @override
  Future<LearningProgress> loadProgress() async =>
      LearningProgress.fromJson(await _client.get('/api/v2/learning/progress'));

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) async {
    final request = <String, Object?>{
      'schema_version': learningStudioSchemaVersion,
      'event_id': eventId,
      'event_kind': eventKind,
      'catalog_version': learningStudioCatalogVersion,
      'activity_id': lesson.lessonId,
      'content_version': lesson.version,
      'component_id': component.componentId,
    };
    if (selectedAnswerId != null) {
      request['selected_answer_id'] = selectedAnswerId;
    }
    final response = await _client.post(
      '/api/v2/learning/progress/events',
      request,
    );
    final activity = jsonMap(response['activity']);
    return LearningProgress(
      totalXp: activity['xp_awarded'] as int,
      activities: [LearningActivityProgress.fromJson(activity)],
    );
  }

  @override
  Future<LearningGameCatalogSnapshot> loadGameCatalog() async =>
      LearningGameCatalogSnapshot.fromJson(
        await _client.getPublic('/api/v2/learning/games/catalog'),
      );

  @override
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  }) => _recordGameEvent(
    eventId: eventId,
    eventKind: 'game_challenge_answered',
    game: game,
    componentId: challenge.id,
    selectedOptionIds: selectedOptionIds,
  );

  @override
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  }) => _recordGameEvent(
    eventId: eventId,
    eventKind: 'game_completed',
    game: game,
    componentId: 'session_complete',
    selectedOptionIds: const [],
  );

  Future<LearningProgress> _recordGameEvent({
    required String eventId,
    required String eventKind,
    required LearningGameDefinition game,
    required String componentId,
    required List<String> selectedOptionIds,
  }) async {
    final response = await _client.post('/api/v2/learning/progress/events', {
      'schema_version': learningStudioSchemaVersion,
      'event_id': eventId,
      'event_kind': eventKind,
      'catalog_version': learningGameCatalogVersion,
      'activity_id': game.id,
      'content_version': game.version,
      'component_id': componentId,
      'selected_answer_ids': selectedOptionIds,
    });
    final activity = jsonMap(response['activity']);
    return LearningProgress(
      totalXp: activity['xp_awarded'] as int,
      activities: [LearningActivityProgress.fromJson(activity)],
    );
  }
}

final class BundledLearningStudioGateway
    implements LearningStudioGateway, LearningGameGateway {
  const BundledLearningStudioGateway(this._bundle);

  final AssetBundle _bundle;

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async {
    final raw = await _bundle.loadString(
      'assets/learning/v2/catalog.v2.snapshot.json',
    );
    final decoded = jsonDecode(raw);
    if (decoded is! Map<String, Object?>) {
      throw const FormatException('Bundled catalog is not an object');
    }
    final snapshot = LearningCatalogSnapshot.fromJson(decoded, offline: true);
    if (snapshot.catalogDigest != expectedLearningCatalogDigest) {
      throw const FormatException('Bundled learning catalog digest mismatch');
    }
    return snapshot;
  }

  @override
  Future<LearningProgress> loadProgress() {
    throw UnsupportedError('Bundled content does not persist progress');
  }

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) {
    throw UnsupportedError('Bundled content does not persist progress');
  }

  @override
  Future<LearningGameCatalogSnapshot> loadGameCatalog() async {
    final raw = await _bundle.loadString(
      'assets/learning/v2/games.v1.snapshot.json',
    );
    final decoded = jsonDecode(raw);
    if (decoded is! Map<String, Object?>) {
      throw const FormatException('Bundled game catalog is not an object');
    }
    final snapshot = LearningGameCatalogSnapshot.fromJson(
      decoded,
      offline: true,
    );
    if (snapshot.catalogDigest != expectedLearningGameCatalogDigest) {
      throw const FormatException('Bundled game catalog digest mismatch');
    }
    return snapshot;
  }

  @override
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  }) {
    throw UnsupportedError('Bundled content does not persist game progress');
  }

  @override
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  }) {
    throw UnsupportedError('Bundled content does not persist game progress');
  }
}

final class ResilientLearningStudioGateway
    implements LearningStudioGateway, LearningGameGateway {
  const ResilientLearningStudioGateway({
    required this.remote,
    required this.bundled,
  });

  final LearningStudioGateway remote;
  final LearningStudioGateway bundled;

  @override
  Future<LearningCatalogSnapshot> loadCatalog() async {
    try {
      final result = await remote.loadCatalog();
      if (result.catalogDigest != expectedLearningCatalogDigest) {
        throw const FormatException('Server and application catalogs differ');
      }
      return result;
    } on Object {
      return bundled.loadCatalog();
    }
  }

  @override
  Future<LearningProgress> loadProgress() => remote.loadProgress();

  @override
  Future<LearningProgress> recordEvent({
    required String eventId,
    required String eventKind,
    required LearningLesson lesson,
    required LearningComponent component,
    String? selectedAnswerId,
  }) => remote.recordEvent(
    eventId: eventId,
    eventKind: eventKind,
    lesson: lesson,
    component: component,
    selectedAnswerId: selectedAnswerId,
  );

  @override
  Future<LearningGameCatalogSnapshot> loadGameCatalog() async {
    final remoteGames = remote;
    final bundledGames = bundled;
    if (remoteGames is! LearningGameGateway ||
        bundledGames is! LearningGameGateway) {
      throw UnsupportedError('Game catalog gateway is unavailable');
    }
    try {
      final result = await (remoteGames as LearningGameGateway)
          .loadGameCatalog();
      if (result.catalogDigest != expectedLearningGameCatalogDigest) {
        throw const FormatException(
          'Server and application game catalogs differ',
        );
      }
      return result;
    } on Object {
      return (bundledGames as LearningGameGateway).loadGameCatalog();
    }
  }

  @override
  Future<LearningProgress> recordGameChallenge({
    required String eventId,
    required LearningGameDefinition game,
    required LearningGameChallenge challenge,
    required List<String> selectedOptionIds,
  }) {
    final remoteGames = remote;
    if (remoteGames is! LearningGameGateway) {
      throw UnsupportedError('Game progress gateway is unavailable');
    }
    return (remoteGames as LearningGameGateway).recordGameChallenge(
      eventId: eventId,
      game: game,
      challenge: challenge,
      selectedOptionIds: selectedOptionIds,
    );
  }

  @override
  Future<LearningProgress> completeGame({
    required String eventId,
    required LearningGameDefinition game,
  }) {
    final remoteGames = remote;
    if (remoteGames is! LearningGameGateway) {
      throw UnsupportedError('Game progress gateway is unavailable');
    }
    return (remoteGames as LearningGameGateway).completeGame(
      eventId: eventId,
      game: game,
    );
  }
}
