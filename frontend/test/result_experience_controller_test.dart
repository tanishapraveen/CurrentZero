import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/results_experience/application/result_experience_controller.dart';
import 'package:security_analyzer_v1/features/results_experience/data/result_experience_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';

import 'support/fixtures.dart';

final class _FixtureResultGateway implements ResultExperienceGateway {
  _FixtureResultGateway({this.failure});

  final ApiException? failure;

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) async {
    if (failure case final error?) throw error;
    return resultExperienceFixture();
  }
}

final class _FixtureEducationGateway implements EducationGateway {
  int answerCalls = 0;
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async {
    answerCalls++;
    final reference = knowledgeCheckAnswerFixture();
    return KnowledgeCheckAnswerResult(
      analysisId: analysisId,
      checkId: checkId,
      conceptId: reference.conceptId,
      selectedAnswerId: selectedAnswerId,
      correctAnswerId: reference.correctAnswerId,
      correct: selectedAnswerId == reference.correctAnswerId,
      explanation: reference.explanation,
    );
  }

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async =>
      investigatorResponseFixture();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();
}

void main() {
  test('loads V2 composition and V1 learning independently', () async {
    final controller = ResultExperienceController(
      resultGateway: _FixtureResultGateway(),
      educationGateway: _FixtureEducationGateway(),
      analysisId: 'analysis-id',
    );

    await controller.load();

    expect(controller.compositionState, ResultLayerState.ready);
    expect(controller.knowledgeState, ResultLayerState.ready);
    expect(controller.summaryState, ResultLayerState.ready);
    expect(controller.experience, isNotNull);
    controller.dispose();
  });

  test(
    'composition failure leaves Knowledge Check and summary usable',
    () async {
      final controller = ResultExperienceController(
        resultGateway: _FixtureResultGateway(
          failure: const ApiException(
            code: 'result_experience_unavailable',
            message: 'The educational result is temporarily unavailable.',
            statusCode: 503,
          ),
        ),
        educationGateway: _FixtureEducationGateway(),
        analysisId: 'analysis-id',
      );

      await controller.load();

      expect(controller.compositionState, ResultLayerState.failure);
      expect(controller.knowledgeState, ResultLayerState.ready);
      expect(controller.summaryState, ResultLayerState.ready);
      expect(controller.experience, isNull);
      controller.dispose();
    },
  );

  test('records a typed Knowledge Check answer', () async {
    final controller = ResultExperienceController(
      resultGateway: _FixtureResultGateway(),
      educationGateway: _FixtureEducationGateway(),
      analysisId: 'analysis-id',
    );
    await controller.load();

    await controller.answer('choice_2');

    expect(controller.answerState, ResultAnswerState.answered);
    expect(controller.answerResult?.correct, isTrue);
    controller.dispose();
  });

  test(
    'missed checks can be practised without rewriting the first attempt',
    () async {
      final gateway = _FixtureEducationGateway();
      final controller = ResultExperienceController(
        resultGateway: _FixtureResultGateway(),
        educationGateway: gateway,
        analysisId: 'analysis-id',
      );
      await controller.load();
      controller.startPractice();
      expect(controller.isPractice, isFalse);
      await controller.answer('not-an-option');
      expect(gateway.answerCalls, 0);
      await controller.answer('choice_1');
      expect(controller.answerResult?.correct, isFalse);
      await controller.answer('choice_2');
      expect(gateway.answerCalls, 1);
      expect(controller.answerResult?.selectedAnswerId, 'choice_1');
      controller.startPractice();
      expect(controller.answerResult, isNull);
      expect(controller.answerState, ResultAnswerState.idle);
      expect(controller.isPractice, isTrue);
      await controller.answer('choice_2');
      expect(controller.answerResult?.correct, isTrue);
      expect(controller.answerResult?.selectedAnswerId, 'choice_2');
      expect(gateway.answerCalls, 1);
      controller.dispose();
    },
  );
}
