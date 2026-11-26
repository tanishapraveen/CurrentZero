import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/presentation/message_analysis_page.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/presentation/qr_analysis_page.dart';
import 'package:security_analyzer_v1/features/shared_analysis/domain/user_context_input.dart';
import 'package:security_analyzer_v1/features/url_analysis/presentation/url_analysis_page.dart';

import 'support/fixtures.dart';

final class FixtureQrPicker implements QrImagePicker {
  FixtureQrPicker(this.image);

  final SelectedQrImage? image;

  @override
  Future<SelectedQrImage?> pickImage() async => image;
}

final class FixtureQrGateway implements QrAnalysisGateway {
  FixtureQrGateway(this.result);

  final QrAnalysisResponse result;
  QrSubmission? submission;
  List<int>? submittedBytes;

  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission value) async {
    submission = value;
    submittedBytes = List<int>.from(value.image.bytes);
    return result;
  }
}

final class FixtureMessageGateway implements MessageAnalysisGateway {
  FixtureMessageGateway(this.result);

  final MessageAnalysisResult result;
  MessageSubmission? submission;

  @override
  Future<MessageAnalysisResult> analyzeMessage(MessageSubmission value) async {
    submission = value;
    return result;
  }
}

void main() {
  test(
    'QR result keeps only the filename and clears it on replacement/disposal',
    () async {
      final bytes = Uint8List.fromList([1, 2, 3]);
      final controller = QrAnalysisController(
        FixtureQrGateway(qrUrlResponseFixture()),
        FixtureQrPicker(
          SelectedQrImage(
            filename: 'school-poster.png',
            mediaType: 'image/png',
            bytes: bytes,
          ),
        ),
      );
      await controller.selectImage();
      expect(controller.submittedFilename, isNull);
      await controller.analyze();
      expect(controller.submittedFilename, 'school-poster.png');
      expect(controller.previewBytes, isNull);
      expect(bytes, everyElement(0));
      await controller.selectImage();
      expect(controller.submittedFilename, isNull);
      controller.dispose();
      expect(controller.submittedFilename, isNull);
    },
  );
  testWidgets('QR upload shows preview then renders nested URL result safely', (
    tester,
  ) async {
    final bytes = Uint8List.fromList([1, 2, 3, 4]);
    final gateway = FixtureQrGateway(qrUrlResponseFixture());
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: QrAnalysisPage(
            gateway: gateway,
            imagePicker: FixtureQrPicker(
              SelectedQrImage(
                filename: 'safe-fixture.png',
                mediaType: 'image/png',
                bytes: bytes,
              ),
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('qr-preview')), findsOneWidget);

    await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
    await tester.tap(find.byKey(const Key('analyze-qr-button')));
    await tester.pumpAndSettle();

    expect(gateway.submittedBytes, [1, 2, 3, 4]);
    expect(bytes, everyElement(0));
    expect(find.byKey(const Key('qr-preview')), findsNothing);
    expect(find.byKey(const Key('qr-analysis-results')), findsOneWidget);
    expect(find.byKey(const Key('qr-scheme-assumed')), findsOneWidget);
    expect(find.byKey(const Key('analysis-results')), findsOneWidget);
    expect(find.byType(InertUrlText), findsNothing);
  });

  testWidgets('non-URL QR result never receives a risk label', (tester) async {
    final gateway = FixtureQrGateway(qrTextResponseFixture());
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: QrAnalysisPage(
            gateway: gateway,
            imagePicker: FixtureQrPicker(
              SelectedQrImage(
                filename: 'plain-text.png',
                mediaType: 'image/png',
                bytes: Uint8List.fromList([1]),
              ),
            ),
          ),
        ),
      ),
    );

    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
    await tester.tap(find.byKey(const Key('analyze-qr-button')));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('qr-no-risk-result')), findsOneWidget);
    expect(find.byKey(const Key('risk-summary')), findsNothing);
    expect(find.text('High Risk'), findsNothing);
  });

  testWidgets(
    'QR context is labeled and remains separate from technical risk',
    (tester) async {
      final gateway = FixtureQrGateway(qrUrlResponseFixture());
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: QrAnalysisPage(
              gateway: gateway,
              imagePicker: FixtureQrPicker(
                SelectedQrImage(
                  filename: 'context.png',
                  mediaType: 'image/png',
                  bytes: Uint8List.fromList([7]),
                ),
              ),
            ),
          ),
        ),
      );

      await tester.tap(find.byKey(const Key('qr-context-section')));
      await tester.pumpAndSettle();
      await tester.enterText(
        find.byKey(const Key('qr-source-field')),
        'Unexpected parking sign',
      );
      await tester.tap(find.byKey(const Key('choose-qr-button')));
      await tester.pumpAndSettle();
      await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
      await tester.tap(find.byKey(const Key('analyze-qr-button')));
      await tester.pumpAndSettle();

      expect(
        gateway.submission?.userContext?.sourceDescription,
        'Unexpected parking sign',
      );
    },
  );

  testWidgets(
    'message form submits compact context, clears raw text, and explains',
    (tester) async {
      final gateway = FixtureMessageGateway(messageResponseFixture());
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(body: MessageAnalysisPage(gateway: gateway)),
        ),
      );

      await tester.enterText(
        find.byKey(const Key('message-body-field')),
        'TEST FIXTURE: act now and enter your password.',
      );
      await tester.tap(find.byKey(const Key('message-context-section')));
      await tester.pumpAndSettle();
      await tester.ensureVisible(
        find.byKey(const Key('message-sender-recognition-field')),
      );
      await tester.pumpAndSettle();
      await tester.tap(
        find.byKey(const Key('message-sender-recognition-field')),
      );
      await tester.pumpAndSettle();
      await tester.tap(find.text('Unknown').last);
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('message-source-field')), findsNothing);
      expect(find.byKey(const Key('message-sender-claim-field')), findsNothing);
      expect(find.byKey(const Key('message-action-field')), findsNothing);
      await tester.ensureVisible(
        find.byKey(const Key('message-expected-field')),
      );
      await tester.tap(find.byKey(const Key('message-expected-field')));
      await tester.pumpAndSettle();
      await tester.tap(find.text('No').last);
      await tester.pumpAndSettle();
      await tester.ensureVisible(
        find.byKey(const Key('analyze-message-button')),
      );
      await tester.tap(find.byKey(const Key('analyze-message-button')));
      await tester.pumpAndSettle();

      expect(
        gateway.submission?.body,
        'TEST FIXTURE: act now and enter your password.',
      );
      expect(gateway.submission?.userContext?.sourceDescription, isNull);
      expect(gateway.submission?.userContext?.senderClaim, isNull);
      expect(gateway.submission?.userContext?.requestedAction, isNull);
      expect(gateway.submission?.userContext?.expected, isFalse);
      expect(
        gateway.submission?.userContext?.senderRecognition,
        SenderRecognition.unknown,
      );
      expect(
        tester
            .widget<TextFormField>(find.byKey(const Key('message-body-field')))
            .controller
            ?.text,
        isEmpty,
      );
      expect(find.byKey(const Key('message-analysis-results')), findsOneWidget);
      expect(find.text('High Risk'), findsOneWidget);
      expect(find.text('Confidence: Moderate'), findsOneWidget);
      expect(find.text('Requested actions'), findsOneWidget);
      expect(find.byKey(const Key('context-risk-separation')), findsOneWidget);
      expect(find.byType(InertUrlText), findsNothing);
    },
  );

  testWidgets('message form rejects blank text without calling the gateway', (
    tester,
  ) async {
    final gateway = FixtureMessageGateway(messageResponseFixture());
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(body: MessageAnalysisPage(gateway: gateway)),
      ),
    );

    await tester.ensureVisible(find.byKey(const Key('analyze-message-button')));
    await tester.tap(find.byKey(const Key('analyze-message-button')));
    await tester.pump();

    expect(
      find.text('Paste an email or SMS message to analyze.'),
      findsOneWidget,
    );
    expect(gateway.submission, isNull);
  });
}
