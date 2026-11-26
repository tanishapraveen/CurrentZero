import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:security_analyzer_v1/core/network/analysis_api_client.dart';
import 'package:security_analyzer_v1/features/message_analysis/data/message_analysis_api.dart';
import 'package:security_analyzer_v1/features/message_analysis/domain/message_models.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/qr_analysis_api.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';
import 'package:security_analyzer_v1/features/shared_analysis/domain/user_context_input.dart';

import 'support/fixtures.dart';

void main() {
  test(
    'QR gateway sends bounded JSON/base64 and parses nested URL result',
    () async {
      late http.Request captured;
      final client = MockClient((request) async {
        captured = request;
        return http.Response(jsonEncode(qrUrlResponseJsonFixture()), 200);
      });
      final gateway = HttpQrAnalysisGateway(
        AnalysisApiClient(
          client: client,
          baseUri: Uri.parse('http://127.0.0.1:8000'),
        ),
      );

      final result = await gateway.analyzeQr(
        QrSubmission(
          image: SelectedQrImage(
            filename: 'safe-fixture.png',
            mediaType: 'image/png',
            bytes: Uint8List.fromList([1, 2, 3]),
          ),
          userContext: const UserContextInput(expected: false),
        ),
      );

      expect(captured.url.path, '/api/v1/analyses/qr');
      expect(jsonDecode(captured.body), <String, Object?>{
        'filename': 'safe-fixture.png',
        'declared_media_type': 'image/png',
        'image_base64': 'AQID',
        'user_context': <String, Object?>{'expected': false},
      });
      expect(result.urlAnalysis?.risk?.level.name, 'lowRisk');
    },
  );

  test(
    'message gateway sends optional fields and parses grounded actions',
    () async {
      late http.Request captured;
      final client = MockClient((request) async {
        captured = request;
        return http.Response(jsonEncode(messageResponseJsonFixture()), 200);
      });
      final gateway = HttpMessageAnalysisGateway(
        AnalysisApiClient(
          client: client,
          baseUri: Uri.parse('http://127.0.0.1:8000'),
        ),
      );

      final result = await gateway.analyzeMessage(
        const MessageSubmission(
          messageType: MessageType.email,
          body: 'Unmistakably fake fixture message.',
          displayedSender: 'Fixture Sender',
          subject: 'Fixture subject',
          claimedOrganization: 'Fixture Org',
          userContext: UserContextInput(
            sourceDescription: 'Test fixture',
            senderRecognition: SenderRecognition.unknown,
          ),
        ),
      );

      final submitted = jsonDecode(captured.body) as Map<String, dynamic>;
      expect(captured.url.path, '/api/v1/analyses/message');
      expect(submitted['message_type'], 'email');
      expect(submitted['body'], 'Unmistakably fake fixture message.');
      expect(submitted['user_context'], <String, Object?>{
        'source_description': 'Test fixture',
        'sender_recognition': 'unknown',
      });
      expect(result.requestedActions.single.supportingEvidenceIds, [
        'message_credential_request',
      ]);
      expect(result.contextualCaution?.affectsTechnicalRisk, isFalse);
      expect(
        result.contextualCaution?.concernIds,
        contains('user_context_sender_unknown'),
      );
    },
  );
}
