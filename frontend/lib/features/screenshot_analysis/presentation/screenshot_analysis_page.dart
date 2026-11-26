import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../../accounts/application/account_controller.dart';
import '../../education/data/education_api.dart';
import '../../results_experience/data/result_experience_api.dart';
import '../../results_experience/domain/result_experience_models.dart';
import '../../results_experience/presentation/result_experience_view.dart';
import '../../url_analysis/presentation/url_analysis_page.dart';
import '../application/screenshot_analysis_controller.dart';
import '../data/screenshot_analysis_api.dart';
import '../domain/screenshot_models.dart';

class ScreenshotAnalysisPage extends StatefulWidget {
  const ScreenshotAnalysisPage({
    required this.gateway,
    required this.imagePicker,
    required this.resultGateway,
    required this.educationGateway,
    this.accountController,
    this.onUnsentInputChanged,
    super.key,
  });

  final ScreenshotAnalysisGateway gateway;
  final ScreenshotImagePicker imagePicker;
  final ResultExperienceGateway resultGateway;
  final EducationGateway educationGateway;
  final AccountController? accountController;
  final ValueChanged<bool>? onUnsentInputChanged;

  @override
  State<ScreenshotAnalysisPage> createState() => _ScreenshotAnalysisPageState();
}

class _ScreenshotAnalysisPageState extends State<ScreenshotAnalysisPage> {
  late final ScreenshotAnalysisController _controller;
  ScreenshotExpected? _expected;
  bool _reportedUnsent = false;

  @override
  void initState() {
    super.initState();
    _controller = ScreenshotAnalysisController(
      widget.gateway,
      widget.imagePicker,
    )..addListener(_changed);
  }

  void _changed() {
    final hasUnsent = _controller.previewBytes != null || _expected != null;
    if (hasUnsent != _reportedUnsent) {
      _reportedUnsent = hasUnsent;
      widget.onUnsentInputChanged?.call(hasUnsent);
    }
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_changed)
      ..dispose();
    super.dispose();
  }

  Future<void> _analyze() async {
    await _controller.analyze(wasExpected: _expected);
    if (!mounted) return;
    if (_controller.state == ScreenshotViewState.success) {
      _expected = null;
      _changed();
    }
  }

  @override
  Widget build(BuildContext context) {
    final analyzing = _controller.state == ScreenshotViewState.loading;
    final selecting = _controller.state == ScreenshotViewState.selecting;
    final busy = selecting || analyzing;
    final preview = _controller.previewBytes;
    return SingleChildScrollView(
      key: const Key('screenshot-analysis-page'),
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 48),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 860),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                'Analyze a screenshot',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Upload a PNG or JPEG of the message or page you want to check.',
                style: TextStyle(color: AppColors.mutedText, fontSize: 16),
              ),
              const SizedBox(height: 16),
              const _PrivacyDisclosure(),
              const SizedBox(height: 16),
              OutlinedButton.icon(
                key: const Key('choose-screenshot-button'),
                onPressed: busy ? null : _controller.selectImage,
                icon: const Icon(Icons.add_photo_alternate_outlined),
                label: Text(
                  selecting
                      ? 'Choosing image…'
                      : preview == null
                      ? 'Choose image'
                      : 'Replace image',
                ),
              ),
              if (preview != null) ...[
                const SizedBox(height: 12),
                Semantics(
                  label: 'Selected screenshot preview',
                  image: true,
                  child: Container(
                    key: const Key('screenshot-preview'),
                    constraints: const BoxConstraints(maxHeight: 320),
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.raisedSurface,
                      border: Border.all(color: AppColors.blue),
                      borderRadius: BorderRadius.circular(18),
                    ),
                    child: Image.memory(preview, fit: BoxFit.contain),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  _controller.filename ?? 'Selected screenshot',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: AppColors.mutedText),
                ),
                TextButton.icon(
                  key: const Key('remove-screenshot-button'),
                  onPressed: busy ? null : _controller.removeImage,
                  icon: const Icon(Icons.delete_outline),
                  label: const Text('Remove image'),
                ),
              ],
              const SizedBox(height: 12),
              DropdownButtonFormField<ScreenshotExpected?>(
                key: const Key('screenshot-expected-field'),
                initialValue: _expected,
                decoration: const InputDecoration(
                  labelText: 'Were you expecting this? (optional)',
                ),
                items: const [
                  DropdownMenuItem(value: null, child: Text('Not specified')),
                  DropdownMenuItem(
                    value: ScreenshotExpected.yes,
                    child: Text('Yes'),
                  ),
                  DropdownMenuItem(
                    value: ScreenshotExpected.no,
                    child: Text('No'),
                  ),
                  DropdownMenuItem(
                    value: ScreenshotExpected.unsure,
                    child: Text('Unsure'),
                  ),
                ],
                onChanged: busy
                    ? null
                    : (value) => setState(() {
                        _expected = value;
                        _changed();
                      }),
              ),
              const SizedBox(height: 16),
              FilledButton.icon(
                key: const Key('analyze-screenshot-button'),
                onPressed: busy || preview == null ? null : _analyze,
                icon: const Icon(Icons.image_search_outlined),
                label: const Text('Analyze screenshot'),
              ),
              const SizedBox(height: 24),
              if (analyzing)
                const AnalysisLoadingCard(
                  message: 'Reading the picture and checking its clues…',
                )
              else if (_controller.state == ScreenshotViewState.failure)
                AnalysisErrorCard(message: _controller.errorMessage!)
              else if (_controller.state == ScreenshotViewState.success)
                ResultExperienceView(
                  key: const Key('screenshot-results'),
                  uploadedFilename: _controller.submittedFilename,
                  detector: DetectorResultViewData.fromScreenshot(
                    _controller.result!,
                  ),
                  resultGateway: widget.resultGateway,
                  educationGateway: widget.educationGateway,
                  accountController: widget.accountController,
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _PrivacyDisclosure extends StatelessWidget {
  const _PrivacyDisclosure();

  @override
  Widget build(BuildContext context) => Card(
    color: AppColors.raisedSurface,
    child: const Padding(
      padding: EdgeInsets.all(16),
      child: Text(
        'Privacy and limits: the raw screenshot is used only for this analysis '
        'and is not retained. The app does not verify sender identity, webpage '
        'identity, or guarantee destination safety. Only minimized findings may '
        'be saved when you explicitly choose Save.',
        key: Key('screenshot-privacy-disclosure'),
      ),
    ),
  );
}
