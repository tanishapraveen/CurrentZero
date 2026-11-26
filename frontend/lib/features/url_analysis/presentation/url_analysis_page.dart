import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../../accounts/application/account_controller.dart';
import '../../education/data/education_api.dart';
import '../../education/presentation/education_experience.dart';
import '../../results_experience/data/result_experience_api.dart';
import '../../results_experience/domain/result_experience_models.dart';
import '../../results_experience/presentation/result_experience_view.dart';
import '../application/url_analysis_controller.dart';
import '../data/url_analysis_api.dart';
import '../domain/analysis_models.dart';

class UrlAnalysisPage extends StatefulWidget {
  const UrlAnalysisPage({
    required this.gateway,
    this.educationGateway,
    this.accountController,
    this.onUnsentInputChanged,
    super.key,
  });

  final UrlAnalysisGateway gateway;
  final EducationGateway? educationGateway;
  final AccountController? accountController;
  final ValueChanged<bool>? onUnsentInputChanged;

  @override
  State<UrlAnalysisPage> createState() => _UrlAnalysisPageState();
}

class _UrlAnalysisPageState extends State<UrlAnalysisPage> {
  final _formKey = GlobalKey<FormState>();
  final _resultsKey = GlobalKey();
  final _urlController = TextEditingController();
  late final UrlAnalysisController _analysisController;
  String? _lastSubmittedInput;
  bool _lastReportedUnsent = false;

  @override
  void initState() {
    super.initState();
    _analysisController = UrlAnalysisController(widget.gateway)
      ..addListener(_onStateChanged);
    _urlController.addListener(_reportUnsentInput);
  }

  @override
  void dispose() {
    _analysisController
      ..removeListener(_onStateChanged)
      ..dispose();
    _urlController.removeListener(_reportUnsentInput);
    _urlController.dispose();
    super.dispose();
  }

  void _onStateChanged() {
    if (mounted) {
      setState(() {});
    }
  }

  void _reportUnsentInput() {
    final value = _urlController.text.trim();
    final hasUnsent = value.isNotEmpty && value != _lastSubmittedInput;
    if (hasUnsent == _lastReportedUnsent) return;
    _lastReportedUnsent = hasUnsent;
    widget.onUnsentInputChanged?.call(hasUnsent);
  }

  Future<void> _submit() async {
    if (!(_formKey.currentState?.validate() ?? false)) {
      return;
    }
    FocusManager.instance.primaryFocus?.unfocus();
    final submitted = _urlController.text.trim();
    await _analysisController.analyze(submitted);
    if (!mounted) return;
    if (_analysisController.state == UrlAnalysisViewState.success) {
      _lastSubmittedInput = submitted;
      _reportUnsentInput();
    }
    if (mounted &&
        _analysisController.state == UrlAnalysisViewState.success &&
        (widget.educationGateway == null ||
            widget.educationGateway is ResultExperienceGateway)) {
      _scrollToResults();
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
                'Check a suspicious link',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Paste a link you want to check.',
                style: TextStyle(color: AppColors.mutedText, fontSize: 16),
              ),
              const SizedBox(height: 20),
              _UrlForm(
                formKey: _formKey,
                controller: _urlController,
                loading:
                    _analysisController.state == UrlAnalysisViewState.loading,
                onSubmit: _submit,
              ),
              const SizedBox(height: 24),
              if (_analysisController.state == UrlAnalysisViewState.loading)
                const AnalysisLoadingCard(message: 'Checking the link…')
              else if (_analysisController.state ==
                  UrlAnalysisViewState.failure)
                AnalysisErrorCard(message: _analysisController.errorMessage!)
              else if (_analysisController.state ==
                  UrlAnalysisViewState.success) ...[
                if (widget.educationGateway case final educationGateway?)
                  if (educationGateway is ResultExperienceGateway)
                    ResultExperienceView(
                      key: _resultsKey,
                      detector: DetectorResultViewData.fromAnalysis(
                        _analysisController.result!,
                      ),
                      resultGateway:
                          educationGateway as ResultExperienceGateway,
                      educationGateway: educationGateway,
                      accountController: widget.accountController,
                      originalText: _analysisController.submittedUrl,
                    )
                  else
                    EducationExperience(
                      key: _resultsKey,
                      analysisId: _analysisController.result!.analysisId,
                      gateway: educationGateway,
                      accountController: widget.accountController,
                      analysisResult: _analysisController.result!,
                      onReady: _scrollToResults,
                      evidenceSupplement: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            'Submitted text — not a link',
                            style: TextStyle(fontWeight: FontWeight.w800),
                          ),
                          const SizedBox(height: 4),
                          InertUrlText(_analysisController.submittedUrl!),
                        ],
                      ),
                    )
                else
                  AnalysisResults(
                    key: _resultsKey,
                    result: _analysisController.result!,
                    submittedUrl: _analysisController.submittedUrl!,
                  ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

String? validateUrlInput(String? rawValue) {
  final value = rawValue?.trim() ?? '';
  if (value.isEmpty) {
    return 'Enter a URL to analyze.';
  }
  if (value.contains(RegExp(r'\s'))) {
    return 'Enter a URL without spaces.';
  }
  final schemeMatch = RegExp(r'^([A-Za-z][A-Za-z0-9+.-]*):').firstMatch(value);
  if (schemeMatch != null &&
      !value.contains('://') &&
      !(schemeMatch.group(1)?.contains('.') ?? false) &&
      schemeMatch.group(1)?.toLowerCase() != 'localhost') {
    return 'Only HTTP and HTTPS URLs are supported.';
  }
  final candidate = value.contains('://') ? value : 'https://$value';
  final uri = Uri.tryParse(candidate);
  if (uri == null ||
      !<String>{'http', 'https'}.contains(uri.scheme.toLowerCase()) ||
      uri.host.isEmpty) {
    return 'Enter a URL with a valid hostname.';
  }
  return null;
}

class _UrlForm extends StatelessWidget {
  const _UrlForm({
    required this.formKey,
    required this.controller,
    required this.loading,
    required this.onSubmit,
  });

  final GlobalKey<FormState> formKey;
  final TextEditingController controller;
  final bool loading;
  final Future<void> Function() onSubmit;

  @override
  Widget build(BuildContext context) {
    return Form(
      key: formKey,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextFormField(
            key: const Key('url-field'),
            controller: controller,
            enabled: !loading,
            keyboardType: TextInputType.url,
            textInputAction: TextInputAction.go,
            autocorrect: false,
            enableSuggestions: false,
            maxLength: 2048,
            decoration: const InputDecoration(
              labelText: 'Link',
              hintText: 'example.com/path',
              prefixIcon: Icon(Icons.link),
              helperText:
                  'You can paste a full link or just a website address.',
            ),
            validator: validateUrlInput,
            onFieldSubmitted: loading ? null : (_) => onSubmit(),
          ),
          const SizedBox(height: 8),
          FilledButton.icon(
            key: const Key('analyze-button'),
            onPressed: loading ? null : onSubmit,
            icon: const Icon(Icons.search),
            label: const Text('Analyze link'),
          ),
        ],
      ),
    );
  }
}

class AnalysisLoadingCard extends StatelessWidget {
  const AnalysisLoadingCard({required this.message, super.key});

  final String message;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      key: const Key('analysis-loading-status'),
      liveRegion: true,
      label: message,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Row(
            children: [
              const SizedBox.square(
                dimension: 24,
                child: CircularProgressIndicator(),
              ),
              const SizedBox(width: 16),
              Expanded(child: Text(message)),
            ],
          ),
        ),
      ),
    );
  }
}

class AnalysisErrorCard extends StatelessWidget {
  const AnalysisErrorCard({required this.message, super.key});

  final String message;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      key: const Key('analysis-error-status'),
      liveRegion: true,
      label: 'We could not analyze that input. $message',
      child: Card(
        key: const Key('analysis-error'),
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Icon(Icons.info_outline, color: AppColors.highRisk),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'We could not analyze that input',
                      style: TextStyle(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 4),
                    Text(message),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class InertUrlText extends StatelessWidget {
  const InertUrlText(this.value, {super.key});

  final String value;

  @override
  Widget build(BuildContext context) {
    return SelectableText(
      value,
      key: const Key('submitted-url'),
      style: const TextStyle(
        fontFamily: 'monospace',
        color: AppColors.mutedText,
      ),
    );
  }
}

class AnalysisResults extends StatelessWidget {
  const AnalysisResults({required this.result, this.submittedUrl, super.key});

  final AnalysisResult result;
  final String? submittedUrl;

  @override
  Widget build(BuildContext context) {
    final risk = result.risk;
    final confidence = result.confidence;
    return Column(
      key: const Key('analysis-results'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _RiskConfidenceSummary(risk: risk, confidence: confidence),
        if (risk?.level == RiskLevel.lowRisk) ...[
          const SizedBox(height: 12),
          const _LowRiskNotice(),
        ],
        const SizedBox(height: 16),
        _AnalysisScopeNotice(result: result),
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.description_outlined,
          iconColor: AppColors.blue,
          title: 'Analysis details',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _MetadataRow(label: 'Input type', value: result.inputType.name),
              _MetadataRow(label: 'Status', value: _statusLabel(result.status)),
              _MetadataRow(label: 'Stage', value: _stageLabel(result.stage)),
              _MetadataRow(
                label: 'Result',
                value: result.preliminary
                    ? 'Preliminary result'
                    : 'Final for the completed passive checks',
              ),
              if (submittedUrl != null) ...[
                const Divider(height: 28),
                const Text(
                  'Submitted text — not a link',
                  style: TextStyle(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                InertUrlText(submittedUrl!),
              ],
            ],
          ),
        ),
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.manage_search,
          iconColor: AppColors.yellow,
          title: 'Suspicious evidence',
          child: _EvidenceList(
            items: result.suspiciousEvidence,
            emptyMessage:
                'The app found no suspicious wording or URL structure. This '
                'does not prove that the destination is safe.',
          ),
        ),
        if (result.protectiveEvidence.isNotEmpty) ...[
          const SizedBox(height: 16),
          _SectionCard(
            icon: Icons.verified_user_outlined,
            iconColor: AppColors.green,
            title: 'Protective evidence',
            child: _EvidenceList(
              items: result.protectiveEvidence,
              emptyMessage: 'No protective evidence was observed.',
            ),
          ),
        ],
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.visibility_off_outlined,
          iconColor: AppColors.yellow,
          title: 'Checks not available',
          child: Column(
            children: result.unavailableChecks
                .map(
                  (check) => ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.remove_circle_outline),
                    title: Text(check.title),
                    subtitle: Text(check.reason),
                  ),
                )
                .toList(growable: false),
          ),
        ),
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.help_outline,
          iconColor: AppColors.yellow,
          title: 'Uncertainty',
          child: _BulletList(
            intro: result.uncertainty.summary,
            items: result.uncertainty.factors,
          ),
        ),
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.health_and_safety_outlined,
          iconColor: AppColors.green,
          title: 'Recommended action',
          child: _BulletList(
            intro: result.recommendedAction.summary,
            items: result.recommendedAction.steps,
          ),
        ),
        if (result.userContextSummary != null) ...[
          const SizedBox(height: 16),
          _SectionCard(
            icon: Icons.person_outline,
            iconColor: AppColors.blue,
            title: 'User-provided context',
            child: Text(result.userContextSummary!.summary),
          ),
        ],
        const SizedBox(height: 16),
        _SectionCard(
          icon: Icons.info_outline,
          iconColor: AppColors.pink,
          title: 'Analysis versions',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _MetadataRow(label: 'Model', value: result.modelVersion),
              _MetadataRow(
                label: 'Feature schema',
                value: result.featureSchemaVersion,
              ),
              _MetadataRow(label: 'Policy', value: result.policyVersion),
              _MetadataRow(label: 'API schema', value: result.schemaVersion),
            ],
          ),
        ),
      ],
    );
  }
}

class _RiskConfidenceSummary extends StatelessWidget {
  const _RiskConfidenceSummary({required this.risk, required this.confidence});

  final RiskAssessment? risk;
  final ConfidenceAssessment? confidence;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final riskCard = _RiskSummaryCard(risk: risk);
        final confidenceCard = _ConfidenceSummaryCard(confidence: confidence);
        if (constraints.maxWidth < 640) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [riskCard, const SizedBox(height: 12), confidenceCard],
          );
        }
        return IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Expanded(child: riskCard),
              const SizedBox(width: 12),
              Expanded(child: confidenceCard),
            ],
          ),
        );
      },
    );
  }
}

class _RiskSummaryCard extends StatelessWidget {
  const _RiskSummaryCard({required this.risk});

  final RiskAssessment? risk;

  @override
  Widget build(BuildContext context) {
    final level = risk?.level;
    final label = level?.label ?? 'No risk result';
    return Semantics(
      label: 'Risk level: $label',
      child: _SectionCard(
        key: const Key('risk-summary'),
        borderColor: _riskColor(level),
        icon: _riskIcon(level),
        iconColor: _riskColor(level),
        title: label,
        child: Text(
          _riskExplanation(level),
          style: const TextStyle(color: AppColors.mutedText),
        ),
      ),
    );
  }
}

class _ConfidenceSummaryCard extends StatelessWidget {
  const _ConfidenceSummaryCard({required this.confidence});

  final ConfidenceAssessment? confidence;

  @override
  Widget build(BuildContext context) {
    final label = confidence?.level.label ?? 'Unavailable';
    return Semantics(
      label: 'Confidence level: $label',
      child: _SectionCard(
        key: const Key('confidence-summary'),
        borderColor: AppColors.blue,
        icon: Icons.tune,
        iconColor: AppColors.blue,
        title: 'Confidence: $label',
        child: Text(
          confidence?.rationale ?? 'No confidence assessment was returned.',
          style: const TextStyle(color: AppColors.mutedText),
        ),
      ),
    );
  }
}

class _LowRiskNotice extends StatelessWidget {
  const _LowRiskNotice();

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Low Risk is not a safety guarantee',
      child: Container(
        key: const Key('low-risk-not-safe'),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppColors.green.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.green),
        ),
        child: const Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.shield_outlined, color: AppColors.green),
            SizedBox(width: 12),
            Expanded(
              child: Text(
                'Low Risk means the app found fewer warning signs. It is not a '
                'safety guarantee because important checks did not run.',
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnalysisScopeNotice extends StatelessWidget {
  const _AnalysisScopeNotice({required this.result});

  final AnalysisResult result;

  @override
  Widget build(BuildContext context) {
    final resultState = result.preliminary ? 'Preliminary' : 'Final';
    final isMessage =
        result.inputType == InputType.email ||
        result.inputType == InputType.sms;
    final title = isMessage
        ? '$resultState submitted-message result'
        : '$resultState passive result';
    final scope = isMessage
        ? 'The app checked the submitted text, provided details, and extracted '
              'links. It did not verify the sender or where the message came from.'
        : 'The server inspected URL text only. DNS, redirects, certificates, '
              'reputation, and page content were not checked.';
    return Container(
      key: const Key('analysis-scope'),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.blue.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.blue.withValues(alpha: 0.7)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.manage_search, color: AppColors.blue),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  key: const Key('result-finality'),
                  style: const TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                Text(scope, style: TextStyle(color: AppColors.mutedText)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

Color _riskColor(RiskLevel? level) => switch (level) {
  RiskLevel.lowRisk => AppColors.green,
  RiskLevel.caution => AppColors.caution,
  RiskLevel.highRisk => AppColors.highRisk,
  null => AppColors.mutedText,
};

IconData _riskIcon(RiskLevel? level) => switch (level) {
  RiskLevel.lowRisk => Icons.shield_outlined,
  RiskLevel.caution => Icons.warning_amber_rounded,
  RiskLevel.highRisk => Icons.report_gmailerrorred,
  null => Icons.help_outline,
};

String _riskExplanation(RiskLevel? level) => switch (level) {
  RiskLevel.lowRisk =>
    'Fewer warning signs were found. Checks that did not run still matter.',
  RiskLevel.caution => 'Pause before acting. Check the request another way.',
  RiskLevel.highRisk =>
    'Strong warning signs were found. Do not follow the request. Check it '
        'using contact information you already trust.',
  null => 'The analysis did not produce a risk classification.',
};

String _stageLabel(AnalysisStage stage) => switch (stage) {
  AnalysisStage.validation => 'Validation',
  AnalysisStage.developmentFixture => 'Development fixture',
  AnalysisStage.passiveAnalysis => 'Passive URL analysis',
  AnalysisStage.qrValidation => 'QR validation',
  AnalysisStage.qrDecoding => 'QR decoding',
  AnalysisStage.contentClassification => 'Content classification',
  AnalysisStage.messageAnalysis => 'Message analysis',
  AnalysisStage.aggregation => 'Evidence aggregation',
  AnalysisStage.result => 'Result assembly',
};

String _statusLabel(AnalysisStatus status) => switch (status) {
  AnalysisStatus.created => 'Created',
  AnalysisStatus.queued => 'Queued',
  AnalysisStatus.processing => 'Processing',
  AnalysisStatus.partial => 'Partial',
  AnalysisStatus.complete => 'Complete',
  AnalysisStatus.failed => 'Failed',
  AnalysisStatus.cancelled => 'Cancelled',
  AnalysisStatus.expired => 'Expired',
  AnalysisStatus.insufficientEvidence => 'Insufficient evidence',
};

class _SectionCard extends StatelessWidget {
  const _SectionCard({
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.child,
    this.borderColor,
    super.key,
  });

  final IconData icon;
  final Color iconColor;
  final String title;
  final Widget child;
  final Color? borderColor;

  @override
  Widget build(BuildContext context) {
    return Card(
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(
          color: borderColor ?? const Color(0xFF2B2B35),
          width: 1.5,
        ),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: iconColor),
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
            const SizedBox(height: 16),
            child,
          ],
        ),
      ),
    );
  }
}

class _EvidenceList extends StatelessWidget {
  const _EvidenceList({required this.items, required this.emptyMessage});

  final List<Evidence> items;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return Text(
        emptyMessage,
        style: const TextStyle(color: AppColors.mutedText),
      );
    }
    return Column(
      children: items
          .map((evidence) => _EvidenceCard(evidence: evidence))
          .toList(growable: false),
    );
  }
}

class _EvidenceCard extends StatelessWidget {
  const _EvidenceCard({required this.evidence});

  final Evidence evidence;

  @override
  Widget build(BuildContext context) {
    return Container(
      key: Key('evidence-${evidence.evidenceId}'),
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.raisedSurface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.subtleBorder),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            evidence.title,
            style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
          ),
          const SizedBox(height: 6),
          Text(
            evidence.explanation,
            style: const TextStyle(color: AppColors.mutedText),
          ),
          if (evidence.observedValue != null) ...[
            const SizedBox(height: 10),
            const Text(
              'Observed',
              style: TextStyle(
                color: AppColors.mutedText,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 3),
            SelectableText(
              evidence.observedValue!,
              style: const TextStyle(fontFamily: 'monospace'),
            ),
          ],
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              _EvidenceTag(
                label: 'Importance: ${_importanceLabel(evidence.importance)}',
                color: _importanceColor(evidence.importance),
              ),
              _EvidenceTag(
                label: 'Reliability: ${evidence.reliability.label}',
                color: AppColors.blue,
              ),
              _EvidenceTag(
                label: _categoryLabel(evidence.category),
                color: AppColors.pink,
              ),
              _EvidenceTag(
                label: 'Learn: ${_conceptLabel(evidence.educationalConcept)}',
                color: AppColors.green,
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _EvidenceTag extends StatelessWidget {
  const _EvidenceTag({required this.label, required this.color});

  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: color.withValues(alpha: 0.7)),
      ),
      child: Text(label, style: const TextStyle(fontSize: 12)),
    );
  }
}

Color _importanceColor(EvidenceImportance importance) => switch (importance) {
  EvidenceImportance.informational => AppColors.blue,
  EvidenceImportance.low => AppColors.green,
  EvidenceImportance.medium => AppColors.caution,
  EvidenceImportance.high => AppColors.highRisk,
  EvidenceImportance.critical => AppColors.highRisk,
};

String _importanceLabel(EvidenceImportance importance) => switch (importance) {
  EvidenceImportance.informational => 'Informational',
  EvidenceImportance.low => 'Low',
  EvidenceImportance.medium => 'Medium',
  EvidenceImportance.high => 'High',
  EvidenceImportance.critical => 'Critical',
};

String _categoryLabel(EvidenceCategory category) => switch (category) {
  EvidenceCategory.developmentFixture => 'Development fixture',
  EvidenceCategory.urlStructure => 'URL structure',
  EvidenceCategory.domain => 'Domain',
  EvidenceCategory.socialEngineering => 'Social engineering',
  EvidenceCategory.messageContent => 'Message content',
  EvidenceCategory.requestedAction => 'Requested action',
  EvidenceCategory.urlFinding => 'URL finding',
  EvidenceCategory.visibleText => 'Visible text',
  EvidenceCategory.qrContent => 'QR content',
  EvidenceCategory.userContext => 'User context',
};

String _conceptLabel(EducationalConcept concept) => switch (concept) {
  EducationalConcept.urlStructure => 'URL structure',
  EducationalConcept.suspiciousDomains => 'Suspicious domains',
  EducationalConcept.urgencyAndSocialEngineering =>
    'Urgency and social engineering',
  EducationalConcept.credentialRequests => 'Credential requests',
  EducationalConcept.qrCodeRisks => 'QR-code risks',
  EducationalConcept.safeVerification => 'Safe verification',
  EducationalConcept.developmentLimitations => 'Development limitations',
};

class _BulletList extends StatelessWidget {
  const _BulletList({required this.intro, required this.items});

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

class _MetadataRow extends StatelessWidget {
  const _MetadataRow({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 132,
            child: Text(
              label,
              style: const TextStyle(color: AppColors.mutedText),
            ),
          ),
          Expanded(child: Text(value)),
        ],
      ),
    );
  }
}
