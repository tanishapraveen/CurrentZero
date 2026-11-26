import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';
import 'package:security_analyzer_v1/features/accounts/presentation/private_summary_pages.dart';

import 'account_page_test.dart' show FakeAccountGateway;

void main() {
  late FakeAccountGateway gateway;
  late AccountController controller;

  setUp(() async {
    gateway = FakeAccountGateway()
      ..nextUser = const AccountUser(
        userId: 'owner',
        email: 'owner@example.test',
        emailVerified: false,
      );
    gateway.savedHistory = gateway.candidates;
    controller = AccountController(gateway);
    await controller.initialize();
  });

  tearDown(() => controller.dispose());

  Future<void> showHistory(WidgetTester tester) => tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: ListenableBuilder(
          listenable: controller,
          builder: (_, _) =>
              HistoryPage(controller: controller, onOpenAccount: () {}),
        ),
      ),
    ),
  );

  testWidgets('saved history opens owned result with readable labels', (
    tester,
  ) async {
    await showHistory(tester);
    expect(find.text('Caution · Moderate confidence'), findsOneWidget);
    await tester.tap(find.byType(ListTile));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('saved-analysis-dialog')), findsOneWidget);
    expect(find.text('Risk: Caution'), findsOneWidget);
    expect(find.text('Confidence: Moderate'), findsOneWidget);
    expect(find.text('Verify through a trusted channel.'), findsOneWidget);
    await tester.tap(find.text('Close'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('saved-analysis-dialog')), findsNothing);
  });

  testWidgets('failed detail can retry without an empty result', (
    tester,
  ) async {
    gateway.savedAnalysisError = const ApiException(
      code: 'unavailable',
      message: 'Unavailable',
      statusCode: 503,
    );
    await showHistory(tester);
    await tester.tap(find.byType(ListTile));
    await tester.pumpAndSettle();
    expect(
      find.text('This saved result could not load. Try again.'),
      findsOneWidget,
    );
    expect(find.text('Risk: Caution'), findsNothing);
    gateway.savedAnalysisError = null;
    await tester.tap(find.text('Try again'));
    await tester.pumpAndSettle();
    expect(find.text('Risk: Caution'), findsOneWidget);
  });

  testWidgets('pending saved result cannot appear after logout', (
    tester,
  ) async {
    final pending = Completer<SavedAnalysisDetail>();
    gateway.pendingSavedAnalysis = pending.future;
    await showHistory(tester);
    await tester.tap(find.byType(ListTile));
    await tester.pump();
    expect(find.text('Loading saved result…'), findsOneWidget);
    await controller.logout();
    pending.complete(
      const SavedAnalysisDetail(
        analysisId: 'private',
        inputType: 'url',
        risk: 'high_risk',
        confidence: 'high',
        uncertainty: 'PRIVATE',
        recommendedAction: 'PRIVATE',
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('PRIVATE'), findsNothing);
    expect(
      find.text('Sign in again to view your saved result.'),
      findsOneWidget,
    );
  });

  testWidgets('history loading and error are distinct from an empty history', (
    tester,
  ) async {
    controller.historyLoading = true;
    await showHistory(tester);
    expect(find.text('Loading history…'), findsOneWidget);
    expect(find.text('No saved analyses yet'), findsNothing);
    controller.historyLoading = false;
    controller.historyError = 'unavailable';
    await showHistory(tester);
    expect(find.text('History could not load'), findsOneWidget);
    await tester.tap(find.text('Try again'));
    await tester.pumpAndSettle();
    expect(find.text('Caution · Moderate confidence'), findsOneWidget);
  });
}
