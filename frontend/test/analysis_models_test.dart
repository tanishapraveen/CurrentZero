import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/url_analysis/domain/analysis_models.dart';

import 'support/fixtures.dart';

void main() {
  test('canonical result fixture parses exhaustively', () {
    final result = passiveDevelopmentResultFixture();

    expect(result.schemaVersion, '1.1.0');
    expect(result.inputType, InputType.url);
    expect(result.status, AnalysisStatus.complete);
    expect(result.stage, AnalysisStage.passiveAnalysis);
    expect(result.preliminary, isFalse);
    expect(result.risk?.level, RiskLevel.caution);
    expect(result.confidence?.level, ConfidenceLevel.moderate);
    expect(result.suspiciousEvidence.single.evidenceId, 'known_url_shortener');
    expect(result.protectiveEvidence, hasLength(2));
    expect(result.unavailableChecks, hasLength(4));
    expect(result.modelVersion, 'development-rule-predictor-1.0.0');
  });

  test('every enum rejects unknown server values', () {
    expect(() => InputType.parse('unknown'), throwsFormatException);
    expect(() => AnalysisStatus.parse('unknown'), throwsFormatException);
    expect(() => AnalysisStage.parse('unknown'), throwsFormatException);
    expect(() => RiskLevel.parse('unknown'), throwsFormatException);
    expect(() => ConfidenceLevel.parse('unknown'), throwsFormatException);
    expect(() => EvidenceCategory.parse('unknown'), throwsFormatException);
    expect(() => EvidenceImportance.parse('unknown'), throwsFormatException);
    expect(() => EvidenceSource.parse('unknown'), throwsFormatException);
    expect(() => EducationalConcept.parse('unknown'), throwsFormatException);
    expect(() => QrContentType.parse('unknown'), throwsFormatException);
    expect(() => RequestedActionType.parse('unknown'), throwsFormatException);
  });

  test(
    'QR URL and plain-text response variants parse without decoded content',
    () {
      final url = qrUrlResponseFixture();
      final text = qrTextResponseFixture();

      expect(url.content.contentType, QrContentType.url);
      expect(url.content.schemeAssumed, isTrue);
      expect(url.urlAnalysis?.inputType, InputType.url);
      expect(text.content.contentType, QrContentType.plainText);
      expect(text.urlAnalysis, isNull);
    },
  );

  test(
    'message result parses actions, URL summaries, and context separation',
    () {
      final result = messageResponseFixture();

      expect(result.analysis.inputType, InputType.sms);
      expect(result.analysis.stage, AnalysisStage.aggregation);
      expect(
        result.requestedActions.single.actionType,
        RequestedActionType.provideCredentials,
      );
      expect(result.urlProcessing.analyzedCount, 1);
      expect(
        result.urlAnalyses.single.analysis?.risk?.level,
        RiskLevel.highRisk,
      );
      expect(result.contextualCaution?.affectsTechnicalRisk, isFalse);
      expect(
        result.contextualCaution?.concernIds,
        contains('user_context_sender_unknown'),
      );
    },
  );

  test('approved risk and confidence labels remain distinct', () {
    expect(RiskLevel.lowRisk.label, 'Low Risk');
    expect(RiskLevel.caution.label, 'Caution');
    expect(RiskLevel.highRisk.label, 'High Risk');
    expect(ConfidenceLevel.low.label, 'Low');
    expect(ConfidenceLevel.moderate.label, 'Moderate');
    expect(ConfidenceLevel.high.label, 'High');
  });
}
