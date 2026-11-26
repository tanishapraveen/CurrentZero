import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../../education/data/education_api.dart';
import '../../education/domain/education_models.dart';
import '../data/result_experience_api.dart';
import '../domain/result_experience_models.dart';

enum ResultLayerState { idle, loading, ready, failure }

enum ResultAnswerState { idle, loading, answered, failure }

final class ResultExperienceController extends ChangeNotifier {
  factory ResultExperienceController({
    required ResultExperienceGateway resultGateway,
    required EducationGateway educationGateway,
    required String analysisId,
  }) =>
      ResultExperienceController._(resultGateway, educationGateway, analysisId);

  ResultExperienceController._(
    this._resultGateway,
    this._educationGateway,
    this._analysisId,
  );

  final ResultExperienceGateway _resultGateway;
  final EducationGateway _educationGateway;
  final String _analysisId;

  ResultLayerState compositionState = ResultLayerState.idle;
  ResultLayerState knowledgeState = ResultLayerState.idle;
  ResultLayerState summaryState = ResultLayerState.idle;
  ResultAnswerState answerState = ResultAnswerState.idle;
  ResultExperience? experience;
  KnowledgeCheck? knowledgeCheck;
  TodayYouLearned? todayYouLearned;
  KnowledgeCheckAnswerResult? answerResult;
  KnowledgeCheckAnswerResult? _practiceReference;
  bool get isPractice => _practiceReference != null;
  String? compositionError;
  String? knowledgeError;
  String? summaryError;
  String? answerError;
  bool _disposed = false;

  Future<void> load() async {
    await Future.wait([
      loadComposition(),
      _loadKnowledgeCheck(),
      _loadTodayYouLearned(),
    ]);
  }

  Future<void> loadComposition() async {
    compositionState = ResultLayerState.loading;
    experience = null;
    compositionError = null;
    _notify();
    try {
      experience = await _resultGateway.loadResultExperience(_analysisId);
      compositionState = ResultLayerState.ready;
    } on ApiException catch (error) {
      compositionError = error.message;
      compositionState = ResultLayerState.failure;
    } on FormatException {
      compositionError = 'The explanation could not be read. Try again.';
      compositionState = ResultLayerState.failure;
    } on Object {
      compositionError = 'The explanation could not be loaded. Try again.';
      compositionState = ResultLayerState.failure;
    }
    _notify();
  }

  Future<void> _loadKnowledgeCheck() async {
    knowledgeState = ResultLayerState.loading;
    knowledgeCheck = null;
    knowledgeError = null;
    answerState = ResultAnswerState.idle;
    answerResult = null;
    _practiceReference = null;
    answerError = null;
    _notify();
    try {
      knowledgeCheck = await _educationGateway.loadKnowledgeCheck(_analysisId);
      knowledgeState = ResultLayerState.ready;
    } on ApiException catch (error) {
      knowledgeError = error.message;
      knowledgeState = ResultLayerState.failure;
    } on Object {
      knowledgeError = 'The Knowledge Check could not be loaded.';
      knowledgeState = ResultLayerState.failure;
    }
    _notify();
  }

  Future<void> retryKnowledgeCheck() => _loadKnowledgeCheck();

  Future<void> _loadTodayYouLearned() async {
    summaryState = ResultLayerState.loading;
    todayYouLearned = null;
    summaryError = null;
    _notify();
    try {
      todayYouLearned = await _educationGateway.loadTodayYouLearned(
        _analysisId,
      );
      summaryState = ResultLayerState.ready;
    } on ApiException catch (error) {
      summaryError = error.message;
      summaryState = ResultLayerState.failure;
    } on Object {
      summaryError = 'The learning summary could not be loaded.';
      summaryState = ResultLayerState.failure;
    }
    _notify();
  }

  Future<void> retryTodayYouLearned() => _loadTodayYouLearned();

  Future<void> answer(String selectedAnswerId) async {
    final check = knowledgeCheck;
    if (check?.status != KnowledgeCheckStatus.available ||
        check?.checkId == null ||
        answerState == ResultAnswerState.loading ||
        answerState == ResultAnswerState.answered ||
        !check!.options.any((option) => option.answerId == selectedAnswerId)) {
      return;
    }
    final reference = _practiceReference;
    if (reference != null) {
      // Practice uses only the answer already validated by the server. It does
      // not overwrite the first attempt or create additional progress events.
      answerResult = KnowledgeCheckAnswerResult(
        analysisId: reference.analysisId,
        checkId: reference.checkId,
        conceptId: reference.conceptId,
        selectedAnswerId: selectedAnswerId,
        correctAnswerId: reference.correctAnswerId,
        correct: selectedAnswerId == reference.correctAnswerId,
        explanation: reference.explanation,
      );
      answerState = ResultAnswerState.answered;
      _notify();
      return;
    }
    answerState = ResultAnswerState.loading;
    answerResult = null;
    answerError = null;
    _notify();
    try {
      answerResult = await _educationGateway.answerKnowledgeCheck(
        analysisId: _analysisId,
        checkId: check.checkId!,
        selectedAnswerId: selectedAnswerId,
      );
      answerState = ResultAnswerState.answered;
    } on ApiException catch (error) {
      answerError = error.message;
      answerState = ResultAnswerState.failure;
    } on Object {
      answerError = "We couldn't check your answer. Try again.";
      answerState = ResultAnswerState.failure;
    }
    _notify();
  }

  void startPractice() {
    if (answerState != ResultAnswerState.answered || answerResult == null) {
      return;
    }
    _practiceReference ??= answerResult;
    answerResult = null;
    answerError = null;
    answerState = ResultAnswerState.idle;
    _notify();
  }

  void _notify() {
    if (!_disposed) notifyListeners();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
