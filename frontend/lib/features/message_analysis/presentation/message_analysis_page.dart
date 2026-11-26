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
import '../application/message_analysis_controller.dart';
import '../data/message_analysis_api.dart';
import '../domain/message_models.dart';

class MessageAnalysisPage extends StatefulWidget {
  const MessageAnalysisPage({
    required this.gateway,
    this.educationGateway,
    this.accountController,
    this.initialMessageType = MessageType.email,
    this.onUnsentInputChanged,
    super.key,
  });

  final MessageAnalysisGateway gateway;
  final EducationGateway? educationGateway;
  final AccountController? accountController;
  final MessageType initialMessageType;
  final ValueChanged<bool>? onUnsentInputChanged;

  @override
  State<MessageAnalysisPage> createState() => _MessageAnalysisPageState();
}

class _MessageAnalysisPageState extends State<MessageAnalysisPage> {
  final _formKey = GlobalKey<FormState>();
  final _resultsKey = GlobalKey();
  final _bodyController = TextEditingController();
  final _senderController = TextEditingController();
  final _subjectController = TextEditingController();
  final _organizationController = TextEditingController();
  late final MessageAnalysisController _controller;
  late MessageType _messageType;
  bool? _expected;
  SenderRecognition? _senderRecognition;
  bool _lastReportedUnsent = false;
  MessageSubmission? _submittedForComparison;

  @override
  void initState() {
    super.initState();
    _messageType = widget.initialMessageType;
    _controller = MessageAnalysisController(widget.gateway)
      ..addListener(_onChanged);
    for (final controller in _privateControllers) {
      controller.addListener(_reportUnsentInput);
    }
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_onChanged)
      ..dispose();
    for (final controller in _privateControllers) {
      controller.removeListener(_reportUnsentInput);
      controller.dispose();
    }
    super.dispose();
  }

  void _onChanged() {
    if (mounted) {
      setState(() {});
    }
  }

  List<TextEditingController> get _privateControllers => [
    _bodyController,
    _senderController,
    _subjectController,
    _organizationController,
  ];

  void _reportUnsentInput() {
    final hasUnsent =
        _privateControllers.any(
          (controller) => controller.text.trim().isNotEmpty,
        ) ||
        _expected != null ||
        _senderRecognition != null;
    if (hasUnsent == _lastReportedUnsent) return;
    _lastReportedUnsent = hasUnsent;
    widget.onUnsentInputChanged?.call(hasUnsent);
  }

  String? _optional(TextEditingController controller) {
    final value = controller.text.trim();
    return value.isEmpty ? null : value;
  }

  UserContextInput? _context() {
    if (_expected == null && _senderRecognition == null) {
      return null;
    }
    return UserContextInput(
      expected: _expected,
      senderRecognition: _senderRecognition,
    );
  }

  Future<void> _submit() async {
    if (!(_formKey.currentState?.validate() ?? false)) {
      return;
    }
    FocusManager.instance.primaryFocus?.unfocus();
    final submission = MessageSubmission(
      messageType: _messageType,
      body: _bodyController.text.trim(),
      displayedSender: _optional(_senderController),
      subject: _messageType == MessageType.email
          ? _optional(_subjectController)
          : null,
      claimedOrganization: _optional(_organizationController),
      userContext: _context(),
    );
    _submittedForComparison = null;
    final succeeded = await _controller.analyze(submission);
    if (!mounted) return;
    if (succeeded) {
      setState(() => _submittedForComparison = submission);
      _clearPrivateInputs();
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

  void _clearPrivateInputs() {
    _bodyController.clear();
    _senderController.clear();
    _subjectController.clear();
    _organizationController.clear();
    _expected = null;
    _senderRecognition = null;
    _reportUnsentInput();
  }

  @override
  Widget build(BuildContext context) {
    final loading = _controller.state == MessageAnalysisViewState.loading;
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
                'Check an email or text message',
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 8),
              const Text(
                'Paste the email or text message you want to check.',
                style: TextStyle(color: AppColors.mutedText, fontSize: 16),
              ),
              const SizedBox(height: 20),
              Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    SegmentedButton<MessageType>(
                      key: const Key('message-type-selector'),
                      segments: const [
                        ButtonSegment(
                          value: MessageType.email,
                          icon: Icon(Icons.email_outlined),
                          label: Text('Email'),
                        ),
                        ButtonSegment(
                          value: MessageType.sms,
                          icon: Icon(Icons.sms_outlined),
                          label: Text('SMS'),
                        ),
                      ],
                      selected: {_messageType},
                      onSelectionChanged: loading
                          ? null
                          : (selection) => setState(() {
                              _messageType = selection.single;
                              if (_messageType == MessageType.sms) {
                                _subjectController.clear();
                              }
                            }),
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      key: const Key('message-body-field'),
                      controller: _bodyController,
                      enabled: !loading,
                      minLines: 6,
                      maxLines: 12,
                      maxLength: 20000,
                      decoration: const InputDecoration(
                        labelText: 'Message text',
                        alignLabelWithHint: true,
                        helperText:
                            'This form clears the message once the result is ready.',
                      ),
                      validator: (value) => (value?.trim().isEmpty ?? true)
                          ? 'Paste an email or SMS message to analyze.'
                          : null,
                    ),
                    ExpansionTile(
                      key: const Key('message-metadata-section'),
                      tilePadding: EdgeInsets.zero,
                      title: const Text('Optional message details'),
                      subtitle: const Text(
                        'Add sender details if you have them.',
                      ),
                      children: [
                        TextField(
                          key: const Key('message-sender-field'),
                          controller: _senderController,
                          enabled: !loading,
                          maxLength: 320,
                          decoration: const InputDecoration(
                            labelText: 'Displayed sender',
                          ),
                        ),
                        if (_messageType == MessageType.email)
                          TextField(
                            key: const Key('message-subject-field'),
                            controller: _subjectController,
                            enabled: !loading,
                            maxLength: 300,
                            decoration: const InputDecoration(
                              labelText: 'Subject',
                            ),
                          ),
                        TextField(
                          key: const Key('message-organization-field'),
                          controller: _organizationController,
                          enabled: !loading,
                          maxLength: 280,
                          decoration: const InputDecoration(
                            labelText: 'Claimed organization',
                          ),
                        ),
                      ],
                    ),
                    ExpansionTile(
                      key: const Key('message-context-section'),
                      tilePadding: EdgeInsets.zero,
                      title: const Text('Optional context'),
                      subtitle: const Text('Were you expecting this message?'),
                      children: [
                        DropdownButtonFormField<SenderRecognition?>(
                          key: const Key('message-sender-recognition-field'),
                          initialValue: _senderRecognition,
                          decoration: const InputDecoration(
                            labelText: 'Do you recognize the sender?',
                            helperText:
                                'This is your context. It cannot lower the risk result.',
                          ),
                          items: const [
                            DropdownMenuItem(
                              value: null,
                              child: Text('Not specified'),
                            ),
                            DropdownMenuItem(
                              value: SenderRecognition.recognized,
                              child: Text('Recognized'),
                            ),
                            DropdownMenuItem(
                              value: SenderRecognition.unknown,
                              child: Text('Unknown'),
                            ),
                            DropdownMenuItem(
                              value: SenderRecognition.unsure,
                              child: Text('Unsure'),
                            ),
                          ],
                          onChanged: loading
                              ? null
                              : (value) => setState(() {
                                  _senderRecognition = value;
                                  _reportUnsentInput();
                                }),
                        ),
                        const SizedBox(height: 12),
                        DropdownButtonFormField<bool?>(
                          key: const Key('message-expected-field'),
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
                          onChanged: loading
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
                      key: const Key('analyze-message-button'),
                      onPressed: loading ? null : _submit,
                      icon: const Icon(Icons.manage_search),
                      label: const Text('Analyze message'),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),
              if (loading)
                const AnalysisLoadingCard(
                  message: 'Checking message patterns and extracted links…',
                )
              else if (_controller.state == MessageAnalysisViewState.failure)
                AnalysisErrorCard(message: _controller.errorMessage!)
              else if (_controller.state == MessageAnalysisViewState.success)
                MessageAnalysisResults(
                  key: _resultsKey,
                  result: _controller.result!,
                  messageSubmission: _submittedForComparison,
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

class MessageAnalysisResults extends StatelessWidget {
  const MessageAnalysisResults({
    required this.result,
    this.educationGateway,
    this.accountController,
    this.messageSubmission,
    super.key,
  });

  final MessageAnalysisResult result;
  final MessageSubmission? messageSubmission;
  final EducationGateway? educationGateway;
  final AccountController? accountController;

  @override
  Widget build(BuildContext context) {
    final gateway = educationGateway;
    return Column(
      key: const Key('message-analysis-results'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (gateway is ResultExperienceGateway)
          ResultExperienceView(
            detector: DetectorResultViewData.fromMessage(result),
            resultGateway: gateway as ResultExperienceGateway,
            educationGateway: gateway as EducationGateway,
            accountController: accountController,
            originalText: messageSubmission?.body,
            messageSubmission: messageSubmission,
          )
        else if (gateway != null)
          EducationExperience(
            analysisId: result.analysis.analysisId,
            gateway: gateway,
            accountController: accountController,
            analysisResult: result.analysis,
            evidenceSupplement: _MessageEvidenceSupplement(result: result),
            onReady: () => Scrollable.ensureVisible(
              context,
              duration: MediaQuery.disableAnimationsOf(context)
                  ? Duration.zero
                  : const Duration(milliseconds: 280),
              curve: Curves.easeOutCubic,
              alignment: 0,
            ),
          )
        else ...[
          AnalysisResults(result: result.analysis),
          const SizedBox(height: 16),
          _MessageEvidenceSupplement(result: result),
        ],
      ],
    );
  }
}

class _MessageEvidenceSupplement extends StatelessWidget {
  const _MessageEvidenceSupplement({required this.result});

  final MessageAnalysisResult result;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _MessageCard(
          icon: Icons.task_alt,
          color: AppColors.pink,
          title: 'Requested actions',
          child: result.requestedActions.isEmpty
              ? const Text('The app did not find a clear requested action.')
              : Column(
                  children: result.requestedActions
                      .map(
                        (action) => ListTile(
                          contentPadding: EdgeInsets.zero,
                          leading: const Icon(Icons.arrow_forward),
                          title: Text(action.summary),
                          subtitle: Text(
                            'Supported by ${action.supportingEvidenceIds.join(', ')}',
                          ),
                        ),
                      )
                      .toList(growable: false),
                ),
        ),
        const SizedBox(height: 16),
        _MessageCard(
          icon: Icons.link,
          color: AppColors.blue,
          title: 'Extracted link results',
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '${result.urlProcessing.detectedCount} detected • '
                '${result.urlProcessing.analyzedCount} analyzed • '
                '${result.urlProcessing.failedCount} failed • '
                '${result.urlProcessing.skippedCount} skipped',
              ),
              if (result.urlAnalyses.isEmpty) ...[
                const SizedBox(height: 8),
                const Text(
                  'The app did not find a clear web link.',
                  style: TextStyle(color: AppColors.mutedText),
                ),
              ],
              for (var index = 0; index < result.urlAnalyses.length; index++)
                _MessageUrlTile(index: index, item: result.urlAnalyses[index]),
            ],
          ),
        ),
        if (result.contextualCaution != null) ...[
          const SizedBox(height: 16),
          _MessageCard(
            icon: Icons.person_outline,
            color: AppColors.caution,
            title: 'User-provided contextual caution',
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(result.contextualCaution!.summary),
                const SizedBox(height: 8),
                const Text(
                  'Your context did not lower the risk result or change the checks.',
                  key: Key('context-risk-separation'),
                ),
                for (final step in result.contextualCaution!.verificationSteps)
                  Padding(
                    padding: const EdgeInsets.only(top: 8),
                    child: Text('• $step'),
                  ),
              ],
            ),
          ),
        ],
      ],
    );
  }
}

class _MessageUrlTile extends StatelessWidget {
  const _MessageUrlTile({required this.index, required this.item});

  final int index;
  final MessageUrlAnalysis item;

  @override
  Widget build(BuildContext context) {
    final analysis = item.analysis;
    return ExpansionTile(
      key: Key('message-url-result-$index'),
      tilePadding: EdgeInsets.zero,
      title: Text('Link ${index + 1}'),
      subtitle: Text(
        analysis == null
            ? item.failure!.summary
            : '${analysis.risk?.level.label ?? 'No risk result'} • '
                  'Confidence: ${analysis.confidence?.level.label ?? 'Unavailable'}',
      ),
      children: [
        if (analysis != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: AnalysisResults(result: analysis),
          ),
      ],
    );
  }
}

class _MessageCard extends StatelessWidget {
  const _MessageCard({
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
