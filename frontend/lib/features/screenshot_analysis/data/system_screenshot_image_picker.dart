import 'package:image_picker/image_picker.dart';

import '../application/screenshot_analysis_controller.dart';
import '../domain/screenshot_models.dart';

const int maxScreenshotBytes = 8 * 1024 * 1024;

final class SystemScreenshotImagePicker implements ScreenshotImagePicker {
  factory SystemScreenshotImagePicker({ImagePicker? picker}) {
    final activePicker = picker ?? ImagePicker();
    return SystemScreenshotImagePicker.withPicker(
      () => activePicker.pickImage(source: ImageSource.gallery),
    );
  }

  const SystemScreenshotImagePicker.withPicker(this._pickImage);

  final Future<XFile?> Function() _pickImage;

  @override
  Future<SelectedScreenshot?> pickImage() async {
    final file = await _pickImage();
    if (file == null) return null;
    final extension = file.name.split('.').last.toLowerCase();
    final mediaType = switch (extension) {
      'png' => 'image/png',
      'jpg' || 'jpeg' => 'image/jpeg',
      _ => throw const ScreenshotSelectionException(
        'Choose a PNG or JPEG screenshot.',
      ),
    };
    final bytes = await file.readAsBytes();
    if (bytes.length > maxScreenshotBytes) {
      bytes.fillRange(0, bytes.length, 0);
      throw const ScreenshotSelectionException(
        'That image is larger than 8 MiB. Choose a smaller screenshot.',
      );
    }
    return SelectedScreenshot(
      filename: file.name,
      mediaType: mediaType,
      bytes: bytes,
    );
  }
}
