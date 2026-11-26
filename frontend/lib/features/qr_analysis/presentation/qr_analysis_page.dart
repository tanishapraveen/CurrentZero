import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../../accounts/application/account_controller.dart';
import '../../education/data/education_api.dart';
import '../../education/presentation/education_experience.dart';
import '../../results_experience/data/result_experience_api.dart';
import '../../results_experience/domain/result_experience_models.dart';
import '../../results_experience/presentation/result_experience_view.dart';
import '../../shared_analysis/domain/user_context_input.dart';
import '../../url_analysis/presentation/url_analysis_page.dart';
import '../application/qr_analysis_controller.dart';
import '../data/qr_analysis_api.dart';
import '../domain/qr_models.dart';

class QrAnalysisPage extends StatefulWidget {
  const QrAnalysisPage({
    required this.gateway,
    required this.imagePicker,
    this.educationGateway,
    this.accountController,
    this.onUnsentInputChanged,
    super.key,
  });

  final QrAnalysisGateway gateway;
  final QrImagePicker imagePicker;
  final EducationGateway? educationGateway;
  final AccountController? accountController;
  final ValueChanged<bool>? onUnsentInputChanged;

  @override
  State<QrAnalysisPage> createState() => _QrAnalysisPageState();
}

class _QrAnalysisPageState extends State<QrAnalysisPage> {
  final _resultsKey = GlobalKey();
  final _sourceController = TextEditingController();
  late final QrAnalysisController _controller;
  bool? _expected;
  bool _lastReportedUnsent = false;

  @override
  void initState() {
    super.initState();
    _controller = QrAnalysisController(widget.gateway, widget.imagePicker)
      ..addListener(_onChanged);
    _sourceController.addListener(_reportUnsentInput);
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_onChanged)
      ..dispose();
    _sourceController.removeListener(_reportUnsentInput);
    _sourceController.dispose();
    super.dispose();
  }

  void _onChanged() {
    _reportUnsentInput();
    if (mounted) {
      setState(() {});
    }
  }

  void _reportUnsentInput() {
    final hasUnsent =
        _controller.previewBytes != null ||
        _sourceController.text.trim().isNotEmpty ||
        _expected != null;
    if (hasUnsent == _lastReportedUnsent) return;
    _lastReportedUnsent = hasUnsent;
    widget.onUnsentInputChanged?.call(hasUnsent);
  }

  UserContextInput? _context() {
    final source = _sourceController.text.trim();
    if (source.isEmpty && _expected == null) {
      return null;
    }
    return UserContextInput(
      sourceDescription: source.isEmpty ? null : source,
      expected: _expected,
    );
  }

  Future<void> _analyze() async {
    FocusManager.instance.primaryFocus?.unfocus();
    await _controller.analyze(userContext: _context());
    if (!mounted) return;
    if (_controller.state == QrAnalysisViewState.success) {
      _sourceController.clear();
      _expected = null;
      _reportUnsentInput();
      if (widget.educationGateway == null ||
          widget.educationGateway is ResultExperienceGateway) {
        _scrollToResults();
      }
    }
  }

  void _scrollToResults() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final resultsContext = _resultsKey.currentContext;
      if (!mounted || resultsContext == null) return;
      Scrollable.ensureVisible(
        resultsContext,
        duration: MediaQuery.disableAnimationsOf(context)
            ? Duration.zero
            : const Duration(milliseconds: 280),
        curve: Curves.easeOutCubic,
        alignment: 0,
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    final analyzing = _controller.state == QrAnalysisViewState.loading;
    final selecting = _controller.state == QrAnalysisViewState.selecting;
    final busy = analyzing || selecting;
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 24, 20, 48),
      child: Align(
        alignment: Alignment.topCenter,
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 860),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                'Check a QR code',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Choose one PNG or JPEG image.',
                style: TextStyle(color: AppColors.mutedText, fontSize: 16),
              ),
              const SizedBox(height: 20),
              OutlinedButton.icon(
                key: const Key('choose-qr-button'),
                onPressed: busy ? null : _controller.selectImage,
                icon: const Icon(Icons.add_photo_alternate_outlined),
                label: Text(selecting ? 'Choosing image…' : 'Choose QR image'),
              ),
              if (_controller.previewBytes != null) ...[
                const SizedBox(height: 16),
                Semantics(
                  label: 'Selected QR image preview',
                  child: Container(
                    key: const Key('qr-preview'),
                    constraints: const BoxConstraints(maxHeight: 240),
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.raisedSurface,
                      borderRadius: BorderRadius.circular(18),
                      border: Border.all(color: AppColors.blue),
                    ),
                    child: Image.memory(
                      _controller.previewBytes!,
                      fit: BoxFit.contain,
                      errorBuilder: (_, _, _) => const Center(
                        child: Text(
                          'The preview could not be shown. Try a clearer image.',
                        ),
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  _controller.filename ?? 'Selected image',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: AppColors.mutedText),
                ),
              ],
              const SizedBox(height: 12),
              ExpansionTile(
                key: const Key('qr-context-section'),
                tilePadding: EdgeInsets.zero,
                title: const Text('Optional context'),
                subtitle: const Text(
                  'Tell us where you saw the code, if you know.',
                ),
                children: [
                  TextField(
                    key: const Key('qr-source-field'),
                    controller: _sourceController,
                    maxLength: 280,
                    decoration: const InputDecoration(
                      labelText: 'Where did you see this QR code?',
                    ),
                  ),
                  DropdownButtonFormField<bool?>(
                    key: const Key('qr-expected-field'),
                    initialValue: _expected,
                    decoration: const InputDecoration(
                      labelText: 'Were you expecting it?',
                    ),
                    items: const [
                      DropdownMenuItem(
                        value: null,
                        child: Text('Not specified'),
                      ),
                      DropdownMenuItem(value: true, child: Text('Yes')),
                      DropdownMenuItem(value: false, child: Text('No')),
                    ],
                    onChanged: busy
                        ? null
                        : (value) => setState(() {
                            _expected = value;
                            _reportUnsentInput();
                          }),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                key: const Key('analyze-qr-button'),
                onPressed: busy || _controller.previewBytes == null
                    ? null
                    : _analyze,
                icon: const Icon(Icons.qr_code_scanner),
                label: const Text('Analyze QR code'),
              ),
              const SizedBox(height: 24),
              if (analyzing)
                const AnalysisLoadingCard(message: 'Checking the QR code…')
              else if (_controller.state == QrAnalysisViewState.failure)
                AnalysisErrorCard(message: _controller.errorMessage!)
              else if (_controller.state == QrAnalysisViewState.success)
                QrAnalysisResults(
                  key: _resultsKey,
                  result: _controller.result!,
                  uploadedFilename: _controller.submittedFilename,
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

class QrAnalysisResults extends StatelessWidget {
  const QrAnalysisResults({
    required this.result,
    this.uploadedFilename,
    this.educationGateway,
    this.accountController,
    super.key,
  });

  final QrAnalysisResponse result;
  final String? uploadedFilename;
  final EducationGateway? educationGateway;
  final AccountController? accountController;

  @override
  Widget build(BuildContext context) {
    final urlResult = result.urlAnalysis;
    final gateway = educationGateway;
    if (gateway is ResultExperienceGateway) {
      return Column(
        key: const Key('qr-analysis-results'),
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          ResultExperienceView(
            detector: DetectorResultViewData.fromQr(result),
            qrWebsiteAddress: result.content.websiteAddress,
            uploadedFilename: uploadedFilename,
            resultGateway: gateway as ResultExperienceGateway,
            educationGateway: gateway as EducationGateway,
            accountController: accountController,
          ),
        ],
      );
    }
    if (educationGateway != null) {
      return Column(
        key: const Key('qr-analysis-results'),
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          EducationExperience(
            analysisId: result.analysisId,
            gateway: educationGateway!,
            accountController: accountController,
            analysisResult: urlResult,
            evidenceSupplement: _QrEvidenceSupplement(result: result),
            onReady: () => Scrollable.ensureVisible(
              context,
              duration: MediaQuery.disableAnimationsOf(context)
                  ? Duration.zero
                  : const Duration(milliseconds: 280),
              curve: Curves.easeOutCubic,
              alignment: 0,
            ),
          ),
        ],
      );
    }
    return Column(
      key: const Key('qr-analysis-results'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _QrCard(
          icon: Icons.qr_code_2,
          color: AppColors.blue,
          title: 'Decoded content: ${result.content.contentType.label}',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(result.content.summary),
              const SizedBox(height: 10),
              Text(
                'Input: QR • Status: ${result.status.name} • '
                'Stage: ${result.stage.name} • '
                '${result.preliminary ? 'Preliminary' : 'Final for completed checks'}',
              ),
              const SizedBox(height: 10),
              Text(
                '${result.content.payloadLength} decoded characters; content hidden.',
                style: const TextStyle(color: AppColors.mutedText),
              ),
              if (result.content.schemeAssumed) ...[
                const SizedBox(height: 8),
                const Text(
                  'HTTPS was assumed because the decoded URL did not show a scheme.',
                  key: Key('qr-scheme-assumed'),
                ),
              ],
            ],
          ),
        ),
        const SizedBox(height: 16),
        if (urlResult != null) ...[
          Text(
            'Decoded URL analysis',
            style: Theme.of(
              context,
            ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 12),
          AnalysisResults(result: urlResult),
        ] else ...[
          _QrCard(
            icon: Icons.info_outline,
            color: AppColors.caution,
            title: 'No URL risk result',
            child: const Text(
              'This QR code did not contain a supported URL. Its content type was '
              'classified safely, but it was not assigned a URL risk or confidence.',
              key: Key('qr-no-risk-result'),
            ),
          ),
        ],
        const SizedBox(height: 16),
        _QrCard(
          icon: Icons.visibility_off_outlined,
          color: AppColors.caution,
          title: 'QR checks and uncertainty',
          child: _QrBulletList(
            intro: result.uncertainty.summary,
            items: [
              ...result.unavailableChecks.map(
                (item) => '${item.title}: ${item.reason}',
              ),
              ...result.uncertainty.factors,
            ],
          ),
        ),
        if (result.userContextSummary != null) ...[
          const SizedBox(height: 16),
          _QrCard(
            icon: Icons.person_outline,
            color: AppColors.blue,
            title: 'User-provided context',
            child: Text(result.userContextSummary!.summary),
          ),
        ],
        const SizedBox(height: 16),
        _QrCard(
          icon: Icons.health_and_safety_outlined,
          color: AppColors.green,
          title: 'QR recommended action',
          child: _QrBulletList(
            intro: result.recommendedAction.summary,
            items: result.recommendedAction.steps,
          ),
        ),
        const SizedBox(height: 16),
        _QrCard(
          icon: Icons.info_outline,
          color: AppColors.pink,
          title: 'QR analysis versions',
          child: Text(
            'Decoder: ${result.decoderVersion}\n'
            'Policy: ${result.policyVersion}\n'
            'API schema: ${result.schemaVersion}',
          ),
        ),
      ],
    );
  }
}

class _QrEvidenceSupplement extends StatelessWidget {
  const _QrEvidenceSupplement({required this.result});

  final QrAnalysisResponse result;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Decoded content type: ${result.content.contentType.label}',
          style: const TextStyle(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 4),
        Text(result.content.summary),
        const SizedBox(height: 4),
        Text(
          '${result.content.payloadLength} decoded characters; content hidden.',
          style: const TextStyle(color: AppColors.mutedText),
        ),
        if (result.content.schemeAssumed) ...[
          const SizedBox(height: 8),
          const Text(
            'HTTPS was assumed because the decoded URL did not show a scheme.',
            key: Key('qr-scheme-assumed'),
          ),
        ],
        if (result.userContextSummary != null) ...[
          const SizedBox(height: 12),
          Text('User-provided context: ${result.userContextSummary!.summary}'),
        ],
      ],
    );
  }
}

class _QrCard extends StatelessWidget {
  const _QrCard({
    required this.icon,
    required this.color,
    required this.title,
    required this.child,
  });

  final IconData icon;
  final Color color;
  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: color),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            child,
          ],
        ),
      ),
    );
  }
}

class _QrBulletList extends StatelessWidget {
  const _QrBulletList({required this.intro, required this.items});

  final String intro;
  final List<String> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(intro),
        const SizedBox(height: 10),
        for (final item in items)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('•  ', style: TextStyle(color: AppColors.yellow)),
                Expanded(child: Text(item)),
              ],
            ),
          ),
      ],
    );
  }
}
