import 'package:flutter/foundation.dart';

import '../../../core/network/analysis_api_client.dart';
import '../data/education_api.dart';
import '../domain/education_models.dart';

enum EducationViewState { idle, loading, ready, failure }

enum AnswerViewState { idle, loading, answered, failure }

final class EducationController extends ChangeNotifier {
  EducationController(this._gateway, this._analysisId);

  final EducationGateway _gateway;
  final String _analysisId;

  EducationViewState state = EducationViewState.idle;
  AnswerViewState answerState = AnswerViewState.idle;
  InvestigatorReport? investigator;
  KnowledgeCheck? knowledgeCheck;
  TodayYouLearned? todayYouLearned;
  KnowledgeCheckAnswerResult? answerResult;
  String? errorMessage;
  String? answerErrorMessage;
  bool _disposed = false;

  void _notify() {
    if (!_disposed) {
      notifyListeners();
    }
  }

  Future<void> load() async {
    state = EducationViewState.loading;
    answerState = AnswerViewState.idle;
    investigator = null;
    knowledgeCheck = null;
    todayYouLearned = null;
    answerResult = null;
    errorMessage = null;
    answerErrorMessage = null;
    _notify();
    try {
      final investigatorRequest = _gateway.loadInvestigator(_analysisId);
      final knowledgeCheckRequest = _gateway.loadKnowledgeCheck(_analysisId);
      final todayYouLearnedRequest = _gateway.loadTodayYouLearned(_analysisId);
      investigator = await investigatorRequest;
      knowledgeCheck = await knowledgeCheckRequest;
      todayYouLearned = await todayYouLearnedRequest;
      state = EducationViewState.ready;
    } on ApiException catch (error) {
      errorMessage = error.message;
      state = EducationViewState.failure;
    } on FormatException {
      errorMessage = 'The explanation could not be read. Try again.';
      state = EducationViewState.failure;
    } on Object {
      errorMessage = 'The explanation could not be loaded. Try again.';
      state = EducationViewState.failure;
    }
    _notify();
  }

  Future<void> answer(String selectedAnswerId) async {
    final check = knowledgeCheck;
    if (check?.status != KnowledgeCheckStatus.available ||
        check?.checkId == null) {
      return;
    }
    answerState = AnswerViewState.loading;
    answerResult = null;
    answerErrorMessage = null;
    _notify();
    try {
      answerResult = await _gateway.answerKnowledgeCheck(
        analysisId: _analysisId,
        checkId: check!.checkId!,
        selectedAnswerId: selectedAnswerId,
      );
      answerState = AnswerViewState.answered;
    } on ApiException catch (error) {
      answerErrorMessage = error.message;
      answerState = AnswerViewState.failure;
    } on Object {
      answerErrorMessage = "We couldn't check your answer. Try again.";
      answerState = AnswerViewState.failure;
    }
    _notify();
  }

  @override
  void dispose() {
    _disposed = true;
    super.dispose();
  }
}
