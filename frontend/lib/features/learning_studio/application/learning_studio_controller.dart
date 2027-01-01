import 'dart:math';

import 'package:flutter/foundation.dart';

import '../data/learning_studio_api.dart';
import '../domain/daily_puzzle.dart';
import '../domain/foundation_draft.dart';
import '../domain/learning_game_models.dart';
import '../domain/learning_studio_models.dart';

final class LearningStudioController extends ChangeNotifier {
  LearningStudioController(
    this._gateway,
    this._signedIn, {
    this.accountsAvailable = true,
  });

  final bool accountsAvailable;
  final LearningStudioGateway _gateway;
  final bool Function() _signedIn;
  final Random _random = Random.secure();
  bool _lastSignedIn = false;

  final daily = DailyPuzzle();
  final Set<LearningPathId> checkpoints = {};
  final Map<String, int> lessonPages = {};
  final Set<String> _today = {};
  int _day = DailyPuzzle.dayNumber(DateTime.now());
  int goal = 2;
  int get goalCount => _today.length;

  void setGoal(int target) {
    if (target < 1 || target > 3 || target == goal) return;
    goal = target;
    notifyListeners();
  }

  void refreshDay(DateTime now) {
    daily.newDay(now);
    final day = DailyPuzzle.dayNumber(now);
    if (day == _day) return;
    _day = day;
    _today.clear();
    notifyListeners();
  }

  void solveCheckpoint(LearningPathId id) {
    refreshDay(DateTime.now());
    checkpoints.add(id);
    _today.add('checkpoint-${id.name}');
    notifyListeners();
  }

  void rememberPage(LearningLesson lesson, int page) {
    if (!completedLessonIds.contains(lesson.lessonId)) {
      lessonPages[lesson.lessonId] = page;
    }
  }

  @override
  void dispose() {
    daily.dispose();
    super.dispose();
  }

  LearningCatalogSnapshot? snapshot;
  LearningGameCatalogSnapshot? gameSnapshot;
  LearningProgress? serverProgress;
  bool loading = false;
  String? errorMessage;
  String? progressMessage;
  final Map<String, String> answers = <String, String>{};
  final Set<String> revealedComponents = <String>{};
  final Set<String> completedLessonIds = <String>{};
  final Set<String> visitedLessonIds = <String>{};
  final Set<String> completedGameIds = <String>{};
  final Map<String, FoundationDraft> practiceDrafts = {};
  // In-memory checkpoints only. No practice copy or guest answers are sent.
  final Map<String, ({int step, bool review})> casePositions = {};

  LearningCatalog? get catalog => snapshot?.catalog;
  LearningGameCatalog? get gameCatalog => gameSnapshot?.catalog;
  bool get offline => snapshot?.offline ?? false;
  bool get signedIn => _signedIn();

  void accountStateChanged() {
    final current = signedIn;
    if (current == _lastSignedIn) return;
    _lastSignedIn = current;
    answers.clear();
    revealedComponents.clear();
    completedLessonIds.clear();
    visitedLessonIds.clear();
    completedGameIds.clear();
    casePositions.clear();
    practiceDrafts.clear();
    lessonPages.clear();
    checkpoints.clear();
    _today.clear();
    goal = 2;
    daily.newDay(DateTime.now(), reset: true);
    serverProgress = null;
    progressMessage = current
        ? 'Anonymous practice was not attached to this account.'
        : 'Account progress was cleared from this device view.';
    if (current) refreshProgress();
    notifyListeners();
  }

  Future<void> load() async {
    if (loading || snapshot != null) return;
    loading = true;
    errorMessage = null;
    notifyListeners();
    try {
      snapshot = await _gateway.loadCatalog();
      final games = _gateway;
      if (games is LearningGameGateway) {
        gameSnapshot = await (games as LearningGameGateway).loadGameCatalog();
      }
      _lastSignedIn = signedIn;
      if (signedIn) await refreshProgress();
    } on Object {
      errorMessage =
          'Learning Studio could not load. Check the app connection and try again.';
    } finally {
      loading = false;
      notifyListeners();
    }
  }

  Future<void> retry() async {
    snapshot = null;
    await load();
  }

  void visit(LearningLesson lesson) {
    // Deliberately memory-only. Merely opening a lesson is never sent.
    if (visitedLessonIds.lastOrNull == lesson.lessonId) return;
    visitedLessonIds.remove(lesson.lessonId);
    visitedLessonIds.add(lesson.lessonId);
    notifyListeners();
  }

  void reveal(String componentId) {
    if (revealedComponents.add(componentId)) notifyListeners();
  }

  Future<void> answer(
    LearningLesson lesson,
    LearningComponent component,
    String answerId,
  ) async {
    answers[component.componentId] = answerId;
    revealedComponents.add(component.componentId);
    notifyListeners();
    if (!signedIn) {
      progressMessage = 'Practice saved for this session only.';
      notifyListeners();
      return;
    }
    try {
      final event = await _gateway.recordEvent(
        eventId: _uuidV4(),
        eventKind: 'lesson_interaction_answered',
        lesson: lesson,
        component: component,
        selectedAnswerId: answerId,
      );
      _mergeActivity(event.activities.single);
      progressMessage = 'Practice progress saved to your account.';
    } on Object {
      progressMessage =
          'Your answer is still visible here, but account progress could not be saved.';
    }
    notifyListeners();
  }

  Future<void> complete(LearningLesson lesson) async {
    refreshDay(DateTime.now());
    _today.add(lesson.lessonId);
    lessonPages.remove(lesson.lessonId);
    casePositions.remove(lesson.lessonId);
    practiceDrafts.remove(lesson.lessonId);
    completedLessonIds.add(lesson.lessonId);
    notifyListeners();
    if (!signedIn) {
      progressMessage = accountsAvailable
          ? 'Lesson completed for this session. Sign in before a future lesson to save progress.'
          : 'Lesson completed for this session.';
      notifyListeners();
      return;
    }
    try {
      final event = await _gateway.recordEvent(
        eventId: _uuidV4(),
        eventKind: 'lesson_completed',
        lesson: lesson,
        component: lesson.completionComponent,
      );
      _mergeActivity(event.activities.single);
      progressMessage = 'Lesson complete — 20 XP saved.';
    } on Object {
      progressMessage =
          'Lesson complete here, but account progress could not be saved.';
    }
    notifyListeners();
  }

  Future<void> recordGameChallenge(
    LearningGameDefinition game,
    LearningGameChallenge challenge,
    List<String> selectedOptionIds,
  ) async {
    if (!signedIn) {
      progressMessage = 'Game progress is saved for this session only.';
      notifyListeners();
      return;
    }
    final games = _gateway;
    if (games is! LearningGameGateway) return;
    try {
      final progress = await (games as LearningGameGateway).recordGameChallenge(
        eventId: _uuidV4(),
        game: game,
        challenge: challenge,
        selectedOptionIds: selectedOptionIds,
      );
      _mergeActivity(progress.activities.single);
      progressMessage = 'Game practice saved to your account.';
    } on Object {
      progressMessage =
          'Your game can continue, but account progress could not be saved.';
    }
    notifyListeners();
  }

  Future<void> completeGame(LearningGameDefinition game) async {
    completedGameIds.add(game.id);
    if (!signedIn) {
      progressMessage = accountsAvailable
          ? 'Game completed for this session. Sign in before a future round to save progress.'
          : 'Game completed for this session.';
      notifyListeners();
      return;
    }
    final games = _gateway;
    if (games is! LearningGameGateway) return;
    try {
      final progress = await (games as LearningGameGateway).completeGame(
        eventId: _uuidV4(),
        game: game,
      );
      _mergeActivity(progress.activities.single);
      progressMessage =
          'Game complete — unique challenge XP saved without replay farming.';
    } on Object {
      progressMessage =
          'Game complete here, but account progress could not be saved.';
    }
    notifyListeners();
  }

  Future<void> refreshProgress() async {
    if (!signedIn) return;
    try {
      serverProgress = await _gateway.loadProgress();
      final lessonIds =
          catalog?.lessons.map((lesson) => lesson.lessonId).toSet() ?? {};
      completedLessonIds.addAll(
        serverProgress!.activities
            .where(
              (item) =>
                  item.status == 'completed' &&
                  lessonIds.contains(item.activityId) &&
                  catalog?.lesson(item.activityId)?.version ==
                      item.contentVersion,
            )
            .map((item) => item.activityId),
      );
      final gameIds = gameCatalog?.games.map((game) => game.id).toSet() ?? {};
      completedGameIds.addAll(
        serverProgress!.activities
            .where(
              (item) =>
                  item.status == 'completed' &&
                  gameIds.contains(item.activityId) &&
                  gameCatalog?.game(item.activityId)?.version ==
                      item.contentVersion,
            )
            .map((item) => item.activityId),
      );
    } on Object {
      progressMessage = 'Account learning progress is temporarily unavailable.';
    }
  }

  LearningLesson? recommendation() {
    final catalog = this.catalog;
    if (catalog == null) return null;
    for (final path in [...catalog.paths]..sort((a, b) => a.order - b.order)) {
      for (final lessonId in path.lessonIds) {
        if (completedLessonIds.contains(lessonId)) continue;
        final lesson = catalog.lesson(lessonId);
        if (lesson != null &&
            lesson.prerequisiteIds.every(completedLessonIds.contains)) {
          return lesson;
        }
      }
    }
    return null;
  }

  LearningLesson? continueLesson() {
    final catalog = this.catalog;
    if (catalog == null) return null;
    for (final lessonId in visitedLessonIds.toList().reversed) {
      if (completedLessonIds.contains(lessonId)) continue;
      final lesson = catalog.lesson(lessonId);
      if (lesson != null) return lesson;
    }
    for (final activity
        in serverProgress?.activities ?? const <LearningActivityProgress>[]) {
      if (activity.status == 'in_progress' && !completedLessonIds.contains(activity.activityId)) {
        final lesson = catalog.lesson(activity.activityId);
        if (lesson != null && lesson.version == activity.contentVersion) {
          return lesson;
        }
      }
    }
    return null;
  }

  void _mergeActivity(LearningActivityProgress activity) {
    final current = serverProgress;
    final activities = [
      ...?current?.activities.where(
        (item) =>
            item.activityId != activity.activityId ||
            item.contentVersion != activity.contentVersion,
      ),
      activity,
    ];
    if (activity.status == 'completed' &&
        catalog?.lesson(activity.activityId)?.version ==
            activity.contentVersion) {
      completedLessonIds.add(activity.activityId);
    }
    serverProgress = LearningProgress(
      totalXp: activities.fold(0, (sum, item) => sum + item.xpAwarded),
      activities: activities,
    );
  }

  String _uuidV4() {
    final bytes = List<int>.generate(16, (_) => _random.nextInt(256));
    bytes[6] = (bytes[6] & 0x0f) | 0x40;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    final hex = bytes.map((value) => value.toRadixString(16).padLeft(2, '0'));
    final joined = hex.join();
    return '${joined.substring(0, 8)}-${joined.substring(8, 12)}-'
        '${joined.substring(12, 16)}-${joined.substring(16, 20)}-'
        '${joined.substring(20)}';
  }
}
