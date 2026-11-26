import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/accounts/application/account_controller.dart';
import 'package:security_analyzer_v1/features/accounts/data/account_api.dart';
import 'package:security_analyzer_v1/features/accounts/domain/account_models.dart';
import 'package:security_analyzer_v1/features/accounts/presentation/account_page.dart';

final class FakeAccountGateway implements AccountGateway {
  AccountUser? nextUser;
  ApiException? registrationError;
  ApiException? loginError;
  ApiException? savedAnalysisError;
  Future<SavedAnalysisDetail>? pendingSavedAnalysis;
  List<AnalysisHistoryItem> savedHistory = const [];
  int registrationCalls = 0;
  int passwordResetRequestCalls = 0;
  int verificationRequestCalls = 0;
  int loginCalls = 0;
  String? registeredEmail;
  String? registeredPassword;
  String? loginEmail;
  String? loginPassword;
  List<AnalysisHistoryItem> candidates = <AnalysisHistoryItem>[
    AnalysisHistoryItem(
      analysisId: '00000000-0000-0000-0000-000000000001',
      inputType: 'url',
      status: 'complete',
      risk: 'caution',
      confidence: 'moderate',
      createdAt: DateTime.utc(2026, 7, 28),
    ),
  ];
  List<String> transferredIds = <String>[];
  String? deletedPassword;

  @override
  ApiTransport get transport => ApiTransport.web;

  @override
  Future<AccountSessionSnapshot> initialize() async =>
      AccountSessionSnapshot(user: nextUser);

  @override
  Future<AccountUser> login({
    required String email,
    required String password,
  }) async {
    loginCalls += 1;
    loginEmail = email;
    loginPassword = password;
    if (loginError case final error?) throw error;
    return nextUser!;
  }

  @override
  Future<String> requestPasswordReset(String email) async {
    passwordResetRequestCalls += 1;
    return 'Check your email.';
  }

  @override
  Future<String> requestEmailVerification(String email) async {
    verificationRequestCalls += 1;
    return 'If that address can receive a verification message, check its email.';
  }

  @override
  Future<String> completePasswordReset(String code, String newPassword) async =>
      'Password updated.';

  @override
  Future<String> completeEmailVerification(String code) async =>
      'Email verified.';

  @override
  Future<String> register({
    required String email,
    required String password,
  }) async {
    registrationCalls += 1;
    registeredEmail = email;
    registeredPassword = password;
    if (registrationError case final error?) throw error;
    return 'If an account can be created for this address, it is ready. Sign in using the same email and password.';
  }

  @override
  Future<TransferPreview?> loadTransferPreview() async =>
      TransferPreview(candidates: candidates, selectedIds: const <String>[]);

  @override
  Future<List<AnalysisHistoryItem>> loadHistory() async => savedHistory;

  @override
  Future<SavedAnalysisDetail> loadSavedAnalysis(String analysisId) async {
    if (savedAnalysisError case final error?) throw error;
    if (pendingSavedAnalysis case final pending?) return pending;
    return SavedAnalysisDetail(
      analysisId: analysisId,
      inputType: 'url',
      risk: 'caution',
      confidence: 'moderate',
      uncertainty: 'Passive checks cannot prove safety.',
      recommendedAction: 'Verify through a trusted channel.',
    );
  }

  @override
  Future<ProgressSummary> loadProgress() async => const ProgressSummary(
    totalAttempts: 0,
    correctAttempts: 0,
    topicsStarted: 0,
    topics: <TopicProgressItem>[],
  );

  @override
  Future<void> transferSelected(List<String> analysisIds) async {
    transferredIds = List<String>.of(analysisIds);
  }

  @override
  Future<void> deleteAccount(String password) async {
    deletedPassword = password;
  }

  @override
  Future<void> logout() async {}

  @override
  Future<void> saveAnalysis(String analysisId) async {}
}

void main() {
  testWidgets('anonymous account screen explains optional account use', (
    tester,
  ) async {
    final controller = AccountController(FakeAccountGateway());
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );

    expect(
      find.textContaining('analyze and learn without an account'),
      findsOneWidget,
    );
    expect(find.byKey(const Key('account-login')), findsOneWidget);
    expect(find.byKey(const Key('account-register')), findsOneWidget);
  });

  testWidgets(
    'registration blocks malformed email and short password locally',
    (tester) async {
      final gateway = FakeAccountGateway();
      final controller = AccountController(gateway);
      await controller.initialize();
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(body: AccountPage(controller: controller)),
        ),
      );

      await tester.enterText(
        find.byKey(const Key('account-email')),
        'not-an-email',
      );
      await tester.enterText(
        find.byKey(const Key('account-password')),
        'short',
      );
      await tester.ensureVisible(find.byKey(const Key('account-register')));
      await tester.tap(find.byKey(const Key('account-register')));
      await tester.pump();

      expect(gateway.registrationCalls, 0);
      expect(find.text('Enter a valid email address.'), findsOneWidget);
      expect(find.text('Use at least 8 characters.'), findsOneWidget);
      final emailField = tester.widget<EditableText>(
        find.descendant(
          of: find.byKey(const Key('account-email')),
          matching: find.byType(EditableText),
        ),
      );
      expect(emailField.focusNode.hasFocus, isTrue);
    },
  );

  testWidgets('valid registration shows neutral signed-out next steps', (
    tester,
  ) async {
    final gateway = FakeAccountGateway();
    final controller = AccountController(gateway);
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    const password = 'correct horse battery staple';
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(find.byKey(const Key('account-password')), password);
    await tester.ensureVisible(find.byKey(const Key('account-register')));
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle();

    expect(gateway.registrationCalls, 1);
    expect(gateway.registeredEmail, 'student@example.test');
    expect(gateway.registeredPassword, password);
    expect(find.byKey(const Key('registration-confirmation')), findsOneWidget);
    expect(find.text('Continue to sign in'), findsOneWidget);
    expect(
      find.textContaining('always returns the same response'),
      findsOneWidget,
    );
    expect(
      find.textContaining('does not replace its password'),
      findsOneWidget,
    );
    expect(find.byKey(const Key('account-email')), findsNothing);
    expect(find.byKey(const Key('account-password')), findsNothing);
    expect(find.byKey(const Key('account-login')), findsNothing);
    expect(find.byKey(const Key('account-register')), findsNothing);
    expect(find.byKey(const Key('signed-out-verify-email')), findsNothing);
    expect(find.byKey(const Key('resend-verification')), findsNothing);
    expect(find.textContaining('verification'), findsNothing);
    expect(controller.signedIn, isFalse);
    expect(find.text('Use at least 8 characters.'), findsNothing);
    await tester.ensureVisible(find.byKey(const Key('return-to-sign-in')));
    await tester.tap(find.byKey(const Key('return-to-sign-in')));
    await tester.pump();

    expect(find.byKey(const Key('registration-confirmation')), findsNothing);
    expect(find.byKey(const Key('sign-in-after-registration')), findsOneWidget);
    expect(find.text('Use at least 8 characters.'), findsNothing);
    expect(
      tester
          .widget<EditableText>(
            find.descendant(
              of: find.byKey(const Key('account-email')),
              matching: find.byType(EditableText),
            ),
          )
          .controller
          .text,
      'student@example.test',
    );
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
    expect(
      tester
          .widget<EditableText>(
            find.descendant(
              of: find.byKey(const Key('account-password')),
              matching: find.byType(EditableText),
            ),
          )
          .focusNode
          .hasFocus,
      isTrue,
    );
  });

  testWidgets('password visibility is temporary and user controlled', (
    tester,
  ) async {
    final controller = AccountController(FakeAccountGateway());
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );

    EditableText passwordField() => tester.widget<EditableText>(
      find.descendant(
        of: find.byKey(const Key('account-password')),
        matching: find.byType(EditableText),
      ),
    );

    expect(passwordField().obscureText, isTrue);
    expect(find.byTooltip('Show password'), findsOneWidget);
    await tester.tap(find.byKey(const Key('toggle-account-password')));
    await tester.pump();
    expect(passwordField().obscureText, isFalse);
    expect(find.byTooltip('Hide password'), findsOneWidget);
  });

  testWidgets(
    'failed sign in after registration offers direct password recovery',
    (tester) async {
      final gateway = FakeAccountGateway()
        ..loginError = const ApiException(
          code: 'authentication_failed',
          message: 'Email or password is incorrect.',
          statusCode: 401,
        );
      final controller = AccountController(gateway);
      await controller.initialize();
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(body: AccountPage(controller: controller)),
        ),
      );

      const password = 'correct horse battery staple';
      await tester.enterText(
        find.byKey(const Key('account-email')),
        'existing@example.test',
      );
      await tester.enterText(
        find.byKey(const Key('account-password')),
        password,
      );
      await tester.ensureVisible(find.byKey(const Key('account-register')));
      await tester.tap(find.byKey(const Key('account-register')));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.byKey(const Key('return-to-sign-in')));
      await tester.tap(find.byKey(const Key('return-to-sign-in')));
      await tester.pump();
      await tester.enterText(
        find.byKey(const Key('account-password')),
        password,
      );
      await tester.ensureVisible(find.byKey(const Key('account-login')));
      await tester.tap(find.byKey(const Key('account-login')));
      await tester.pumpAndSettle();

      expect(find.text('That password did not work'), findsOneWidget);
      expect(
        find.textContaining('never replaces its password'),
        findsOneWidget,
      );
      expect(find.byKey(const Key('reset-after-registration')), findsOneWidget);

      await tester.ensureVisible(
        find.byKey(const Key('reset-after-registration')),
      );
      await tester.tap(find.byKey(const Key('reset-after-registration')));
      await tester.pumpAndSettle();
      expect(gateway.passwordResetRequestCalls, 1);
      expect(find.text('Enter your reset code'), findsOneWidget);
    },
  );

  testWidgets('new account can return and sign in immediately', (tester) async {
    final gateway = FakeAccountGateway();
    final controller = AccountController(gateway);
    await controller.initialize();
    gateway.nextUser = const AccountUser(
      userId: '00000000-0000-0000-0000-000000000010',
      email: 'student@example.test',
      emailVerified: false,
    );
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    const password = '12345678';
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(find.byKey(const Key('account-password')), password);
    await tester.ensureVisible(find.byKey(const Key('account-register')));
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.byKey(const Key('return-to-sign-in')));
    await tester.tap(find.byKey(const Key('return-to-sign-in')));
    await tester.pump();
    await tester.enterText(find.byKey(const Key('account-password')), password);
    await tester.ensureVisible(find.byKey(const Key('account-login')));
    await tester.tap(find.byKey(const Key('account-login')));
    await tester.pumpAndSettle();

    expect(controller.signedIn, isTrue);
    expect(gateway.loginCalls, 1);
    expect(gateway.loginEmail, 'student@example.test');
    expect(gateway.loginPassword, password);
    expect(find.text('Signed in'), findsOneWidget);
    expect(find.textContaining('Verification'), findsNothing);
  });

  testWidgets('exactly eight password characters are accepted and preserved', (
    tester,
  ) async {
    final gateway = FakeAccountGateway();
    final controller = AccountController(gateway);
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    const password = ' pass123';
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(find.byKey(const Key('account-password')), password);
    await tester.ensureVisible(find.byKey(const Key('account-register')));
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle();

    expect(gateway.registrationCalls, 1);
    expect(gateway.registeredPassword, password);
  });

  testWidgets('typed backend password detail is shown on its field', (
    tester,
  ) async {
    final gateway = FakeAccountGateway()
      ..registrationError = const ApiException(
        code: 'validation_error',
        message: 'Check the submitted fields and try again.',
        statusCode: 422,
        details: <ApiErrorDetail>[
          ApiErrorDetail(
            field: 'body.password',
            message: 'Backend password detail.',
            errorType: 'value_error',
          ),
        ],
      );
    final controller = AccountController(gateway);
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(
      find.byKey(const Key('account-password')),
      'correct horse battery staple',
    );
    await tester.ensureVisible(find.byKey(const Key('account-register')));
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle();

    expect(find.text('Backend password detail.'), findsOneWidget);
    final passwordField = tester.widget<EditableText>(
      find.descendant(
        of: find.byKey(const Key('account-password')),
        matching: find.byType(EditableText),
      ),
    );
    expect(passwordField.focusNode.hasFocus, isTrue);
  });

  testWidgets('successful login does not retain password after logout', (
    tester,
  ) async {
    final gateway = FakeAccountGateway();
    final controller = AccountController(gateway);
    await controller.initialize();
    gateway.nextUser = const AccountUser(
      userId: '00000000-0000-0000-0000-000000000010',
      email: 'student@example.test',
      emailVerified: true,
    );
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(
      find.byKey(const Key('account-password')),
      'correct horse battery staple',
    );
    await tester.ensureVisible(find.byKey(const Key('account-login')));
    await tester.tap(find.byKey(const Key('account-login')));
    await tester.pumpAndSettle();

    expect(controller.signedIn, isTrue);
    await tester.tap(find.byKey(const Key('account-logout')));
    await tester.pumpAndSettle();

    expect(controller.signedIn, isFalse);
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

  testWidgets('256 four-byte Unicode characters satisfy the UTF-8 boundary', (
    tester,
  ) async {
    final gateway = FakeAccountGateway();
    final controller = AccountController(gateway);
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    await tester.enterText(
      find.byKey(const Key('account-email')),
      'student@example.test',
    );
    await tester.enterText(
      find.byKey(const Key('account-password')),
      List<String>.filled(256, '😀').join(),
    );
    await tester.ensureVisible(find.byKey(const Key('account-register')));
    await tester.tap(find.byKey(const Key('account-register')));
    await tester.pumpAndSettle();

    expect(gateway.registrationCalls, 1);
  });

  testWidgets('transfer preview begins with nothing selected', (tester) async {
    final gateway = FakeAccountGateway()
      ..nextUser = const AccountUser(
        userId: '00000000-0000-0000-0000-000000000010',
        email: 'student@example.test',
        emailVerified: false,
      );
    final controller = AccountController(gateway);
    await controller.initialize();
    await controller.login('student@example.test', 'long password for testing');
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );

    final checkbox = tester.widget<CheckboxListTile>(
      find.byType(CheckboxListTile),
    );
    expect(checkbox.value, isFalse);
    expect(find.text('Signed in'), findsOneWidget);
    expect(find.textContaining('Verification'), findsNothing);
    expect(find.text('Learning progress'), findsOneWidget);
    expect(find.text('Saved analysis history'), findsOneWidget);
    expect(find.text('Settings and privacy'), findsOneWidget);
    expect(find.text('Nothing is selected automatically.'), findsOneWidget);
    expect(
      tester
          .widget<FilledButton>(find.byKey(const Key('transfer-selected')))
          .onPressed,
      isNull,
    );
  });

  testWidgets('keyboard focus follows email then password', (tester) async {
    final controller = AccountController(FakeAccountGateway());
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );

    await tester.tap(find.byKey(const Key('account-email')));
    await tester.pump();
    await tester.sendKeyEvent(LogicalKeyboardKey.tab);
    await tester.pump();

    final passwordField = tester.widget<EditableText>(
      find.descendant(
        of: find.byKey(const Key('account-password')),
        matching: find.byType(EditableText),
      ),
    );
    expect(passwordField.focusNode.hasFocus, isTrue);
  });

  testWidgets(
    'transfer none then individual selection supports selecting all',
    (tester) async {
      final gateway = FakeAccountGateway()
        ..nextUser = const AccountUser(
          userId: '00000000-0000-0000-0000-000000000010',
          email: 'student@example.test',
          emailVerified: false,
        )
        ..candidates = <AnalysisHistoryItem>[
          AnalysisHistoryItem(
            analysisId: '00000000-0000-0000-0000-000000000001',
            inputType: 'url',
            status: 'complete',
            risk: 'caution',
            confidence: 'moderate',
            createdAt: DateTime.utc(2026, 7, 28),
          ),
          AnalysisHistoryItem(
            analysisId: '00000000-0000-0000-0000-000000000002',
            inputType: 'message',
            status: 'complete',
            risk: 'high_risk',
            confidence: 'high',
            createdAt: DateTime.utc(2026, 7, 29),
          ),
        ];
      final controller = AccountController(gateway);
      await controller.initialize();
      await controller.login(
        'student@example.test',
        'long password for testing',
      );
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(body: AccountPage(controller: controller)),
        ),
      );

      expect(controller.selectedTransferIds, isEmpty);
      final boxes = find.byType(CheckboxListTile);
      await tester.ensureVisible(boxes.at(0));
      await tester.tap(boxes.at(0));
      await tester.pump();
      expect(controller.selectedTransferIds, hasLength(1));
      await tester.ensureVisible(boxes.at(1));
      await tester.pump();
      await tester.tap(boxes.at(1));
      await tester.pump();
      expect(controller.selectedTransferIds, hasLength(2));
      await tester.ensureVisible(find.byKey(const Key('transfer-selected')));
      await tester.pump();
      await tester.tap(find.byKey(const Key('transfer-selected')));
      await tester.pumpAndSettle();

      expect(gateway.transferredIds.toSet(), {
        '00000000-0000-0000-0000-000000000001',
        '00000000-0000-0000-0000-000000000002',
      });
    },
  );

  testWidgets('deletion confirmation is labeled and requires a password', (
    tester,
  ) async {
    final gateway = FakeAccountGateway()
      ..nextUser = const AccountUser(
        userId: '00000000-0000-0000-0000-000000000010',
        email: 'student@example.test',
        emailVerified: false,
      );
    final controller = AccountController(gateway);
    await controller.initialize();
    await controller.login('student@example.test', 'long password for testing');
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );
    await tester.ensureVisible(find.byKey(const Key('delete-account')));
    await tester.tap(find.byKey(const Key('delete-account')));
    await tester.pumpAndSettle();

    expect(find.text('Delete your account?'), findsOneWidget);
    expect(find.text('Keep account'), findsOneWidget);
    expect(find.text('Delete my account'), findsOneWidget);
    await tester.enterText(
      find.byKey(const Key('delete-password')),
      'long password for testing',
    );
    await tester.tap(find.byKey(const Key('confirm-delete-account')));
    await tester.pumpAndSettle();

    expect(gateway.deletedPassword, 'long password for testing');
    expect(find.text('Your account data was deleted.'), findsOneWidget);
  });

  testWidgets('200 percent text on a narrow screen remains scrollable', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(320, 640));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    final controller = AccountController(FakeAccountGateway());
    await controller.initialize();
    await tester.pumpWidget(
      MaterialApp(
        builder: (context, child) => MediaQuery(
          data: MediaQuery.of(
            context,
          ).copyWith(textScaler: const TextScaler.linear(2)),
          child: child!,
        ),
        home: Scaffold(body: AccountPage(controller: controller)),
      ),
    );

    expect(find.byType(SingleChildScrollView), findsOneWidget);
    expect(find.text('Save your learning'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
