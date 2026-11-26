import 'dart:async';
import 'dart:ui' show Tristate;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/education/presentation/education_experience.dart';

import 'support/fixtures.dart';

final class FixtureGateway implements EducationGateway {
  FixtureGateway({InvestigatorReport? investigator})
    : investigator = investigator ?? investigatorResponseFixture();

  final InvestigatorReport investigator;
  int investigatorCalls = 0;
  final List<String> requestedAnalysisIds = [];
  String? selectedAnswer;

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async {
    investigatorCalls += 1;
    requestedAnalysisIds.add(analysisId);
    return investigator;
  }

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();

  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async {
    selectedAnswer = selectedAnswerId;
    return knowledgeCheckAnswerFixture();
  }
}

final class FailingGateway implements EducationGateway {
  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) {
    throw const ApiException(
      code: 'analysis_not_available',
      message:
          'This analysis is no longer available in this temporary session.',
      statusCode: 404,
    );
  }

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) =>
      Completer<KnowledgeCheck>().future;

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) =>
      Completer<TodayYouLearned>().future;

  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) => Completer<KnowledgeCheckAnswerResult>().future;
}

final class LoadingGateway implements EducationGateway {
  final Completer<InvestigatorReport> _investigator = Completer();

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) =>
      _investigator.future;

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();

  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) => Completer<KnowledgeCheckAnswerResult>().future;
}

final class ProgressRefreshGateway implements AccountGateway {
  int progressLoads = 0;

  @override
  ApiTransport get transport => ApiTransport.web;

  @override
  Future<List<AnalysisHistoryItem>> loadHistory() async => const [];

  @override
  Future<ProgressSummary> loadProgress() async {
    progressLoads += 1;
    return ProgressSummary(
      totalAttempts: progressLoads,
      correctAttempts: progressLoads,
      topicsStarted: 1,
      topics: const [],
    );
  }

  @override
  Future<String> completeEmailVerification(String code) async => '';

  @override
  Future<String> completePasswordReset(String code, String newPassword) async =>
      '';

  @override
  Future<void> deleteAccount(String password) async {}

  @override
  Future<AccountSessionSnapshot> initialize() async =>
      const AccountSessionSnapshot();

  @override
  Future<AccountUser> login({
    required String email,
    required String password,
  }) async => throw UnimplementedError();

  @override
  Future<SavedAnalysisDetail> loadSavedAnalysis(String analysisId) async =>
      throw UnimplementedError();

  @override
  Future<TransferPreview?> loadTransferPreview() async => null;

  @override
  Future<void> logout() async {}

  @override
  Future<String> register({
    required String email,
    required String password,
  }) async => '';

  @override
  Future<String> requestEmailVerification(String email) async => '';

  @override
  Future<String> requestPasswordReset(String email) async => '';

  @override
  Future<void> saveAnalysis(String analysisId) async {}

  @override
  Future<void> transferSelected(List<String> analysisIds) async {}
}

Widget _app(
  EducationGateway gateway, {
  bool reducedMotion = false,
  TextScaler textScaler = TextScaler.noScaling,
  String analysisId = '00000000-0000-4000-8000-000000000001',
  AccountController? accountController,
}) {
  return MaterialApp(
    home: MediaQuery(
      data: MediaQueryData(
        disableAnimations: reducedMotion,
        textScaler: textScaler,
      ),
      child: Scaffold(
        body: SingleChildScrollView(
          child: EducationExperience(
            analysisId: analysisId,
            gateway: gateway,
            accountController: accountController,
            analysisResult: passiveDevelopmentResultFixture(),
          ),
        ),
      ),
    ),
  );
}

InvestigatorReport _fallbackReport() {
  final json =
      Map<String, Object?>.from(
          readJsonFixture('investigator_url_deterministic.json'),
        )
        ..['fallback_used'] = true
        ..['fallback_reason'] = 'provider_timeout'
        ..['grounding_status'] = 'fallback';
  return InvestigatorReport.fromJson(json);
}

void main() {
  testWidgets('guided report loads automatically without behaving like chat', (
    tester,
  ) async {
    final gateway = FixtureGateway();
    await tester.pumpWidget(_app(gateway));
    await tester.pumpAndSettle();

    expect(gateway.investigatorCalls, 1);
    expect(find.byKey(const Key('investigator-report')), findsOneWidget);
    expect(find.byKey(const Key('investigator-risk')), findsOneWidget);
    expect(find.byKey(const Key('investigator-confidence')), findsOneWidget);
    expect(find.byKey(const Key('investigator-limitations')), findsOneWidget);
    expect(find.byKey(const Key('investigator-action')), findsOneWidget);
    expect(find.byKey(const Key('investigator-primary')), findsOneWidget);
    expect(find.byKey(const Key('primary-reason')), findsOneWidget);
    expect(find.byKey(const Key('predictor-disclosure')), findsOneWidget);
    expect(find.byKey(const Key('why-flagged')), findsOneWidget);
    expect(find.byKey(const Key('scammer-strategy')), findsOneWidget);
    expect(find.byKey(const Key('what-you-can-learn')), findsOneWidget);
    expect(find.byKey(const Key('evidence-details')), findsOneWidget);
    expect(find.byKey(const Key('technical-details')), findsOneWidget);
    expect(find.byKey(const Key('knowledge-check')), findsOneWidget);
    expect(find.byKey(const Key('today-you-learned')), findsOneWidget);
    expect(find.byKey(const Key('investigator-fallback')), findsNothing);
    expect(find.byType(TextField), findsNothing);
    expect(find.textContaining('definitely safe'), findsNothing);
    final primaryText = gateway.investigator.primaryExplanation.explanation;
    expect(find.text(primaryText), findsOneWidget);
    final primaryLower = primaryText.toLowerCase();
    for (final jargon in <String>['lexical', 'bounded', 'authenticate']) {
      expect(primaryLower.contains(jargon), isFalse);
    }
  });

  testWidgets('Knowledge Check sends one selected ID and shows feedback', (
    tester,
  ) async {
    final gateway = FixtureGateway();
    await tester.pumpWidget(_app(gateway));
    await tester.pumpAndSettle();

    await tester.ensureVisible(
      find.byKey(const Key('knowledge-option-choice_2')),
    );
    await tester.tap(find.byKey(const Key('knowledge-option-choice_2')));
    await tester.pump();
    await tester.ensureVisible(
      find.byKey(const Key('submit-knowledge-answer')),
    );
    await tester.tap(find.byKey(const Key('submit-knowledge-answer')));
    await tester.pumpAndSettle();

    expect(gateway.selectedAnswer, 'choice_2');
    expect(find.byKey(const Key('knowledge-answer-feedback')), findsOneWidget);
    expect(find.text("That's right"), findsOneWidget);
    expect(
      find.textContaining('short address hides the final destination'),
      findsWidgets,
    );
  });

  testWidgets('answered check refreshes signed-in progress immediately', (
    tester,
  ) async {
    final educationGateway = FixtureGateway();
    final progressGateway = ProgressRefreshGateway();
    final accountController = AccountController(progressGateway)
      ..user = const AccountUser(
        userId: '00000000-0000-4000-8000-000000000009',
        email: 'learner@example.test',
        emailVerified: false,
      );

    await tester.pumpWidget(
      _app(educationGateway, accountController: accountController),
    );
    await tester.pumpAndSettle();
    await tester.ensureVisible(
      find.byKey(const Key('knowledge-option-choice_2')),
    );
    await tester.tap(find.byKey(const Key('knowledge-option-choice_2')));
    await tester.pump();
    await tester.tap(find.byKey(const Key('submit-knowledge-answer')));
    await tester.pumpAndSettle();

    expect(progressGateway.progressLoads, 1);
    expect(accountController.progress?.totalAttempts, 1);
  });

  testWidgets('semantic yellow highlights selection and key takeaways', (
    tester,
  ) async {
    await tester.pumpWidget(_app(FixtureGateway()));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('remember-callout')), findsWidgets);
    final remember = tester.widget<Container>(
      find.byKey(const Key('remember-callout')).first,
    );
    final rememberDecoration = remember.decoration! as BoxDecoration;
    expect(rememberDecoration.color, AppColors.cautionSurface);
    expect(
      (rememberDecoration.border! as Border).top.color,
      AppColors.cautionBorder,
    );

    await tester.ensureVisible(
      find.byKey(const Key('knowledge-option-choice_2')),
    );
    await tester.tap(find.byKey(const Key('knowledge-option-choice_2')));
    await tester.pump();
    final selection = tester.widget<Material>(
      find.byKey(const Key('knowledge-option-surface-choice_2')),
    );
    expect(selection.color, AppColors.selectionSurface);
    expect(find.byKey(const Key('today-safe-habit')), findsOneWidget);
  });

  testWidgets('fallback disclosure stays neutral and hides internal category', (
    tester,
  ) async {
    await tester.pumpWidget(
      _app(FixtureGateway(investigator: _fallbackReport())),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('investigator-fallback')), findsOneWidget);
    expect(find.textContaining('built-in evidence guide'), findsOneWidget);
    expect(find.textContaining('The result did not change'), findsOneWidget);
    expect(find.textContaining('QuishGuard'), findsNothing);
    expect(find.textContaining('provider_timeout'), findsNothing);
    expect(find.textContaining('stack'), findsNothing);
  });

  testWidgets('expired temporary result shows calm retryable error', (
    tester,
  ) async {
    await tester.pumpWidget(_app(FailingGateway()));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('investigator-error')), findsOneWidget);
    expect(find.textContaining('no longer available'), findsOneWidget);
    expect(find.byKey(const Key('retry-investigator-button')), findsOneWidget);
    expect(find.byKey(const Key('investigator-report')), findsNothing);
  });

  testWidgets('reduced-motion loading uses a static status icon', (
    tester,
  ) async {
    await tester.pumpWidget(_app(LoadingGateway(), reducedMotion: true));
    await tester.pump();

    expect(find.byKey(const Key('investigator-loading')), findsOneWidget);
    expect(find.byIcon(Icons.hourglass_top), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsNothing);
  });

  testWidgets('entry and options expose keyboard-focusable actions', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(_app(FixtureGateway()));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('investigator-report')), findsOneWidget);
    await tester.ensureVisible(
      find.byKey(const Key('knowledge-option-choice_2')),
    );
    await tester.tap(find.byKey(const Key('knowledge-option-choice_2')));
    await tester.pump();
    expect(
      tester
          .getSemantics(find.byKey(const Key('knowledge-option-choice_2')))
          .flagsCollection
          .isSelected,
      Tristate.isTrue,
    );
    semantics.dispose();
  });

  testWidgets('small-screen guided report renders without overflow', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(_app(FixtureGateway()));
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('investigator-report')), findsOneWidget);
  });

  testWidgets('200 percent text scaling preserves the ordered results layout', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      _app(FixtureGateway(), textScaler: const TextScaler.linear(2)),
    );
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
    final primaryTop = tester
        .getTopLeft(find.byKey(const Key('investigator-primary')))
        .dy;
    final riskTop = tester
        .getTopLeft(find.byKey(const Key('investigator-risk')))
        .dy;
    final confidenceTop = tester
        .getTopLeft(find.byKey(const Key('investigator-confidence')))
        .dy;
    final reasonTop = tester
        .getTopLeft(find.byKey(const Key('primary-reason')))
        .dy;
    final disclosureTop = tester
        .getTopLeft(find.byKey(const Key('predictor-disclosure')))
        .dy;
    final whyTop = tester.getTopLeft(find.byKey(const Key('why-flagged'))).dy;
    final actionTop = tester
        .getTopLeft(find.byKey(const Key('investigator-action')))
        .dy;
    final strategyTop = tester
        .getTopLeft(find.byKey(const Key('scammer-strategy')))
        .dy;
    final learnTop = tester
        .getTopLeft(find.byKey(const Key('what-you-can-learn')))
        .dy;
    final evidenceTop = tester
        .getTopLeft(find.byKey(const Key('evidence-details')))
        .dy;
    final unavailableTop = tester
        .getTopLeft(find.byKey(const Key('investigator-limitations')))
        .dy;
    final knowledgeTop = tester
        .getTopLeft(find.byKey(const Key('knowledge-check')))
        .dy;
    final todayTop = tester
        .getTopLeft(find.byKey(const Key('today-you-learned')))
        .dy;
    final technicalTop = tester
        .getTopLeft(find.byKey(const Key('technical-details')))
        .dy;
    expect(primaryTop, lessThan(riskTop));
    expect(riskTop, lessThan(confidenceTop));
    expect(confidenceTop, lessThan(reasonTop));
    expect(reasonTop, lessThan(disclosureTop));
    expect(disclosureTop, lessThan(whyTop));
    expect(whyTop, lessThan(actionTop));
    expect(actionTop, lessThan(strategyTop));
    expect(strategyTop, lessThan(learnTop));
    expect(learnTop, lessThan(evidenceTop));
    expect(evidenceTop, lessThan(unavailableTop));
    expect(unavailableTop, lessThan(knowledgeTop));
    expect(knowledgeTop, lessThan(todayTop));
    expect(todayTop, lessThan(technicalTop));
  });

  testWidgets('a second analysis reloads education for the new analysis ID', (
    tester,
  ) async {
    final gateway = FixtureGateway();
    await tester.pumpWidget(_app(gateway));
    await tester.pumpAndSettle();

    await tester.pumpWidget(
      _app(gateway, analysisId: '00000000-0000-4000-8000-000000000002'),
    );
    await tester.pumpAndSettle();

    expect(gateway.investigatorCalls, 2);
    expect(gateway.requestedAnalysisIds, [
      '00000000-0000-4000-8000-000000000001',
      '00000000-0000-4000-8000-000000000002',
    ]);
  });
}
