import 'package:image_picker/image_picker.dart';

import '../application/qr_analysis_controller.dart';
import '../domain/qr_models.dart';

const int maxQrImageBytes = 5 * 1024 * 1024;

final class SystemQrImagePicker implements QrImagePicker {
  factory SystemQrImagePicker({ImagePicker? picker}) {
    final activePicker = picker ?? ImagePicker();
    return SystemQrImagePicker.withPicker(
      () => activePicker.pickImage(source: ImageSource.gallery),
    );
  }

  const SystemQrImagePicker.withPicker(this._pickImage);

  final Future<XFile?> Function() _pickImage;

  @override
  Future<SelectedQrImage?> pickImage() async {
    final file = await _pickImage();
    if (file == null) {
      return null;
    }
    final filename = file.name;
    final extension = filename.split('.').last.toLowerCase();
    final mediaType = switch (extension) {
      'png' => 'image/png',
      'jpg' || 'jpeg' => 'image/jpeg',
      _ => throw const QrSelectionException(
        'Choose a PNG or JPEG image containing one QR code.',
      ),
    };
    final bytes = await file.readAsBytes();
    if (bytes.length > maxQrImageBytes) {
      bytes.fillRange(0, bytes.length, 0);
      throw const QrSelectionException(
        'That image is larger than 5 MiB. Choose a smaller PNG or JPEG.',
      );
    }
    return SelectedQrImage(
      filename: filename,
      mediaType: mediaType,
      bytes: bytes,
    );
  }
}
