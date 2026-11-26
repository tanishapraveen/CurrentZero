import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/presentation/message_analysis_page.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/presentation/qr_analysis_page.dart';
import 'package:security_analyzer_v1/features/results_experience/data/result_experience_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/presentation/url_analysis_page.dart';

import 'support/fixtures.dart';

final class _UrlGateway implements UrlAnalysisGateway {
  @override
  Future<AnalysisResult> analyzeUrl(String url) async =>
      passiveDevelopmentResultFixture();
}

final class _QrGateway implements QrAnalysisGateway {
  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission) async =>
      qrUrlResponseFixture();
}

final class _QrPicker implements QrImagePicker {
  @override
  Future<SelectedQrImage?> pickImage() async => SelectedQrImage(
    filename: 'safe-fixture.png',
    mediaType: 'image/png',
    bytes: Uint8List.fromList([1, 2, 3, 4]),
  );
}

final class _MessageGateway implements MessageAnalysisGateway {
  _MessageGateway(this.type);

  final MessageType type;

  @override
  Future<MessageAnalysisResult> analyzeMessage(
    MessageSubmission submission,
  ) async {
    final response = Map<String, Object?>.from(messageResponseJsonFixture())
      ..['input_type'] = type.name;
    return MessageAnalysisResult.fromJson(response);
  }
}

final class _CompositeEducationGateway
    implements EducationGateway, ResultExperienceGateway {
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) async => knowledgeCheckAnswerFixture();

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) async =>
      investigatorResponseFixture();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) async =>
      knowledgeCheckFixture();

  @override
  Future<ResultExperience> loadResultExperience(String analysisId) async =>
      resultExperienceFixture();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) async =>
      todayYouLearnedFixture();
}

Widget _host(Widget child) => MaterialApp(home: Scaffold(body: child));

void _expectSharedResult() {
  expect(find.byKey(const Key('result-experience')), findsOneWidget);
  expect(find.byKey(const Key('result-explore-ask')), findsOneWidget);
  expect(find.byKey(const Key('result-clue-scene')), findsOneWidget);
  expect(find.byKey(const Key('result-risk')), findsOneWidget);
  expect(find.byKey(const Key('result-confidence')), findsOneWidget);
  expect(find.byKey(const Key('education-experience')), findsNothing);
}

void main() {
  testWidgets('URL analysis selects the shared V2 result experience', (
    tester,
  ) async {
    await tester.pumpWidget(
      _host(
        UrlAnalysisPage(
          gateway: _UrlGateway(),
          educationGateway: _CompositeEducationGateway(),
        ),
      ),
    );

    await tester.enterText(
      find.byKey(const Key('url-field')),
      'https://example.com/help',
    );
    await tester.tap(find.byKey(const Key('analyze-button')));
    await tester.pumpAndSettle();

    _expectSharedResult();
    expect(find.byKey(const Key('submitted-url')), findsNothing);
  });

  testWidgets('QR analysis selects the shared V2 result experience', (
    tester,
  ) async {
    await tester.pumpWidget(
      _host(
        QrAnalysisPage(
          gateway: _QrGateway(),
          imagePicker: _QrPicker(),
          educationGateway: _CompositeEducationGateway(),
        ),
      ),
    );

    expect(find.text('Choose one PNG or JPEG image.'), findsOneWidget);
    expect(find.textContaining('Nothing encoded'), findsNothing);
    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
    await tester.tap(find.byKey(const Key('analyze-qr-button')));
    await tester.pumpAndSettle();

    _expectSharedResult();
    expect(find.byKey(const Key('qr-analysis-results')), findsOneWidget);
    await tester.ensureVisible(find.text('Evidence Details'));
    await tester.tap(find.text('Evidence Details'));
    await tester.pumpAndSettle();
    expect(find.textContaining('Decoded content type:'), findsOneWidget);
  });

  for (final type in MessageType.values) {
    testWidgets(
      '${type.name} analysis selects the shared V2 result experience',
      (tester) async {
        await tester.pumpWidget(
          _host(
            MessageAnalysisPage(
              gateway: _MessageGateway(type),
              educationGateway: _CompositeEducationGateway(),
              initialMessageType: type,
            ),
          ),
        );

        await tester.enterText(
          find.byKey(const Key('message-body-field')),
          'TEST FIXTURE: verify your account using a known contact method.',
        );
        await tester.ensureVisible(
          find.byKey(const Key('analyze-message-button')),
        );
        await tester.tap(find.byKey(const Key('analyze-message-button')));
        await tester.pumpAndSettle();

        _expectSharedResult();
        expect(
          find.byKey(const Key('message-analysis-results')),
          findsOneWidget,
        );
        await tester.ensureVisible(find.text('Evidence Details'));
        await tester.tap(find.text('Evidence Details'));
        await tester.pumpAndSettle();
        expect(find.textContaining('Requested actions:'), findsOneWidget);
      },
    );
  }
}
