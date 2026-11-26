import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:security_analyzer_v1/app.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/core/network/platform_http_client.dart';
import 'package:security_analyzer_v1/core/preferences/presentation_preferences.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/learning_studio/data/learning_studio_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/application/screenshot_analysis_controller.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/data/screenshot_analysis_api.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/domain/screenshot_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';

final class IntegrationQrPicker implements QrImagePicker {
  @override
  Future<SelectedQrImage?> pickImage() async {
    const encoded = String.fromEnvironment('E2E_QR_BASE64');
    if (encoded.isEmpty) {
      throw StateError('The safe E2E QR fixture was not provided.');
    }
    return SelectedQrImage(
      filename: 'qr_url_example_com.png',
      mediaType: 'image/png',
      bytes: base64Decode(encoded),
    );
  }
}

final class IntegrationScreenshotPicker implements ScreenshotImagePicker {
  @override
  Future<SelectedScreenshot?> pickImage() async {
    const encoded = String.fromEnvironment('E2E_QR_BASE64');
    if (encoded.isEmpty) {
      throw StateError('The safe E2E screenshot fixture was not provided.');
    }
    return SelectedScreenshot(
      filename: 'safe_screenshot_fixture.png',
      mediaType: 'image/png',
      bytes: base64Decode(encoded),
    );
  }
}

Future<void> tapKey(WidgetTester tester, String key) async {
  final target = find.byKey(Key(key));
  await waitForWidget(tester, target);
  await tester.ensureVisible(target);
  await tester.pump(const Duration(milliseconds: 300));
  await tester.tap(target);
  await tester.pump(const Duration(milliseconds: 300));
}

Future<void> verifyResultAndAnswer(WidgetTester tester) async {
  await waitForWidget(
    tester,
    find.byKey(const Key('result-primary-reason')),
    attempts: 120,
  );
  await waitForWidget(
    tester,
    find.byKey(const Key('result-today-you-learned')),
    attempts: 80,
  );
  expect(find.byKey(const Key('result-investigator-error')), findsNothing);
  expect(find.byKey(const Key('result-today-error')), findsNothing);
  expect(find.byKey(const Key('result-experience')), findsOneWidget);
  expect(find.byKey(const Key('result-risk')), findsOneWidget);
  expect(find.byKey(const Key('result-confidence')), findsOneWidget);
  await tapKey(tester, 'result-explore-ask');
  await waitForWidget(
    tester,
    find.byKey(const Key('investigator-v2-current-answer')),
    attempts: 80,
  );
  expect(find.byKey(const Key('investigator-v2-unavailable')), findsNothing);
  final answer = find.byKey(const Key('investigator-v2-current-answer'));
  String answerText() => tester
      .widgetList<Text>(
        find.descendant(of: answer, matching: find.byType(Text)),
      )
      .map((item) => item.data ?? '')
      .join(' ');
  final originalText = answerText();
  expect(originalText.trim(), isNotEmpty);
  await tapKey(tester, 'investigator-follow-up-follow_up_what_was_not_checked');
  for (var attempt = 0; attempt < 80; attempt++) {
    await tester.pump(const Duration(milliseconds: 250));
    if (answerText() != originalText && answerText().trim().isNotEmpty) break;
  }
  expect(
    answerText(),
    isNot(originalText),
    reason: 'Different questions must receive different answers.',
  );
  await tapKey(tester, 'result-explore-quiz');
  await waitForWidget(tester, find.byKey(const Key('result-knowledge-check')));
  final options = find.byWidgetPredicate(
    (widget) =>
        widget.key is ValueKey<String> &&
        (widget.key! as ValueKey<String>).value.startsWith('result-answer-') &&
        (widget.key! as ValueKey<String>).value != 'result-answer-feedback',
  );
  expect(options, findsAtLeastNWidgets(3));
  await tester.ensureVisible(options.first);
  await tester.tap(options.first);
  await tester.pump();
  await tapKey(tester, 'submit-result-knowledge');
  await waitForWidget(
    tester,
    find.byKey(const Key('result-answer-feedback')),
    attempts: 80,
  );
  expect(find.byKey(const Key('result-answer-feedback')), findsOneWidget);
  expect(find.byKey(const Key('result-today-you-learned')), findsOneWidget);
}

Future<void> pumpFrames(
  WidgetTester tester, {
  required String stage,
  int frames = 12,
}) async {
  for (var frame = 0; frame < frames; frame++) {
    await tester.pump(const Duration(milliseconds: 50));
    expect(tester.takeException(), isNull, reason: '$stage frame $frame');
  }
}

Future<void> openAnalyzer(
  WidgetTester tester,
  Key cardKey, {
  required String stage,
}) async {
  await tester.tap(find.byKey(const Key('analyze-destination')));
  await pumpFrames(tester, stage: '$stage destination');
  await tester.ensureVisible(find.byKey(cardKey));
  await tester.tap(find.byKey(cardKey));
  await pumpFrames(tester, stage: '$stage card');
}

Future<void> waitForWidget(
  WidgetTester tester,
  Finder finder, {
  int attempts = 40,
}) async {
  for (
    var attempt = 0;
    attempt < attempts && finder.evaluate().isEmpty;
    attempt++
  ) {
    await tester.pump(const Duration(milliseconds: 250));
    expect(
      tester.takeException(),
      isNull,
      reason: 'waiting for the expected widget',
    );
  }
  expect(
    finder,
    findsWidgets,
    reason: 'Expected UI did not load within the bounded wait.',
  );
}

void expectNoFlutterError(WidgetTester tester, String stage) {
  expect(tester.takeException(), isNull, reason: stage);
}

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Flutter Web runs analysis, education, and Learn FastAPI flows', (
    tester,
  ) async {
    final apiClient = AnalysisApiClient(
      client: createPlatformHttpClient(),
      baseUri: Uri.parse(
        const String.fromEnvironment(
          'API_BASE_URL',
          defaultValue: 'http://127.0.0.1:8000',
        ),
      ),
      transport: ApiTransport.web,
    );
    final accountController = AccountController(
      HttpAccountGateway(apiClient, null, transport: ApiTransport.web),
    );
    await accountController.initialize();
    final educationGateway = HttpEducationGateway(apiClient);
    final screenshotEducationGateway = HttpEducationGateway(
      apiClient,
      analysisApiPrefix: '/api/v2',
    );
    await tester.pumpWidget(
      SecurityAnalyzerApp(
        urlGateway: HttpUrlAnalysisGateway.withClient(apiClient),
        qrGateway: HttpQrAnalysisGateway(apiClient),
        messageGateway: HttpMessageAnalysisGateway(apiClient),
        educationGateway: educationGateway,
        learnGateway: HttpLearnGateway(apiClient),
        learningStudioGateway: HttpLearningStudioGateway(apiClient),
        qrImagePicker: IntegrationQrPicker(),
        screenshotGateway: HttpScreenshotAnalysisGateway(apiClient),
        screenshotImagePicker: IntegrationScreenshotPicker(),
        screenshotEducationGateway: screenshotEducationGateway,
        accountController: accountController,
        presentationPreferences: PresentationPreferencesController(
          PresentationPreferenceStore(MemoryPresentationPreferenceBackend()),
        ),
      ),
    );

    await waitForWidget(tester, find.text('Detect something'));
    await tester.tap(find.text('Detect something').first);
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('analyze-link-card')));
    await tester.pumpAndSettle();

    await tester.enterText(
      find.byKey(const Key('url-field')),
      'https://bit.ly/security-check',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 80,
    );

    expect(find.byKey(const Key('analysis-error')), findsNothing);
    expect(find.text('Caution'), findsOneWidget);
    expect(find.byKey(const Key('submitted-url')), findsNothing);
    await verifyResultAndAnswer(tester);
    expectNoFlutterError(tester, 'URL result');

    await openAnalyzer(
      tester,
      const Key('analyze-email-card'),
      stage: 'open email analyzer',
    );
    await tester.enterText(
      find.byKey(const Key('message-body-field')),
      'TEST FIXTURE: Act now and enter your password at '
      'https://user@paypal-login.example.com/verify',
    );
    await tester.ensureVisible(find.byKey(const Key('analyze-message-button')));
    await tester.tap(find.byKey(const Key('analyze-message-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 80,
    );

    expect(find.byKey(const Key('message-analysis-results')), findsOneWidget);
    expect(find.text('High Risk'), findsOneWidget);
    expect(find.byKey(const Key('result-experience')), findsOneWidget);
    expect(find.byKey(const Key('result-immediate-action')), findsOneWidget);
    expect(find.byKey(const Key('result-confidence')), findsOneWidget);
    expect(
      tester
          .widget<TextFormField>(find.byKey(const Key('message-body-field')))
          .controller
          ?.text,
      isEmpty,
    );
    await verifyResultAndAnswer(tester);
    expectNoFlutterError(tester, 'Email result');

    await openAnalyzer(
      tester,
      const Key('analyze-sms-card'),
      stage: 'open SMS analyzer',
    );
    await tester.enterText(
      find.byKey(const Key('message-body-field')),
      'TEST FIXTURE: Reply with your verification code right now.',
    );
    await tester.ensureVisible(find.byKey(const Key('analyze-message-button')));
    await tester.tap(find.byKey(const Key('analyze-message-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 80,
    );

    expect(find.byKey(const Key('message-analysis-results')), findsOneWidget);
    expect(find.text('High Risk'), findsOneWidget);
    expect(
      tester
          .widget<TextFormField>(find.byKey(const Key('message-body-field')))
          .controller
          ?.text,
      isEmpty,
    );
    await verifyResultAndAnswer(tester);
    expectNoFlutterError(tester, 'SMS result');

    await openAnalyzer(
      tester,
      const Key('analyze-qr-card'),
      stage: 'open QR analyzer',
    );
    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('qr-preview')), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
    await tester.tap(find.byKey(const Key('analyze-qr-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 80,
    );

    expect(find.byKey(const Key('qr-analysis-results')), findsOneWidget);
    expect(find.byKey(const Key('qr-preview')), findsNothing);
    expect(find.text('Low Risk'), findsOneWidget);
    expect(find.byKey(const Key('result-experience')), findsOneWidget);
    expect(find.byKey(const Key('result-immediate-action')), findsOneWidget);
    await verifyResultAndAnswer(tester);
    expectNoFlutterError(tester, 'QR result');

    await openAnalyzer(
      tester,
      const Key('analyze-screenshot-card'),
      stage: 'open screenshot analyzer',
    );
    await tester.tap(find.byKey(const Key('choose-screenshot-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('screenshot-preview')), findsOneWidget);
    await tester.tap(find.byKey(const Key('remove-screenshot-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('screenshot-preview')), findsNothing);
    await tester.tap(find.byKey(const Key('choose-screenshot-button')));
    await tester.pumpAndSettle();
    await tester.ensureVisible(
      find.byKey(const Key('analyze-screenshot-button')),
    );
    await tester.tap(find.byKey(const Key('analyze-screenshot-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 120,
    );

    expect(find.byKey(const Key('screenshot-results')), findsOneWidget);
    expect(find.byKey(const Key('screenshot-preview')), findsNothing);
    expect(find.byKey(const Key('result-experience')), findsOneWidget);
    await verifyResultAndAnswer(tester);
    expectNoFlutterError(tester, 'Screenshot result');

    await tester.tap(find.byKey(const Key('learn-destination')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    await waitForWidget(
      tester,
      find.byKey(const Key('learning-studio-home')),
      attempts: 80,
    );
    await tester.scrollUntilVisible(
      find.byKey(const Key('open-path-foundations')),
      400,
      scrollable: find
          .descendant(
            of: find.byKey(const Key('learning-studio-home')),
            matching: find.byType(Scrollable),
          )
          .first,
      maxScrolls: 20,
    );
    await tapKey(tester, 'open-path-foundations');
    await waitForWidget(
      tester,
      find.byKey(const Key('learning-path-foundations')),
    );
    expect(
      find.byKey(const Key('open-lesson-social_engineering_basics')),
      findsOneWidget,
    );
    expectNoFlutterError(tester, 'Learn flow');

    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('profile-sign-in')));
    await tester.pumpAndSettle();
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'web-e2e@example.test',
    );
    await tester.enterText(
      find.byKey(const Key('account-password')),
      'correct horse battery staple',
    );
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expectNoFlutterError(tester, 'Registration');
    expect(find.byKey(const Key('registration-confirmation')), findsOneWidget);
    await tester.tap(find.byKey(const Key('return-to-sign-in')));
    await tester.pump();
    await tester.enterText(
      find.byKey(const Key('account-password')),
      'correct horse battery staple',
    );
    await tester.tap(find.byKey(const Key('account-login')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.text('web-e2e@example.test'), findsOneWidget);
    expect(find.text('Nothing is selected automatically.'), findsOneWidget);
    final firstTransfer = find.byType(CheckboxListTile).first;
    await tester.ensureVisible(firstTransfer);
    await tester.tap(firstTransfer);
    await tester.pump();
    await tester.ensureVisible(find.byKey(const Key('transfer-selected')));
    await tester.tap(find.byKey(const Key('transfer-selected')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.textContaining('Selected analyses were added'), findsOneWidget);
    expect(find.text('Saved analysis history'), findsOneWidget);

    await openAnalyzer(
      tester,
      const Key('analyze-link-card'),
      stage: 'open authenticated link analyzer',
    );
    await tester.enterText(
      find.byKey(const Key('url-field')),
      'https://example.com/help',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await waitForWidget(
      tester,
      find.byKey(const Key('result-primary-reason')),
      attempts: 80,
    );
    await tester.ensureVisible(find.byKey(const Key('result-save-analysis')));
    await tester.tap(find.byKey(const Key('result-save-analysis')));
    await waitForWidget(tester, find.text('Saved'));
    expect(find.text('Saved'), findsOneWidget);

    await tester.tap(find.byKey(const Key('history-destination')));
    await tester.pumpAndSettle(const Duration(seconds: 1));
    expect(find.byKey(const Key('history-page')), findsOneWidget);
    expect(find.text('Link analysis'), findsWidgets);
    await tester.tap(find.byType(ListTile).first);
    await waitForWidget(tester, find.text('Saved result'));
    await waitForWidget(tester, find.textContaining('Risk:'));
    expect(find.byKey(const Key('saved-analysis-dialog')), findsOneWidget);
    await tester.tap(find.text('Close'));
    await tester.pumpAndSettle();

    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Log out'));
    await waitForWidget(
      tester,
      find.text('Sign in to view saved analyses'),
      attempts: 80,
    );
    expect(accountController.signedIn, isFalse);
    await tester.tap(find.byKey(const Key('profile-menu')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('profile-sign-in')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('account-login')), findsOneWidget);
    expect(
      tester
          .widget<EditableText>(
            find.descendant(
              of: find.byKey(const Key('account-password')),
              matching: find.byType(EditableText),
            ),
          )
          .controller
          .text,
      isEmpty,
    );
  });
}
