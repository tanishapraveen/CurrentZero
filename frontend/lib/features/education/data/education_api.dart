import '../../../core/network/analysis_api_client.dart';
import '../../results_experience/data/result_experience_api.dart';
import '../../results_experience/domain/result_experience_models.dart';
import '../domain/education_models.dart';
import '../domain/investigator_v2_models.dart';
import '../domain/learn_models.dart';
import 'investigator_v2_api.dart';

abstract interface class EducationGateway {
  Future<InvestigatorReport> loadInvestigator(String analysisId);

  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId);

  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  });

  Future<TodayYouLearned> loadTodayYouLearned(String analysisId);
}

final class HttpEducationGateway
    implements
        EducationGateway,
        InvestigatorV2Gateway,
        ResultExperienceGateway {
  const HttpEducationGateway(
    this._client, {
    this.analysisApiPrefix = '/api/v1',
  });

  final AnalysisApiClient _client;
  final String analysisApiPrefix;

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) async {
    return HttpResultExperienceGateway(
      _client,
    ).loadResultExperience(analysisId);
  }

  String _analysisPath(String analysisId, String suffix) {
    return '$analysisApiPrefix/analyses/'
        '${Uri.encodeComponent(analysisId)}/$suffix';
  }

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async {
    final response = await _client.postWithoutBody(
      _analysisPath(analysisId, 'investigator'),
    );
    return InvestigatorReport.fromJson(response);
  }

  @override
  Future<InvestigatorSessionV2> loadInvestigatorV2Session(String analysisId) =>
      HttpInvestigatorV2Gateway(_client).loadInvestigatorV2Session(analysisId);

  @override
  Future<InvestigatorResponseV2> respondToInvestigatorV2({
    required String analysisId,
    required InvestigatorIntentV2 intent,
    required InvestigatorDepthV2 depth,
    String? customQuestion,
    String? evidenceId,
  }) => HttpInvestigatorV2Gateway(_client).respondToInvestigatorV2(
    analysisId: analysisId,
    intent: intent,
    depth: depth,
    customQuestion: customQuestion,
    evidenceId: evidenceId,
  );

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async {
    final response = await _client.get(
      _analysisPath(analysisId, 'knowledge-check'),
    );
    return KnowledgeCheck.fromJson(response);
  }

  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async {
    final response = await _client.post(
      _analysisPath(analysisId, 'knowledge-check/answer'),
      <String, Object?>{
        'check_id': checkId,
        'selected_answer_id': selectedAnswerId,
      },
    );
    return KnowledgeCheckAnswerResult.fromJson(response);
  }

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async {
    final response = await _client.get(
      _analysisPath(analysisId, 'today-you-learned'),
    );
    return TodayYouLearned.fromJson(response);
  }
}

abstract interface class LearnGateway {
  Future<LearnTopicList> loadTopics();

  Future<LearnTopicDetail> loadTopic(String topicId);
}

final class HttpLearnGateway implements LearnGateway {
  const HttpLearnGateway(this._client);

  final AnalysisApiClient _client;

  @override
  Future<LearnTopicList> loadTopics() async {
    final response = await _client.getPublic('/api/v1/learn/topics');
    return LearnTopicList.fromJson(response);
  }

  @override
  Future<LearnTopicDetail> loadTopic(String topicId) async {
    final response = await _client.getPublic(
      '/api/v1/learn/topics/${Uri.encodeComponent(topicId)}',
    );
    return LearnTopicDetailResponse.fromJson(response).topic;
  }
}
