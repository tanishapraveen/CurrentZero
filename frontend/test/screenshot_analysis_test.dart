import 'dart:async';
import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/education/data/education_api.dart';
import 'package:security_analyzer_v1/features/education/domain/education_models.dart';
import 'package:security_analyzer_v1/features/results_experience/data/result_experience_api.dart';
import 'package:security_analyzer_v1/features/results_experience/domain/result_experience_models.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/application/screenshot_analysis_controller.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/data/screenshot_analysis_api.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/domain/screenshot_models.dart';
import 'package:security_analyzer_v1/features/screenshot_analysis/presentation/screenshot_analysis_page.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/presentation/url_analysis_page.dart';

import 'support/fixtures.dart';

void main() {
  testWidgets('screenshot selection never shows analysis progress', (
    tester,
  ) async {
    final picker = _PendingPicker();
    final gateway = _PendingGateway();
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ScreenshotAnalysisPage(
            gateway: gateway,
            imagePicker: picker,
            resultGateway: _ResultGateway(),
            educationGateway: _EducationGateway(),
          ),
        ),
      ),
    );
    final choose = find.byKey(const Key('choose-screenshot-button'));
    final submit = find.byKey(const Key('analyze-screenshot-button'));
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    await tester.tap(choose);
    await tester.pump();
    expect(find.text('Choosing image…'), findsOneWidget);
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(gateway.calls, 0);
    picker.pending.complete(null);
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    picker.pending = Completer<SelectedScreenshot?>()..complete(_selected());
    await tester.tap(choose);
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(gateway.calls, 0);
    await tester.ensureVisible(submit);
    await tester.tap(submit);
    await tester.pump();
    expect(find.byType(AnalysisLoadingCard), findsOneWidget);
    expect(gateway.calls, 1);
    gateway.pending.completeError(Exception('synthetic failure'));
    await tester.pumpAndSettle();
    expect(find.byType(AnalysisLoadingCard), findsNothing);
    expect(find.byType(AnalysisErrorCard), findsOneWidget);
    expect(tester.widget<FilledButton>(submit).onPressed, isNull);
    expect(tester.takeException(), isNull);
  });

  test(
    'screenshot cancellation, replacement, and duplicate calls are safe',
    () async {
      final original = _selected();
      final picker = _PendingPicker()..pending.complete(original);
      final gateway = _PendingGateway();
      final controller = ScreenshotAnalysisController(gateway, picker);
      await controller.selectImage();
      picker.pending = Completer<SelectedScreenshot?>();
      var selecting = controller.selectImage();
      await controller.selectImage();
      await controller.analyze();
      controller.removeImage();
      expect(picker.calls, 2);
      expect(gateway.calls, 0);
      picker.pending.complete(null);
      await selecting;
      expect(controller.state, ScreenshotViewState.ready);
      expect(controller.previewBytes, same(original.bytes));
      picker.pending = Completer<SelectedScreenshot?>();
      selecting = controller.selectImage();
      picker.pending.complete(_selected());
      await selecting;
      expect(original.bytes, everyElement(0));
      final pending = controller.analyze();
      await controller.analyze();
      await controller.selectImage();
      controller.removeImage();
      expect(gateway.calls, 1);
      expect(picker.calls, 3);
      gateway.pending.complete(_result());
      await pending;
      final result = controller.result;
      picker.pending = Completer<SelectedScreenshot?>()..complete(null);
      await controller.selectImage();
      expect(controller.state, ScreenshotViewState.success);
      expect(controller.result, same(result));
      controller.dispose();
    },
  );

  for (final fails in [false, true]) {
    test(
      'screenshot late picker ${fails ? 'error' : 'file'} after disposal is ignored',
      () async {
        final picker = _PendingPicker();
        final controller = ScreenshotAnalysisController(
          _PendingGateway(),
          picker,
        );
        final pending = controller.selectImage();
        controller.dispose();
        final selected = _selected();
        if (fails) {
          picker.pending.completeError(Exception('synthetic picker failure'));
        } else {
          picker.pending.complete(selected);
        }
        await pending;
        if (!fails) expect(selected.bytes, everyElement(0));
        expect(controller.previewBytes, isNull);
      },
    );

    test(
      'screenshot late analysis ${fails ? 'error' : 'result'} after disposal is ignored',
      () async {
        final selected = _selected();
        final gateway = _PendingGateway();
        final controller = ScreenshotAnalysisController(
          gateway,
          _Picker(selected),
        );
        await controller.selectImage();
        final pending = controller.analyze();
        controller.dispose();
        if (fails) {
          gateway.pending.completeError(Exception('synthetic failure'));
        } else {
          gateway.pending.complete(_result());
        }
        await pending;
        expect(selected.bytes, everyElement(0));
        expect(controller.result, isNull);
      },
    );
  }

  test('controller wipes selected bytes after completion', () async {
    final bytes = Uint8List.fromList(<int>[1, 2, 3, 4]);
    final controller = ScreenshotAnalysisController(
      _Gateway(_result()),
      _Picker(
        SelectedScreenshot(
          filename: 'sample.png',
          mediaType: 'image/png',
          bytes: bytes,
        ),
      ),
    );

    await controller.selectImage();
    expect(controller.previewBytes, same(bytes));
    await controller.analyze(wasExpected: ScreenshotExpected.unsure);

    expect(controller.state, ScreenshotViewState.success);
    expect(controller.previewBytes, isNull);
    expect(bytes, everyElement(0));
    expect(controller.submittedFilename, 'sample.png');
    controller.dispose();
    expect(controller.submittedFilename, isNull);
  });

  testWidgets('preview supports accessible replace and remove controls', (
    tester,
  ) async {
    final bytes = base64Decode(
      'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
      '/x8AAusB9Wl2nEAAAAAASUVORK5CYII=',
    );
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ScreenshotAnalysisPage(
            gateway: _Gateway(_result()),
            imagePicker: _Picker(
              SelectedScreenshot(
                filename: 'sample.png',
                mediaType: 'image/png',
                bytes: bytes,
              ),
            ),
            resultGateway: _ResultGateway(),
            educationGateway: _EducationGateway(),
          ),
        ),
      ),
    );

    expect(
      find.byKey(const Key('screenshot-privacy-disclosure')),
      findsOneWidget,
    );
    await tester.tap(find.byKey(const Key('choose-screenshot-button')));
    await tester.pump();

    expect(find.byKey(const Key('screenshot-preview')), findsOneWidget);
    expect(find.text('Replace image'), findsOneWidget);
    expect(find.byKey(const Key('remove-screenshot-button')), findsOneWidget);

    await tester.tap(find.byKey(const Key('remove-screenshot-button')));
    await tester.pump();
    expect(find.byKey(const Key('screenshot-preview')), findsNothing);
    expect(bytes, everyElement(0));
  });

  test('screenshot education gateway uses only additive V2 routes', () async {
    const analysisId = '00000000-0000-4000-8000-000000000001';
    late http.Request captured;
    final payload =
        Map<String, Object?>.from(
            readJsonFixture('investigator_url_deterministic.json'),
          )
          ..['schema_version'] = '2.0.0'
          ..['input_type'] = 'screenshot';
    final client = MockClient((request) async {
      captured = request;
      return http.Response(
        jsonEncode(payload),
        200,
        headers: const {'content-type': 'application/json'},
      );
    });
    final gateway = HttpEducationGateway(
      AnalysisApiClient(
        client: client,
        baseUri: Uri.parse('http://127.0.0.1:8000'),
      ),
      analysisApiPrefix: '/api/v2',
    );

    final report = await gateway.loadInvestigator(analysisId);

    expect(report.inputType, InputType.screenshot);
    expect(captured.method, 'POST');
    expect(captured.url.path, '/api/v2/analyses/$analysisId/investigator');
  });
}

final class _Picker implements ScreenshotImagePicker {
  _Picker(this.selection);

  SelectedScreenshot? selection;

  @override
  Future<SelectedScreenshot?> pickImage() async {
    final selected = selection;
    selection = null;
    return selected;
  }
}

SelectedScreenshot _selected() => SelectedScreenshot(
  filename: 'synthetic.png',
  mediaType: 'image/png',
  bytes: base64Decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
    '/x8AAusB9Wl2nEAAAAAASUVORK5CYII=',
  ),
);

final class _PendingPicker implements ScreenshotImagePicker {
  Completer<SelectedScreenshot?> pending = Completer<SelectedScreenshot?>();
  int calls = 0;
  @override
  Future<SelectedScreenshot?> pickImage() {
    calls++;
    return pending.future;
  }
}

final class _PendingGateway implements ScreenshotAnalysisGateway {
  final pending = Completer<ScreenshotAnalysisResult>();
  int calls = 0;
  @override
  Future<ScreenshotAnalysisResult> analyzeScreenshot(
    SelectedScreenshot image, {
    ScreenshotExpected? wasExpected,
  }) {
    calls++;
    return pending.future;
  }
}

final class _Gateway implements ScreenshotAnalysisGateway {
  const _Gateway(this.result);

  final ScreenshotAnalysisResult result;

  @override
  Future<ScreenshotAnalysisResult> analyzeScreenshot(
    SelectedScreenshot image, {
    ScreenshotExpected? wasExpected,
  }) async => result;
}

final class _ResultGateway implements ResultExperienceGateway {
  @override
  Future<ResultExperience> loadResultExperience(String analysisId) =>
      throw UnimplementedError();
}

final class _EducationGateway implements EducationGateway {
  @override
  Future<KnowledgeCheckAnswerResult> answerKnowledgeCheck({
    required String analysisId,
    required String checkId,
    required String selectedAnswerId,
  }) => throw UnimplementedError();

  @override
  Future<KnowledgeCheck> loadKnowledgeCheck(String analysisId) =>
      throw UnimplementedError();

  @override
  Future<InvestigatorReport> loadInvestigator(String analysisId) =>
      throw UnimplementedError();

  @override
  Future<TodayYouLearned> loadTodayYouLearned(String analysisId) =>
      throw UnimplementedError();
}

ScreenshotAnalysisResult _result() =>
    ScreenshotAnalysisResult.fromJson(<String, Object?>{
      'schema_version': 'screenshot-analysis-2.0.0',
      'analysis_id': '00000000-0000-0000-0000-000000000001',
      'status': 'insufficient_evidence',
      'risk': null,
      'confidence': null,
      'suspicious_evidence': <Object?>[],
      'protective_evidence': <Object?>[],
      'unavailable_checks': <Object?>[],
      'uncertainty': <String, Object?>{
        'summary': 'Not enough passive evidence.',
        'factors': <Object?>['No sender verification.'],
      },
      'recommended_action': <String, Object?>{
        'summary': 'Verify independently.',
        'steps': <Object?>['Use an official route.'],
      },
      'model_version': 'development-screenshot-decision-table-2.0.0',
      'feature_schema_version': 'screenshot-features-2.0.0',
      'policy_version': 'composition-policy-2.2.0',
      'qr_findings': <Object?>[],
      'ocr': null,
    });
