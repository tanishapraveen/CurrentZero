import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/app.dart';
import 'package:security_analyzer_v1/core/navigation/app_route.dart';
import 'package:security_analyzer_v1/core/preferences/presentation_preferences.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/education/domain/learn_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/presentation/url_analysis_page.dart';

import 'support/fixtures.dart';

final class FakeGateway implements UrlAnalysisGateway {
  FakeGateway({this.result, this.error});

  final AnalysisResult? result;
  final Object? error;
  String? submittedUrl;

  @override
  Future<AnalysisResult> analyzeUrl(String url) async {
    submittedUrl = url;
    if (error != null) {
      throw error!;
    }
    return result!;
  }
}

final class UnusedQrGateway implements QrAnalysisGateway {
  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission) {
    throw StateError('QR analysis is not used in URL widget tests.');
  }
}

final class UnusedMessageGateway implements MessageAnalysisGateway {
  @override
  Future<MessageAnalysisResult> analyzeMessage(MessageSubmission submission) {
    throw StateError('Message analysis is not used in URL widget tests.');
  }
}

final class EmptyQrImagePicker implements QrImagePicker {
  @override
  Future<SelectedQrImage?> pickImage() async => null;
}

final class FixtureEducationGateway implements EducationGateway {
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async => knowledgeCheckAnswerFixture();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async =>
      investigatorResponseFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();
}

final class FixtureLearnGateway implements LearnGateway {
  @override
  Future<LearnTopicDetail> loadTopic(String topicId) async =>
      learnTopicDetailFixture().topic;

  @override
  Future<LearnTopicList> loadTopics() async => learnTopicListFixture();
}

SecurityAnalyzerApp _testApp(UrlAnalysisGateway gateway) {
  return SecurityAnalyzerApp(
    urlGateway: gateway,
    qrGateway: UnusedQrGateway(),
    messageGateway: UnusedMessageGateway(),
    educationGateway: FixtureEducationGateway(),
    learnGateway: FixtureLearnGateway(),
    qrImagePicker: EmptyQrImagePicker(),
    presentationPreferences: PresentationPreferencesController(
      PresentationPreferenceStore(MemoryPresentationPreferenceBackend()),
    ),
    initialRoute: AppRoute.analyzeLink.path,
  );
}

void main() {
  testWidgets('shell shows centralized identity and working navigation', (
    tester,
  ) async {
    await tester.pumpWidget(
      _testApp(FakeGateway(result: passiveDevelopmentResultFixture())),
    );

    expect(find.text('CurrentZero'), findsOneWidget);
    expect(find.byKey(const Key('learn-destination')), findsOneWidget);

    await tester.tap(find.byKey(const Key('learn-destination')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('learn-topic-list')), findsOneWidget);
    expect(find.text('Understanding URL structure'), findsOneWidget);
  });

  testWidgets('blank and malformed input produce helpful form errors', (
    tester,
  ) async {
    final gateway = FakeGateway(result: passiveDevelopmentResultFixture());
    await tester.pumpWidget(_testApp(gateway));

    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pump();
    expect(find.text('Enter a URL to analyze.'), findsOneWidget);
    expect(gateway.submittedUrl, isNull);

    await tester.enterText(find.byKey(const Key('url-field')), 'not a url');
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pump();
    expect(find.text('Enter a URL without spaces.'), findsOneWidget);
    expect(gateway.submittedUrl, isNull);
  });

  testWidgets('successful flow renders structured passive result sections', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(1280, 720);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final gateway = FakeGateway(result: passiveDevelopmentResultFixture());
    await tester.pumpWidget(_testApp(gateway));

    const submitted = 'https://example.com/security-check';
    await tester.enterText(find.byKey(const Key('url-field')), submitted);
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    expect(gateway.submittedUrl, submitted);
    expect(find.byKey(const Key('education-experience')), findsOneWidget);
    expect(find.byKey(const Key('investigator-primary')), findsOneWidget);
    expect(find.text('Caution'), findsOneWidget);
    expect(
      find.text('Pause before acting. Check the request another way.'),
      findsOneWidget,
    );
    expect(find.text('Confidence'), findsOneWidget);
    expect(find.text('Moderate'), findsOneWidget);
    expect(find.text('The domain is a known link shortener'), findsWidgets);
    expect(find.text('Observed:'), findsWidgets);
    expect(find.byKey(const Key('investigator-risk')), findsOneWidget);
    expect(find.byKey(const Key('investigator-confidence')), findsOneWidget);
    expect(find.byKey(const Key('primary-reason')), findsOneWidget);
    expect(find.byKey(const Key('predictor-disclosure')), findsOneWidget);
    expect(find.byKey(const Key('why-flagged')), findsOneWidget);
    expect(find.byKey(const Key('investigator-action')), findsOneWidget);
    expect(find.byKey(const Key('scammer-strategy')), findsOneWidget);
    expect(find.byKey(const Key('what-you-can-learn')), findsOneWidget);
    expect(find.byKey(const Key('knowledge-check')), findsOneWidget);
    expect(find.byKey(const Key('today-you-learned')), findsOneWidget);
    expect(
      tester.getTopLeft(find.byKey(const Key('investigator-primary'))).dy,
      lessThan(220),
    );
    expect(
      tester.getBottomRight(find.byKey(const Key('predictor-disclosure'))).dy,
      lessThan(650),
    );

    await tester.ensureVisible(find.text('Evidence Details'));
    await tester.tap(find.text('Evidence Details'));
    await tester.pumpAndSettle();
    expect(find.byType(InertUrlText), findsOneWidget);
    expect(find.text('Submitted text — not a link'), findsOneWidget);

    await tester.ensureVisible(find.text('Unavailable Checks'));
    await tester.tap(find.text('Unavailable Checks'));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('Active destination inspection'),
      findsOneWidget,
    );

    await tester.ensureVisible(find.text('Technical Details'));
    await tester.tap(find.text('Technical Details'));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('development-rule-predictor-1.0.0'),
      findsOneWidget,
    );
    expect(find.textContaining('Final for completed checks'), findsOneWidget);
  });

  testWidgets('Low Risk is explicitly not a safety guarantee', (tester) async {
    final gateway = FakeGateway(result: lowRiskResultFixture());
    await tester.pumpWidget(_testApp(gateway));

    await tester.enterText(
      find.byKey(const Key('url-field')),
      'https://example.com/',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    expect(find.text('Low Risk'), findsOneWidget);
    expect(find.byKey(const Key('investigator-risk')), findsOneWidget);
    expect(find.textContaining('not a safety guarantee'), findsOneWidget);
    expect(find.byIcon(Icons.check_circle_outline), findsNothing);
  });

  testWidgets('High Risk remains separate from confidence', (tester) async {
    final gateway = FakeGateway(result: highRiskResultFixture());
    await tester.pumpWidget(_testApp(gateway));

    await tester.enterText(
      find.byKey(const Key('url-field')),
      'https://user@paypal-login.example.com/verify',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    expect(find.text('High Risk'), findsOneWidget);
    expect(find.text('Moderate'), findsOneWidget);
    expect(find.byKey(const Key('investigator-risk')), findsOneWidget);
    expect(find.byKey(const Key('investigator-confidence')), findsOneWidget);
  });

  testWidgets('typed API errors render without risk or confidence', (
    tester,
  ) async {
    final gateway = FakeGateway(
      error: const ApiException(
        code: 'validation_error',
        message: 'Check the submitted fields and try again.',
        statusCode: 422,
        details: [
          ApiErrorDetail(
            field: 'url',
            message: 'Value error, Enter a URL with a valid hostname',
            errorType: 'value_error',
          ),
        ],
      ),
    );
    await tester.pumpWidget(_testApp(gateway));

    await tester.enterText(find.byKey(const Key('url-field')), 'example.com');
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('analysis-error')), findsOneWidget);
    expect(find.text('Enter a URL with a valid hostname'), findsOneWidget);
    expect(find.text('Caution'), findsNothing);
    expect(find.textContaining('Confidence:'), findsNothing);
  });

  testWidgets('small-screen layout renders without overflow', (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      _testApp(FakeGateway(result: passiveDevelopmentResultFixture())),
    );
    await tester.enterText(
      find.byKey(const Key('url-field')),
      'example.com/path',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('education-experience')), findsOneWidget);
  });

  testWidgets('profile menu has an accessible name', (tester) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(
      _testApp(FakeGateway(result: passiveDevelopmentResultFixture())),
    );

    final node = tester.getSemantics(find.byKey(const Key('profile-menu')));
    expect(node.label, contains('Open profile menu'));
    semantics.dispose();
  });

  testWidgets('loading and error status cards are assertive semantic regions', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: Column(
            children: [
              AnalysisLoadingCard(
                message: 'Analyzing without opening the link.',
              ),
              AnalysisErrorCard(message: 'Check the URL text and try again.'),
            ],
          ),
        ),
      ),
    );

    final loading = tester.getSemantics(
      find.byKey(const Key('analysis-loading-status')),
    );
    final error = tester.getSemantics(
      find.byKey(const Key('analysis-error-status')),
    );
    expect(loading.flagsCollection.isLiveRegion, isTrue);
    expect(error.flagsCollection.isLiveRegion, isTrue);
    expect(error.label, contains('Check the URL text and try again'));
    semantics.dispose();
  });

  testWidgets('local validation feedback p95 stays within 100 milliseconds', (
    tester,
  ) async {
    await tester.pumpWidget(
      _testApp(FakeGateway(result: passiveDevelopmentResultFixture())),
    );
    final durations = <int>[];
    for (var index = 0; index < 22; index += 1) {
      await tester.enterText(
        find.byKey(const Key('url-field')),
        'invalid url $index',
      );
      final timer = Stopwatch()..start();
      await tester.tap(find.byKey(const Key('analyze-button')));
      await tester.pump();
      timer.stop();
      if (index >= 2) durations.add(timer.elapsedMicroseconds);
    }
    durations.sort();
    final p95Microseconds = durations[(durations.length * 0.95).ceil() - 1];
    final p95Milliseconds = p95Microseconds / 1000;
    debugPrint(
      'Sprint 7 local validation interaction p95: '
      '${p95Milliseconds.toStringAsFixed(3)} ms',
    );

    expect(p95Milliseconds, lessThan(100));
    expect(find.text('Enter a URL without spaces.'), findsOneWidget);
  });
}
