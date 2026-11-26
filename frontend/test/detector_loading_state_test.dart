import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/message_analysis/application/message_analysis_controller.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/message_analysis/presentation/message_analysis_page.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/presentation/qr_analysis_page.dart';
import 'package:security_analyzer_v1/features/url_analysis/application/url_analysis_controller.dart';
import 'package:security_analyzer_v1/features/url_analysis/data/url_analysis_api.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/presentation/url_analysis_page.dart';

import 'support/fixtures.dart';

SelectedQrImage _image([String name = 'synthetic.png']) => SelectedQrImage(
  filename: name,
  mediaType: 'image/png',
  bytes: base64Decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
    '/x8AAusB9Wl2nEAAAAAASUVORK5CYII=',
  ),
);

class _Picker implements QrImagePicker {
  Completer<SelectedQrImage?> pending = Completer<SelectedQrImage?>();
  int calls = 0;
  @override
  Future<SelectedQrImage?> pickImage() {
    calls++;
    return pending.future;
  }
}

class _QrGateway implements QrAnalysisGateway {
  Completer<QrAnalysisResponse> pending = Completer<QrAnalysisResponse>();
  int calls = 0;
  @override
  Future<QrAnalysisResponse> analyzeQr(QrSubmission submission) {
    calls++;
    return pending.future;
  }
}

class _UrlGateway implements UrlAnalysisGateway {
  final pending = Completer<AnalysisResult>();
  int calls = 0;
  @override
  Future<AnalysisResult> analyzeUrl(String url) {
    calls++;
    return pending.future;
  }
}

class _MessageGateway implements MessageAnalysisGateway {
  final pending = Completer<MessageAnalysisResult>();
  int calls = 0;
  @override
  Future<MessageAnalysisResult> analyzeMessage(MessageSubmission submission) {
    calls++;
    return pending.future;
  }
}

Widget _page(Widget child) => MaterialApp(home: Scaffold(body: child));

void main() {
  testWidgets('QR only shows analysis progress after explicit submission', (
    tester,
  ) async {
    final picker = _Picker();
    final gateway = _QrGateway();
    await tester.pumpWidget(
      _page(QrAnalysisPage(gateway: gateway, imagePicker: picker)),
    );
    final submit = find.byKey(const Key('analyze-qr-button'));
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pump();
    expect(find.text('Choosing image…'), findsOneWidget);
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(gateway.calls, 0);

    picker.pending.complete(null);
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    picker.pending = Completer<SelectedQrImage?>();
    await tester.tap(find.byKey(const Key('choose-qr-button')));
    await tester.pump();
    picker.pending.complete(_image());
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('qr-preview')), findsOneWidget);
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(gateway.calls, 0);

    await tester.ensureVisible(submit);
    await tester.tap(submit);
    await tester.pump();
    expect(find.text('Checking the QR code…'), findsOneWidget);
    expect(gateway.calls, 1);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    gateway.pending.complete(qrUrlResponseFixture());
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(find.byKey(const Key('qr-analysis-results')), findsOneWidget);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    expect(tester.takeException(), isNull);
  });

  test(
    'QR cancellation preserves selection and replacement wipes old bytes',
    () async {
      final picker = _Picker();
      final gateway = _QrGateway();
      final controller = QrAnalysisController(gateway, picker);
      final original = _image();
      var selecting = controller.selectImage();
      picker.pending.complete(original);
      await selecting;
      picker.pending = Completer<SelectedQrImage?>();
      selecting = controller.selectImage();
      await controller.analyze(); // Cannot submit while the chooser is open.
      await controller.selectImage(); // Cannot launch a second chooser.
      expect(picker.calls, 2);
      expect(gateway.calls, 0);
      picker.pending.complete(null);
      await selecting;
      expect(controller.state, QrAnalysisViewState.ready);
      expect(controller.previewBytes, same(original.bytes));
      picker.pending = Completer<SelectedQrImage?>();
      selecting = controller.selectImage();
      final replacement = _image('replacement.png');
      picker.pending.complete(replacement);
      await selecting;
      expect(original.bytes, everyElement(0));
      expect(controller.previewBytes, same(replacement.bytes));
      controller.dispose();
      expect(replacement.bytes, everyElement(0));
    },
  );

  test('QR cancelling a new upload preserves the completed result', () async {
    final picker = _Picker()..pending.complete(_image());
    final gateway = _QrGateway()..pending.complete(qrUrlResponseFixture());
    final controller = QrAnalysisController(gateway, picker);
    await controller.selectImage();
    await controller.analyze();
    final result = controller.result;
    picker.pending = Completer<SelectedQrImage?>()..complete(null);
    await controller.selectImage();
    expect(controller.state, QrAnalysisViewState.success);
    expect(controller.result, same(result));
    expect(controller.submittedFilename, 'synthetic.png');
    expect(gateway.calls, 1);
    controller.dispose();
  });

  testWidgets('QR picker and analysis errors stop progress and allow retry', (
    tester,
  ) async {
    final picker = _Picker();
    final gateway = _QrGateway();
    await tester.pumpWidget(
      _page(QrAnalysisPage(gateway: gateway, imagePicker: picker)),
    );
    final choose = find.byKey(const Key('choose-qr-button'));
    final submit = find.byKey(const Key('analyze-qr-button'));
    await tester.tap(choose);
    await tester.pump();
    picker.pending.completeError(
      const QrSelectionException('Choose a PNG or JPEG.'),
    );
    await tester.pumpAndSettle();
    expect(find.text('Choose a PNG or JPEG.'), findsOneWidget);
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(gateway.calls, 0);
    picker.pending = Completer<SelectedQrImage?>()..complete(_image());
    await tester.tap(choose);
    await tester.pumpAndSettle();
    await tester.ensureVisible(submit);
    await tester.tap(submit);
    await tester.pump();
    gateway.pending.completeError(Exception('synthetic failure'));
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(find.byType(AnalysisErrorCard), findsOneWidget);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    gateway.pending = Completer<QrAnalysisResponse>()
      ..complete(qrUrlResponseFixture());
    picker.pending = Completer<SelectedQrImage?>()..complete(_image());
    await tester.ensureVisible(choose);
    await tester.tap(choose);
    await tester.pumpAndSettle();
    await tester.ensureVisible(submit);
    await tester.tap(submit);
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('qr-analysis-results')), findsOneWidget);
    expect(gateway.calls, 2);
  });

  for (final fails in [false, true]) {
    testWidgets(
      'QR leaving during selection handles a late ${fails ? 'error' : 'file'}',
      (tester) async {
        final picker = _Picker();
        final gateway = _QrGateway();
        await tester.pumpWidget(
          _page(QrAnalysisPage(gateway: gateway, imagePicker: picker)),
        );
        await tester.tap(find.byKey(const Key('choose-qr-button')));
        await tester.pump();
        await tester.pumpWidget(_page(const Text('Another page')));
        final image = _image();
        if (fails) {
          picker.pending.completeError(Exception('synthetic picker failure'));
        } else {
          picker.pending.complete(image);
        }
        await tester.pumpAndSettle();
        if (!fails) expect(image.bytes, everyElement(0));
        expect(gateway.calls, 0);
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'QR leaving during analysis handles a late ${fails ? 'error' : 'result'}',
      (tester) async {
        final image = _image();
        final picker = _Picker()..pending.complete(image);
        final gateway = _QrGateway();
        await tester.pumpWidget(
          _page(QrAnalysisPage(gateway: gateway, imagePicker: picker)),
        );
        await tester.tap(find.byKey(const Key('choose-qr-button')));
        await tester.pumpAndSettle();
        await tester.ensureVisible(find.byKey(const Key('analyze-qr-button')));
        await tester.tap(find.byKey(const Key('analyze-qr-button')));
        await tester.pump();
        await tester.pumpWidget(_page(const Text('Another page')));
        if (fails) {
          gateway.pending.completeError(Exception('synthetic failure'));
        } else {
          gateway.pending.complete(qrUrlResponseFixture());
        }
        await tester.pumpAndSettle();
        expect(image.bytes, everyElement(0));
        expect(tester.takeException(), isNull);
      },
    );

    testWidgets(
      'Link progress starts at submit and clears after ${fails ? 'failure' : 'success'}',
      (tester) async {
        final gateway = _UrlGateway();
        await tester.pumpWidget(_page(UrlAnalysisPage(gateway: gateway)));
        expect(find.byType(AnalysisLoadingCard), findsNothing);
        await tester.enterText(
          find.byKey(const Key('url-field')),
          'https://example.com',
        );
        expect(gateway.calls, 0);
        expect(find.byType(AnalysisLoadingCard), findsNothing);
        await tester.tap(find.byKey(const Key('analyze-button')));
        await tester.pump();
        expect(find.byType(AnalysisLoadingCard), findsOneWidget);
        if (fails) {
          gateway.pending.completeError(Exception('synthetic failure'));
        } else {
          gateway.pending.complete(passiveDevelopmentResultFixture());
        }
        await tester.pumpAndSettle();
        expect(find.byType(AnalysisLoadingCard), findsNothing);
        expect(gateway.calls, 1);
        expect(tester.takeException(), isNull);
      },
    );

    for (final type in MessageType.values) {
      testWidgets(
        '${type.name} progress starts at submit and clears after ${fails ? 'failure' : 'success'}',
        (tester) async {
          final gateway = _MessageGateway();
          await tester.pumpWidget(
            _page(
              MessageAnalysisPage(gateway: gateway, initialMessageType: type),
            ),
          );
          expect(find.byType(AnalysisLoadingCard), findsNothing);
          await tester.enterText(
            find.byKey(const Key('message-body-field')),
            'Our meeting is tomorrow.',
          );
          expect(gateway.calls, 0);
          expect(find.byType(AnalysisLoadingCard), findsNothing);
          final submit = find.byKey(const Key('analyze-message-button'));
          await tester.ensureVisible(submit);
          await tester.tap(submit);
          await tester.pump();
          expect(find.byType(AnalysisLoadingCard), findsOneWidget);
          if (fails) {
            gateway.pending.completeError(Exception('synthetic failure'));
          } else {
            gateway.pending.complete(messageResponseFixture());
          }
          await tester.pumpAndSettle();
          expect(find.byType(AnalysisLoadingCard), findsNothing);
          expect(gateway.calls, 1);
          expect(tester.takeException(), isNull);
        },
      );
    }

    test(
      'Link ignores duplicate submissions and late ${fails ? 'errors' : 'results'} after leaving',
      () async {
        final gateway = _UrlGateway();
        final controller = UrlAnalysisController(gateway);
        final pending = controller.analyze('https://example.com');
        await controller.analyze('https://example.org');
        expect(gateway.calls, 1);
        controller.dispose();
        if (fails) {
          gateway.pending.completeError(Exception('synthetic failure'));
        } else {
          gateway.pending.complete(passiveDevelopmentResultFixture());
        }
        await pending;
        expect(controller.result, isNull);
        expect(controller.submittedUrl, isNull);
      },
    );

    test(
      'Message ignores duplicate submissions and late ${fails ? 'errors' : 'results'} after leaving',
      () async {
        final gateway = _MessageGateway();
        final controller = MessageAnalysisController(gateway);
        const submission = MessageSubmission(
          messageType: MessageType.sms,
          body: 'Synthetic test',
        );
        final pending = controller.analyze(submission);
        expect(await controller.analyze(submission), isFalse);
        expect(gateway.calls, 1);
        controller.dispose();
        if (fails) {
          gateway.pending.completeError(Exception('synthetic failure'));
        } else {
          gateway.pending.complete(messageResponseFixture());
        }
        expect(await pending, isFalse);
        expect(controller.result, isNull);
      },
    );
  }

  test(
    'QR double submission sends one request and ignores selection while analyzing',
    () async {
      final picker = _Picker()..pending.complete(_image());
      final gateway = _QrGateway();
      final controller = QrAnalysisController(gateway, picker);
      await controller.selectImage();
      final pending = controller.analyze();
      await controller.analyze();
      await controller.selectImage();
      expect(gateway.calls, 1);
      expect(picker.calls, 1);
      gateway.pending.complete(qrUrlResponseFixture());
      await pending;
      controller.dispose();
    },
  );
}
