import 'package:flutter_test/flutter_test.dart';
import 'package:security_analyzer_v1/features/qr_analysis/domain/qr_models.dart';

void main() {
  Map<String, Object?> content([String? address]) => {
    'content_type': 'url',
    'summary': 'A URL was decoded.',
    'payload_length': 32,
    'scheme_assumed': false,
    if (address != null)
      'website_address': {
        'schema_version': 'qr-website-address-1.0.0',
        'address': address,
      },
  };
  test('old QR results remain readable without an address preview', () {
    expect(QrContentSummary.fromJson(content()).websiteAddress, isNull);
  });
  test('numeric QR website preview is typed and retained only for display', () {
    expect(
      QrContentSummary.fromJson(content('https://192.0.2.1/')).websiteAddress,
      'https://192.0.2.1/',
    );
  });
  test('private URL components cannot reach the QR exercise', () {
    for (final value in [
      'https://example.com/private',
      'https://user@example.com/',
      'https://example.com/?token=secret',
      'https://example.com/#secret',
      'javascript:example.com',
    ]) {
      expect(
        () => QrContentSummary.fromJson(content(value)),
        throwsFormatException,
      );
    }
  });
}
