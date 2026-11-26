import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/core/theme/app_theme.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/guided_changes.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/results_experience/presentation/result_input_comparison.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'support/fixtures.dart';

class _Urls implements UrlAnalysisGateway {
  final calls = <String>[];
  bool fail = false;
  Completer<AnalysisResult>? pending;
  @override
  Future<AnalysisResult> analyzeUrl(String url) async {
    calls.add(url);
    if (fail) throw Exception('private exception must not be displayed');
    if (pending != null) return pending!.future;
    return lowRiskResultFixture();
  }
}

class _Messages implements MessageAnalysisGateway {
  final calls = <MessageSubmission>[];
  @override
  Future<MessageAnalysisResult> analyzeMessage(
    MessageSubmission submission,
  ) async {
    calls.add(submission);
    return MessageAnalysisResult.fromJson(messageResponseJsonFixture());
  }
}

DetectorResultViewData _result({
  MessageSubmission? submission,
  bool image = false,
  List<String>? screenshotClues,
}) {
  final json = readJsonFixture('url_analysis_passive_development.json');
  if (submission != null) json['input_type'] = submission.messageType.name;
  if (image) json['input_type'] = 'qr';
  if (screenshotClues != null) {
    json['input_type'] = 'screenshot';
    final template = Map<String, Object?>.from(
      (json['suspicious_evidence'] as List).first as Map,
    );
    json['suspicious_evidence'] = [
      for (final id in screenshotClues) {...template, 'evidence_id': id},
    ];
    json['protective_evidence'] = [];
  }
  return DetectorResultViewData.fromAnalysis(AnalysisResult.fromJson(json));
}

Widget _host(
  _Urls urls,
  _Messages messages, {
  String? text,
  MessageSubmission? submission,
  bool image = false,
  String? qrWebsiteAddress,
  List<String>? screenshotClues,
}) => MaterialApp(
  theme: AppTheme.dark,
  home: Scaffold(
    body: SingleChildScrollView(
      child: ResultComparisonScope(
        urlGateway: urls,
        messageGateway: messages,
        child: ResultInputComparison(
          original: _result(
            submission: submission,
            image: image,
            screenshotClues: screenshotClues,
          ),
          originalText: text,
          qrWebsiteAddress: qrWebsiteAddress,
          messageSubmission: submission,
        ),
      ),
    ),
  ),
);

Future<void> _choose(WidgetTester tester, int index) async {
  final control = find.byKey(Key('guided-change-$index'));
  await tester.ensureVisible(control);
  await tester.tap(control);
  await tester.pumpAndSettle();
}

void main() {
  testWidgets(
    'screenshot changes match multiple clues and check only practice text',
    (tester) async {
      final messages = _Messages();
      final urls = _Urls();
      await tester.pumpWidget(
        _host(
          urls,
          messages,
          screenshotClues: [
            'screenshot_credential_request',
            'screenshot_verification_code_request',
            'screenshot_urgency',
          ],
        ),
      );
      expect(
        find.text('Practice text using the clues in your screenshot'),
        findsOneWidget,
      );
      expect(
        find.text('Send your password now.\nSend your verification code now.'),
        findsOneWidget,
      );
      expect(find.text('Original'), findsNothing);
      await _choose(tester, 1);
      expect(messages.calls.single.body, 'Send your verification code now.');
      expect(urls.calls, isEmpty);
      expect(find.text('Practice text with this change'), findsOneWidget);
      expect(find.textContaining('Changed practice text:'), findsOneWidget);
      expect(find.textContaining('→'), findsNothing);
      expect(find.textContaining('not your image'), findsOneWidget);
      await _choose(tester, 0);
      expect(find.byKey(const Key('comparison-risk')), findsNothing);
      expect(messages.calls, hasLength(1));
    },
  );

  test('screenshot practice choices differ and follow available clues', () {
    for (final ids in <List<String>>[
      ['screenshot_payment_request'],
      ['screenshot_personal_information_request'],
      ['screenshot_high_risk_url'],
      ['screenshot_urgency'],
      [],
    ]) {
      final set = guidedChanges(_result(screenshotClues: ids), null);
      expect(set.isOriginal, isFalse);
      expect(set.exampleCanBeChecked, isTrue);
      expect(
        set.choices.map((c) => c.text).toSet(),
        hasLength(set.choices.length),
      );
      expect(set.choices.first.text, isNot(contains('password')));
      if (ids.isEmpty) expect(set.sourceNote, 'A separate practice message');
      if (ids.contains('screenshot_payment_request')) {
        expect(set.choices.first.text, contains('payment'));
      }
      if (ids.contains('screenshot_personal_information_request')) {
        expect(set.choices.first.text, contains('home address'));
      }
    }
  });
  testWidgets(
    'QR exercise rechecks only its private-detail-free website address',
    (tester) async {
      final urls = _Urls();
      final messages = _Messages();
      await tester.pumpWidget(
        _host(
          urls,
          messages,
          image: true,
          qrWebsiteAddress: 'https://192.0.2.1/',
        ),
      );
      expect(find.text('Website address from your QR'), findsOneWidget);
      expect(find.text('From your QR'), findsOneWidget);
      expect(find.text('https://192.0.2.1/'), findsOneWidget);
      expect(find.textContaining('full QR link'), findsOneWidget);
      await _choose(tester, 1);
      expect(urls.calls, ['http://192.0.2.1/']);
      expect(messages.calls, isEmpty);
      expect(find.text('Changed address: Low Risk'), findsOneWidget);
      expect(find.textContaining('→'), findsNothing);
      await _choose(tester, 2);
      expect(urls.calls.last, 'https://trusted.example@192.0.2.1/');
      expect(find.textContaining('Look after @'), findsOneWidget);
      expect(find.byType(TextField), findsNothing);
    },
  );
  testWidgets('guided URL choices use original URL without any typing', (
    tester,
  ) async {
    final urls = _Urls();
    await tester.pumpWidget(
      _host(urls, _Messages(), text: 'https://example.com/help'),
    );
    expect(find.byType(TextField), findsNothing);
    expect(find.text('https://example.com/help'), findsOneWidget);
    await _choose(tester, 1);
    expect(urls.calls, ['http://example.com/help']);
    expect(find.text('Your link with this change'), findsOneWidget);
    expect(find.text('Your original link'), findsNothing);
    expect(find.text('Risk: Caution → Low Risk'), findsOneWidget);
    await _choose(tester, 2);
    expect(urls.calls.last, 'https://trusted.example@example.com/help');
    expect(find.textContaining('Look after @'), findsOneWidget);
    await _choose(tester, 0);
    expect(find.text('https://example.com/help'), findsOneWidget);
    expect(find.text('Your original link'), findsOneWidget);
    expect(find.byKey(const Key('comparison-risk')), findsNothing);
  });
  testWidgets('official wording changes the actual URL and rechecks it', (
    tester,
  ) async {
    final urls = _Urls();
    await tester.pumpWidget(
      _host(urls, _Messages(), text: 'https://example.com/help'),
    );
    await _choose(tester, 3);
    expect(find.text('ACCOUNT NOTICE'), findsNothing);
    expect(
      find.text('https://example.com/official-security/help'),
      findsOneWidget,
    );
    expect(urls.calls, ['https://example.com/official-security/help']);
    expect(find.textContaining('Anyone running a website'), findsOneWidget);
  });
  testWidgets('analysis failure preserves teaching without leaking errors', (
    tester,
  ) async {
    final urls = _Urls()..fail = true;
    await tester.pumpWidget(
      _host(urls, _Messages(), text: 'https://example.com/help'),
    );
    await _choose(tester, 1);
    expect(find.textContaining('new check could not finish'), findsOneWidget);
    expect(find.textContaining('private exception'), findsNothing);
    expect(find.byKey(const Key('guided-change-explanation')), findsOneWidget);
  });
  testWidgets('late comparison cannot overwrite the newly selected original', (
    tester,
  ) async {
    final urls = _Urls()..pending = Completer<AnalysisResult>();
    await tester.pumpWidget(
      _host(urls, _Messages(), text: 'https://example.com/help'),
    );
    await _choose(tester, 1);
    await _choose(tester, 0);
    urls.pending!.complete(lowRiskResultFixture());
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('comparison-risk')), findsNothing);
    expect(find.text('https://example.com/help'), findsOneWidget);
  });
  for (final type in MessageType.values) {
    testWidgets(
      '${type.name} guided changes preserve the request and metadata',
      (tester) async {
        final messages = _Messages();
        final submission = MessageSubmission(
          messageType: type,
          body: 'Send your password now.',
          displayedSender: 'Example Team',
          subject: type == MessageType.email ? 'Notice' : null,
        );
        await tester.pumpWidget(
          _host(
            _Urls(),
            messages,
            text: submission.body,
            submission: submission,
          ),
        );
        await _choose(tester, 1);
        expect(messages.calls.single.body, 'Send your password when you can.');
        expect(messages.calls.single.messageType, type);
        expect(messages.calls.single.displayedSender, 'Example Team');
        expect(messages.calls.single.subject, submission.subject);
        expect(submission.body, 'Send your password now.');
        expect(find.byType(TextField), findsNothing);
      },
    );
  }
  testWidgets(
    'missing raw image input uses a labeled example without pretending to reanalyze the image',
    (tester) async {
      final urls = _Urls();
      final messages = _Messages();
      await tester.pumpWidget(_host(urls, messages, image: true));
      expect(find.byType(TextField), findsNothing);
      await _choose(tester, 1);
      expect(urls.calls, isEmpty);
      expect(messages.calls, isEmpty);
      expect(find.byKey(const Key('comparison-risk')), findsNothing);
      expect(find.textContaining('not the full link'), findsOneWidget);
    },
  );
  test('URL transformations preserve destination path query and fragment', () {
    final set = guidedChanges(_result(), 'https://example.com/a?q=one#part');
    for (final choice in set.choices) {
      final uri = Uri.parse(choice.text);
      expect(uri.host, 'example.com');
      expect(
        uri.path,
        choice == set.choices.last ? '/official-security/a' : '/a',
      );
      expect(uri.query, 'q=one');
      expect(uri.fragment, 'part');
    }
    final without = guidedChanges(
      _result(),
      'https://brand.example@example.com/a',
    );
    expect(without.choices[2].text, 'https://example.com/a');
    expect(without.choices[2].label, 'Remove the name before @');
  });
  testWidgets('guided choices remain usable at 320px and large text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        home: MediaQuery(
          data: const MediaQueryData(
            textScaler: TextScaler.linear(2),
            disableAnimations: true,
          ),
          child: Scaffold(
            body: SingleChildScrollView(
              child: ResultInputComparison(
                original: _result(),
                originalText: 'https://example.com/help',
              ),
            ),
          ),
        ),
      ),
    );
    await _choose(tester, 2);
    expect(tester.takeException(), isNull);
  });

  test('formal edits change message wording and protect links and addresses', () {
    for (final type in MessageType.values) {
      final submission = MessageSubmission(
        messageType: type,
        body:
            'Send your password now. https://example.com/now?next=pay user@example.com',
      );
      final set = guidedChanges(
        _result(submission: submission),
        submission.body,
      );
      final formal = set.choices.last;
      expect(formal.styled, isFalse);
      expect(
        formal.text,
        contains('For account verification, provide your password'),
      );
      expect(formal.text, contains('https://example.com/now?next=pay'));
      expect(formal.text, contains('user@example.com'));
      expect(set.choices[1].text, contains('https://example.com/now?next=pay'));
      expect(set.choices.first.text, submission.body);
    }
  });

  test(
    'formal changes adapt to parcel, money, code and unmatched messages',
    () {
      for (final (body, expected) in [
        (
          'Your package is waiting. Update info here: bit.ly/test',
          'Please confirm your delivery details',
        ),
        (
          'Pay \$1.49 at https://example.com/pay',
          'Please submit a payment of \$1.49',
        ),
        ('Send your code now.', 'For account verification, provide your code'),
        ('Verify your information.', 'Please confirm your information'),
        (
          'The meeting is at noon.',
          'Our support team has authorized this request.',
        ),
      ]) {
        final submission = MessageSubmission(
          messageType: MessageType.sms,
          body: body,
        );
        final set = guidedChanges(_result(submission: submission), body);
        expect(set.choices.last.text, contains(expected));
        expect(set.choices.last.text, isNot(body));
        expect(set.choices.last.explanation, contains('has not been verified'));
      }
    },
  );

  testWidgets('formal message edit goes through the real gateway interface', (
    tester,
  ) async {
    final messages = _Messages();
    final submission = MessageSubmission(
      messageType: MessageType.sms,
      body: 'Send your code now.',
    );
    await tester.pumpWidget(
      _host(_Urls(), messages, text: submission.body, submission: submission),
    );
    await _choose(tester, 2);
    expect(
      messages.calls.single.body,
      'For account verification, provide your code at this time.',
    );
    expect(find.text('Your message with this change'), findsOneWidget);
    expect(find.byKey(const Key('comparison-risk')), findsOneWidget);
  });
}
