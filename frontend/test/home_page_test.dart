import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/navigation/app_route.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/learn_models.dart';
import 'package:security_analyzer_v1/features/home/presentation/home_page.dart';

import 'support/fixtures.dart';

final class _UnusedAccountGateway extends Fake implements AccountGateway {}

final class _CatalogGateway implements LearnGateway {
  _CatalogGateway({this.failuresRemaining = 0});

  int failuresRemaining;

  @override
  Future<LearnTopicDetail> loadTopic(String topicId) async =>
      learnTopicDetailFixture().topic;

  @override
  Future<LearnTopicList> loadTopics() async {
    if (failuresRemaining > 0) {
      failuresRemaining -= 1;
      throw StateError('fixture service unavailable');
    }
    return learnTopicListFixture();
  }
}

AccountController _account({bool signedIn = false}) {
  final controller = AccountController(_UnusedAccountGateway())
    ..initialized = true
    ..sessionReady = true;
  if (signedIn) {
    controller.user = const AccountUser(
      userId: 'fixture-user',
      email: 'private@example.test',
      emailVerified: false,
    );
  }
  return controller;
}

Widget _home({required LearnGateway gateway, AccountController? account}) =>
    MaterialApp(
      theme: AppTheme.dark,
      home: Scaffold(
        body: HomePage(
          learnGateway: gateway,
          accountController: account,
          onAnalyze: () {},
          onOpenAnalyzer: (AppRoute _) {},
          onOpenLearn: () {},
          onOpenLesson: (String _) {},
          onOpenProgress: () {},
          onOpenHistory: () {},
          onOpenAccount: () {},
          showIntroductionPrompt: false,
          onOpenIntroduction: () {},
          onDismissIntroduction: () async {},
        ),
      ),
    );

void _setSize(WidgetTester tester, Size size) {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);
}

void main() {
  testWidgets(
    'signed-out Home prioritizes purpose, analyzers, trust, and general learning',
    (tester) async {
      _setSize(tester, const Size(1200, 720));
      await tester.pumpWidget(
        _home(gateway: _CatalogGateway(), account: _account()),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('home-hero')), findsOneWidget);
      expect(
        find.text('Something feel off? Take a closer look before you act.'),
        findsOneWidget,
      );
      expect(find.byKey(const Key('home-analyze-button')), findsOneWidget);
      expect(find.byKey(const Key('home-shortcut-group')), findsOneWidget);
      expect(find.byKey(const Key('home-shortcut-link')), findsOneWidget);
      expect(find.byKey(const Key('home-shortcut-qr')), findsOneWidget);
      expect(find.byKey(const Key('home-shortcut-message')), findsOneWidget);
      expect(find.byKey(const Key('home-trust')), findsOneWidget);
      expect(find.byKey(const Key('home-general-lesson')), findsOneWidget);
      expect(find.text('Understanding URL structure'), findsOneWidget);
      expect(
        find.textContaining('not a personalized recommendation'),
        findsNothing,
      );
      expect(find.text('START HERE'), findsOneWidget);
      expect(find.byKey(const Key('home-account-prompt')), findsOneWidget);
      expect(find.text('Recent Analyses'), findsNothing);
      expect(
        tester.getBottomRight(find.byKey(const Key('home-trust'))).dy,
        lessThan(720),
      );
    },
  );

  testWidgets('signed-in empty Home never fabricates progress or history', (
    tester,
  ) async {
    final account = _account(signedIn: true)
      ..progress = const ProgressSummary(
        totalAttempts: 0,
        correctAttempts: 0,
        topicsStarted: 0,
        topics: <TopicProgressItem>[],
      );
    await tester.pumpWidget(
      _home(gateway: _CatalogGateway(), account: account),
    );
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('home-empty-progress')), findsOneWidget);
    expect(find.text('No saved activity yet'), findsOneWidget);
    expect(find.text('Understanding URL structure'), findsOneWidget);
    expect(find.text('Recent Analyses'), findsNothing);
    expect(find.byKey(const Key('home-missed-review')), findsNothing);
  });

  testWidgets(
    'signed-in active Home uses only owned activity for recommendation',
    (tester) async {
      final now = DateTime.utc(2026, 8, 3, 12);
      final account = _account(signedIn: true)
        ..history = [
          AnalysisHistoryItem(
            analysisId: 'saved-analysis-id',
            inputType: 'url',
            status: 'complete',
            risk: 'caution',
            confidence: 'moderate',
            createdAt: now,
          ),
        ]
        ..progress = ProgressSummary(
          totalAttempts: 2,
          correctAttempts: 1,
          topicsStarted: 1,
          topics: [
            TopicProgressItem(
              conceptId: 'url_structure',
              attempts: 2,
              correctAttempts: 1,
              lastAttemptAt: now,
            ),
          ],
          recentAttempts: [
            KnowledgeAttemptItem(
              conceptId: 'url_structure',
              correct: false,
              createdAt: now,
            ),
          ],
        );
      await tester.pumpWidget(
        _home(gateway: _CatalogGateway(), account: account),
      );
      await tester.pumpAndSettle();

      expect(find.text('Recent Analyses'), findsOneWidget);
      expect(find.text('Link analysis'), findsOneWidget);
      expect(find.byKey(const Key('home-missed-review')), findsOneWidget);
      expect(
        find.text('Based on a Knowledge Check you answered incorrectly.'),
        findsOneWidget,
      );
      expect(find.text('Knowledge Check progress'), findsOneWidget);
      expect(find.textContaining('1 correct of 2 attempts'), findsOneWidget);
      expect(find.text('private@example.test'), findsNothing);
      expect(find.text('saved-analysis-id'), findsNothing);
    },
  );

  testWidgets(
    'partial private-data failure keeps available dashboard sections',
    (tester) async {
      final account = _account(signedIn: true)
        ..historyError = 'Some history information could not load.'
        ..progress = ProgressSummary(
          totalAttempts: 1,
          correctAttempts: 1,
          topicsStarted: 1,
          topics: const [],
          recentAttempts: [
            KnowledgeAttemptItem(
              conceptId: 'safe_verification',
              correct: true,
              createdAt: DateTime.utc(2026, 8, 3),
            ),
          ],
        );
      await tester.pumpWidget(
        _home(gateway: _CatalogGateway(), account: account),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('home-dashboard-warning')), findsOneWidget);
      expect(find.text('Knowledge Check progress'), findsOneWidget);
      expect(find.textContaining('1 correct of 1 attempts'), findsOneWidget);
    },
  );

  testWidgets('uncertain catalog failure uses neutral Retry and recovers', (
    tester,
  ) async {
    final gateway = _CatalogGateway(failuresRemaining: 1);
    await tester.pumpWidget(_home(gateway: gateway, account: _account()));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('home-learning-error')), findsOneWidget);
    expect(find.text('Some learning content could not load.'), findsOneWidget);
    expect(find.textContaining('offline'), findsNothing);
    await tester.ensureVisible(find.text('Retry'));
    await tester.tap(find.text('Retry'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('home-general-lesson')), findsOneWidget);
  });

  testWidgets(
    'Home remains scrollable without overflow at 320 pixels and 200 percent',
    (tester) async {
      _setSize(tester, const Size(320, 720));
      tester.platformDispatcher.textScaleFactorTestValue = 2;
      addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
      await tester.pumpWidget(
        _home(gateway: _CatalogGateway(), account: _account()),
      );
      await tester.pumpAndSettle();

      expect(find.byKey(const Key('home-page')), findsOneWidget);
      expect(find.byKey(const Key('home-analyze-button')), findsOneWidget);
      expect(tester.takeException(), isNull);
    },
  );
}
