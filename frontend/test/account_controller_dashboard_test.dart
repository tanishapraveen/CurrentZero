import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';

final class _DashboardGateway extends Fake implements AccountGateway {
  _DashboardGateway({
    required this.historyResult,
    required this.progressResult,
  });

  final Future<List<AnalysisHistoryItem>> Function() historyResult;
  final Future<ProgressSummary> Function() progressResult;

  @override
  Future<List<AnalysisHistoryItem>> loadHistory() => historyResult();

  @override
  Future<ProgressSummary> loadProgress() => progressResult();
}

const _emptyProgress = ProgressSummary(
  totalAttempts: 0,
  correctAttempts: 0,
  topicsStarted: 0,
  topics: <TopicProgressItem>[],
);

AccountController _signedIn(_DashboardGateway gateway) =>
    AccountController(gateway)
      ..initialized = true
      ..sessionReady = true
      ..user = const AccountUser(
        userId: 'first-user',
        email: 'first@example.test',
        emailVerified: false,
      );

void main() {
  test('progress DTO reads minimized recent attempts from V1', () {
    final parsed = ProgressSummary.fromJson({
      'total_attempts': 1,
      'correct_attempts': 0,
      'topics_started': 1,
      'topics': [
        {
          'concept_id': 'url_structure',
          'attempts': 1,
          'correct_attempts': 0,
          'last_attempt_at': '2026-08-03T12:00:00Z',
        },
      ],
      'recent_attempts': [
        {
          'attempt_id': 'ignored-attempt-id',
          'analysis_id': 'ignored-analysis-id',
          'check_id': 'ignored-check-id',
          'concept_id': 'url_structure',
          'selected_answer_id': 'ignored-answer-id',
          'correct': false,
          'created_at': '2026-08-03T12:00:00Z',
        },
      ],
    });

    expect(parsed.recentAttempts, hasLength(1));
    expect(parsed.recentAttempts.single.conceptId, 'url_structure');
    expect(parsed.recentAttempts.single.correct, isFalse);
    expect(parsed.topics.single.lastAttemptAt, DateTime.utc(2026, 8, 3, 12));
  });

  test('private dashboard loads preserve successful sections', () async {
    final controller = _signedIn(
      _DashboardGateway(
        historyResult: () async => throw const ApiException(
          code: 'service_unavailable',
          message: 'internal fixture detail',
          statusCode: 503,
        ),
        progressResult: () async => _emptyProgress,
      ),
    );

    await controller.refresh();

    expect(controller.signedIn, isTrue);
    expect(controller.historyError, 'Some history information could not load.');
    expect(controller.progress, same(_emptyProgress));
    expect(controller.progressError, isNull);
    expect(controller.errorMessage, isNull);
  });

  test('expired private-data session clears all account-owned state', () async {
    final controller =
        _signedIn(
            _DashboardGateway(
              historyResult: () async => throw const ApiException(
                code: 'unauthorized',
                message: 'fixture auth detail',
                statusCode: 401,
              ),
              progressResult: () async => _emptyProgress,
            ),
          )
          ..history = [
            AnalysisHistoryItem(
              analysisId: 'owned-fixture',
              inputType: 'url',
              status: 'complete',
              risk: 'low_risk',
              confidence: 'moderate',
              createdAt: DateTime.utc(2026, 8, 3),
            ),
          ];

    await controller.refresh();

    expect(controller.signedIn, isFalse);
    expect(controller.history, isEmpty);
    expect(controller.progress, isNull);
    expect(
      controller.errorMessage,
      'Session expired. Sign in again to continue.',
    );
  });

  test('late dashboard responses cannot transfer between accounts', () async {
    final history = Completer<List<AnalysisHistoryItem>>();
    final progress = Completer<ProgressSummary>();
    final controller = _signedIn(
      _DashboardGateway(
        historyResult: () => history.future,
        progressResult: () => progress.future,
      ),
    );

    final refresh = controller.refresh();
    controller.user = const AccountUser(
      userId: 'second-user',
      email: 'second@example.test',
      emailVerified: false,
    );
    history.complete([
      AnalysisHistoryItem(
        analysisId: 'first-user-private-analysis',
        inputType: 'url',
        status: 'complete',
        risk: 'caution',
        confidence: 'moderate',
        createdAt: DateTime.utc(2026, 8, 3),
      ),
    ]);
    progress.complete(_emptyProgress);
    await refresh;

    expect(controller.user?.userId, 'second-user');
    expect(controller.history, isEmpty);
    expect(controller.progress, isNull);
  });
}
