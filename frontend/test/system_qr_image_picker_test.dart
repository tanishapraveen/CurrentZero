import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:image_picker/image_picker.dart';
import 'package:security_analyzer_v1/features/qr_analysis/application/qr_analysis_controller.dart';
import 'package:security_analyzer_v1/features/qr_analysis/data/system_qr_image_picker.dart';

void main() {
  test('system QR picker accepts a bounded PNG in memory', () async {
    final picker = SystemQrImagePicker.withPicker(
      () async => _temporaryXFile('fixture.png', Uint8List.fromList([1, 2, 3])),
    );

    final selected = await picker.pickImage();

    expect(selected?.filename, 'fixture.png');
    expect(selected?.mediaType, 'image/png');
    expect(selected?.bytes, [1, 2, 3]);
  });

  test('system QR picker rejects an unsupported extension before reading', () {
    final picker = SystemQrImagePicker.withPicker(
      () async => _temporaryXFile('fixture.gif', Uint8List.fromList([1])),
    );

    expect(
      picker.pickImage(),
      throwsA(
        isA<QrSelectionException>().having(
          (error) => error.message,
          'message',
          contains('PNG or JPEG'),
        ),
      ),
    );
  });

  test('system QR picker rejects decoded bytes over five MiB', () {
    final picker = SystemQrImagePicker.withPicker(
      () async => _temporaryXFile('large.jpg', Uint8List(maxQrImageBytes + 1)),
    );

    expect(
      picker.pickImage(),
      throwsA(
        isA<QrSelectionException>().having(
          (error) => error.message,
          'message',
          contains('larger than 5 MiB'),
        ),
      ),
    );
  });
}

XFile _temporaryXFile(String name, Uint8List bytes) {
  final directory = Directory.systemTemp.createTempSync('qr-picker-test-');
  addTearDown(() => directory.deleteSync(recursive: true));
  final file = File('${directory.path}${Platform.pathSeparator}$name')
    ..writeAsBytesSync(bytes);
  return XFile(file.path);
}
