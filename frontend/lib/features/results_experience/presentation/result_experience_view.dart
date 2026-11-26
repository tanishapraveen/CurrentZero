import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/theme/app_theme.dart';
import '../../accounts/application/account_controller.dart';
import '../../education/data/education_api.dart';
import '../../education/data/investigator_v2_api.dart';
import '../../education/domain/education_models.dart';
import '../../education/presentation/investigator_v2_panel.dart';
import '../../message_analysis/domain/message_models.dart';
import '../../url_analysis/domain/analysis_models.dart';
import '../application/result_experience_controller.dart';
import '../data/result_experience_api.dart';
import '../domain/result_discovery.dart';
import '../domain/result_experience_models.dart';
import '../domain/result_plain_language.dart';
import 'result_discovery_widgets.dart';
import 'result_input_comparison.dart';

class ResultExperienceView extends StatefulWidget {
  const ResultExperienceView({
    required this.detector,
    required this.resultGateway,
    required this.educationGateway,
    this.accountController,
    this.originalText,
    this.uploadedFilename,
    this.qrWebsiteAddress,
    this.messageSubmission,
    this.investigatorV2Enabled = const bool.fromEnvironment(
      'ENABLE_INVESTIGATOR_V2',
      defaultValue: false,
    ),
    super.key,
  });

  final DetectorResultViewData detector;
  final ResultExperienceGateway resultGateway;
  final EducationGateway educationGateway;
  final AccountController? accountController;
  final String? originalText;
  final String? uploadedFilename;
  final String? qrWebsiteAddress;
  final MessageSubmission? messageSubmission;
  final bool investigatorV2Enabled;

  @override
  State<ResultExperienceView> createState() => _ResultExperienceViewState();
}

class _ResultExperienceViewState extends State<ResultExperienceView> {
  late ResultExperienceController _controller;
  String? _selectedAnswerId;
  String? _explore;
  bool _investigatorOpened = false;

  @override
  void initState() {
    super.initState();
    _createController();
    _scheduleLoad();
  }

  @override
  void didUpdateWidget(covariant ResultExperienceView oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.detector.analysisId == widget.detector.analysisId &&
        identical(oldWidget.resultGateway, widget.resultGateway) &&
        identical(oldWidget.educationGateway, widget.educationGateway)) {
      return;
    }
    _controller
      ..removeListener(_changed)
      ..dispose();
    _selectedAnswerId = null;
    _explore = null;
    _investigatorOpened = false;
    _createController();
    _scheduleLoad();
  }

  void _createController() {
    _controller = ResultExperienceController(
      resultGateway: widget.resultGateway,
      educationGateway: widget.educationGateway,
      analysisId: widget.detector.analysisId,
    )..addListener(_changed);
  }

  void _scheduleLoad() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && _controller.compositionState == ResultLayerState.idle) {
        _controller.load();
      }
    });
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  Future<void> _answer(String answerId) async {
    await _controller.answer(answerId);
    if (_controller.answerState == ResultAnswerState.answered &&
        !_controller.isPractice) {
      await widget.accountController?.refresh();
    }
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_changed)
      ..dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final experience = _controller.experience;
    final detector = widget.detector;
    return Theme(
      data: Theme.of(context).copyWith(
        chipTheme: ResultPalette.chips(),
        textTheme: Theme.of(context).textTheme.apply(fontFamily: 'Roboto'),
        colorScheme: Theme.of(context).colorScheme.copyWith(
          primary: ResultPalette.blue,
          onPrimary: ResultPalette.ink,
          surface: ResultPalette.surface,
        ),
        cardTheme: CardThemeData(
          color: ResultPalette.surface,
          margin: EdgeInsets.zero,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
          ),
        ),
      ),
      child: FocusTraversalGroup(
        policy: OrderedTraversalPolicy(),
        child: Column(
          key: const Key('result-experience'),
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            _ResultHeading(
              detector: detector,
              accountController: widget.accountController,
            ),
            const SizedBox(height: 16),
            DiscoveryPanel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _RiskConfidenceSummary(
                    risk: detector.risk,
                    confidence: detector.confidence,
                  ),
                  const SizedBox(height: 18),
                  _PrimaryReasonCard(detector: detector),
                  const SizedBox(height: 18),
                  _ImmediateSafeActionCard(
                    action: plainAction(
                      experience?.immediateSafeAction.summary ??
                          detector.recommendedAction.summary,
                    ),
                    steps:
                        (experience?.nextSteps.map((e) => e.text).toList() ??
                                detector.recommendedAction.steps)
                            .map(plainAction)
                            .toList(),
                  ),
                ],
              ),
            ),
            if (detector.preliminary ||
                detector.status == AnalysisStatus.partial) ...[
              const SizedBox(height: 12),
              const AppStateCard(
                key: Key('partial-result-notice'),
                title: 'Partial result',
                message:
                    'Some checks did not complete. Available evidence and uncertainty '
                    'are shown below.',
                tone: AppStateTone.caution,
              ),
            ],
            const SizedBox(height: 20),
            ResultClueScene(
              detector: detector,
              originalText: widget.originalText,
              uploadedFilename: widget.uploadedFilename,
            ),
            const SizedBox(height: 20),
            _exploreSections(experience),
            const SizedBox(height: 16),
            _todayYouLearned(),
            const SizedBox(height: 20),
            ResultLessonCard(detector: detector),
            const SizedBox(height: 16),
            _OrderedSection(
              order: 11,
              child: _ResultExpandableSection(
                key: const Key('result-evidence-details'),
                title: 'Evidence Details',
                icon: Icons.fact_check_outlined,
                color: AppColors.yellow,
                child: Column(
                  children: [
                    _EvidenceDetails(detector: detector),
                    if (experience != null)
                      for (final finding in experience.teachingCards) ...[
                        const Divider(height: 24),
                        _TeachingCard(finding: finding),
                      ],
                  ],
                ),
              ),
            ),
            if (detector.unavailableChecks.isNotEmpty) ...[
              const SizedBox(height: 16),
              _OrderedSection(
                order: 12,
                child: _ResultExpandableSection(
                  key: const Key('result-unavailable-checks'),
                  title: 'Unavailable Checks',
                  icon: Icons.visibility_off_outlined,
                  color: AppColors.yellow,
                  child: _UnavailableChecks(items: detector.unavailableChecks),
                ),
              ),
            ],
            const SizedBox(height: 16),
            _OrderedSection(
              order: 15,
              child: _TechnicalDetails(
                detector: detector,
                experience: experience,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _exploreSections(ResultExperience? experience) {
    final choices = <(String, String, IconData)>[
      if (experience != null) ('story', 'How it works', Icons.movie_outlined),
      if (widget.detector.risk != null &&
          (widget.detector.inputType != InputType.qr ||
              widget.qrWebsiteAddress != null))
        ('change', 'Try a change', Icons.tune),
      (
        'compare',
        widget.detector.risk == RiskLevel.lowRisk ||
                widget.detector.risk == null
            ? 'Another example'
            : 'Safer example',
        Icons.compare_arrows,
      ),
      ('ask', 'Ask a question', Icons.chat_bubble_outline),
      ('quiz', 'Quick check', Icons.quiz_outlined),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Text(
          'Curious? Take it apart.',
          style: TextStyle(fontSize: 23, fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 8,
          runSpacing: 10,
          children: [
            for (final (id, label, icon) in choices)
              FilterChip(
                key: Key('result-explore-$id'),
                avatar: Icon(icon, size: 19, color: ResultPalette.ink),
                selected: _explore == id,
                backgroundColor: ResultPalette.paper,
                selectedColor: ResultPalette.yellow,
                padding: const EdgeInsets.symmetric(
                  horizontal: 14,
                  vertical: 14,
                ),
                label: Text(
                  label,
                  style: const TextStyle(
                    color: ResultPalette.ink,
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                onSelected: (selected) => setState(() {
                  _explore = selected ? id : null;
                  if (selected && id == 'ask') _investigatorOpened = true;
                }),
              ),
          ],
        ),
        if (_explore != null) ...[
          const SizedBox(height: 16),
          if (_explore == 'story' && experience != null)
            ..._educationalSections(experience),
          if (_explore == 'change')
            ResultInputComparison(
              key: ValueKey(widget.detector.analysisId),
              original: widget.detector,
              originalText: widget.originalText,
              qrWebsiteAddress: widget.qrWebsiteAddress,
              messageSubmission: widget.messageSubmission,
            ),
          if (_explore == 'compare')
            _SaferExampleSection(
              example: experience?.saferExample,
              primaryReason:
                  experience?.primaryExplanation.title ??
                  'Compare the request, not just the wording.',
              risk: widget.detector.risk,
              inputType: widget.detector.inputType,
            ),
          if (_explore == 'quiz') _knowledgeCheck(),
        ],
        // Keep a visited Investigator mounted while exploring other sections.
        // Hidden content is neither focusable nor exposed to accessibility.
        Visibility(
          key: const Key('retained-investigator'),
          visible:
              _explore == 'ask' ||
              _controller.compositionState == ResultLayerState.failure,
          maintainState: true,
          child:
              _investigatorOpened ||
                  _controller.compositionState == ResultLayerState.failure
              ? _investigator()
              : const SizedBox.shrink(),
        ),
      ],
    );
  }

  Widget _investigator() {
    if (widget.detector.status == AnalysisStatus.insufficientEvidence) {
      return _InsufficientEvidenceInvestigatorState(
        inputType: widget.detector.inputType,
      );
    }
    final experience = _controller.experience;
    final gateway = widget.educationGateway;
    if (widget.investigatorV2Enabled &&
        experience != null &&
        gateway is InvestigatorV2Gateway) {
      return InvestigatorV2Panel(
        analysisId: widget.detector.analysisId,
        gateway: gateway as InvestigatorV2Gateway,
        staticFallbackExplanation: experience.primaryExplanation.explanation,
      );
    }
    return switch (_controller.compositionState) {
      ResultLayerState.ready => _InvestigatorSummary(
        experience: _controller.experience!,
      ),
      ResultLayerState.failure => AppStateCard(
        key: const Key('result-investigator-error'),
        title: 'Cyber Investigator is temporarily unavailable',
        message: _controller.compositionError!,
        tone: AppStateTone.caution,
        action: OutlinedButton.icon(
          key: const Key('retry-result-investigator'),
          onPressed: _controller.loadComposition,
          icon: const Icon(Icons.refresh),
          label: const Text('Retry explanation'),
        ),
      ),
      ResultLayerState.idle ||
      ResultLayerState.loading => const _InvestigatorLoading(),
    };
  }

  List<Widget> _educationalSections(ResultExperience experience) {
    return [
      _OrderedSection(
        order: 8,
        child: _AttackAnatomySection(
          anatomy: experience.attackAnatomy,
          inputType: experience.inputType,
        ),
      ),
    ];
  }

  Widget _knowledgeCheck() {
    return switch (_controller.knowledgeState) {
      ResultLayerState.ready => _KnowledgeCheckView(
        check: _controller.knowledgeCheck!,
        qrRecap:
            widget.detector.inputType == InputType.qr &&
            _controller.knowledgeCheck!.evidenceIds.contains(
              'qr_content_classified',
            ),
        taughtClues: discoveryEvidence(widget.detector)
            .where(
              (e) => _controller.knowledgeCheck!.evidenceIds.contains(
                e.evidenceId,
              ),
            )
            .toList(),
        selectedAnswerId: _selectedAnswerId,
        answerState: _controller.answerState,
        answerResult: _controller.answerResult,
        answerError: _controller.answerError,
        isPractice: _controller.isPractice,
        onTryAgain: () {
          _selectedAnswerId = null;
          _controller.startPractice();
        },
        onSelected: (answerId) {
          if (_controller.answerState != ResultAnswerState.answered) {
            setState(() => _selectedAnswerId = answerId);
          }
        },
        onSubmit: _selectedAnswerId == null
            ? null
            : () => _answer(_selectedAnswerId!),
      ),
      ResultLayerState.failure => AppStateCard(
        key: const Key('result-knowledge-error'),
        title: 'Knowledge Check unavailable',
        message: _controller.knowledgeError!,
        tone: AppStateTone.caution,
        action: OutlinedButton(
          onPressed: _controller.retryKnowledgeCheck,
          child: const Text('Retry Knowledge Check'),
        ),
      ),
      ResultLayerState.idle || ResultLayerState.loading => const AppStateCard(
        key: Key('result-knowledge-loading'),
        title: 'Preparing Knowledge Check',
        message: 'Preparing a question about something you can learn here.',
        tone: AppStateTone.information,
      ),
    };
  }

  Widget _todayYouLearned() {
    return switch (_controller.summaryState) {
      ResultLayerState.ready => _TodayYouLearnedView(
        summary: _controller.todayYouLearned!,
        detector: widget.detector,
      ),
      ResultLayerState.failure => AppStateCard(
        key: const Key('result-today-error'),
        title: 'Learning summary unavailable',
        message: _controller.summaryError!,
        tone: AppStateTone.caution,
        action: OutlinedButton(
          onPressed: _controller.retryTodayYouLearned,
          child: const Text('Retry summary'),
        ),
      ),
      ResultLayerState.idle || ResultLayerState.loading => const AppStateCard(
        key: Key('result-today-loading'),
        title: 'Preparing your learning summary',
        message: 'Collecting the most useful concepts from this result.',
        tone: AppStateTone.information,
      ),
    };
  }
}

class _InsufficientEvidenceInvestigatorState extends StatelessWidget {
  const _InsufficientEvidenceInvestigatorState({required this.inputType});

  final InputType inputType;

  @override
  Widget build(BuildContext context) {
    final isScreenshot = inputType == InputType.screenshot;
    return AppPanel(
      key: const Key('investigator-insufficient-evidence'),
      accent: AppColors.yellow,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Semantics(
            header: true,
            child: Text(
              'Not enough evidence for detailed questions',
              style: Theme.of(
                context,
              ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
            ),
          ),
          const SizedBox(height: 8),
          const Text(
            'The detector did not receive enough reliable evidence to prepare '
            'grounded Investigator answers. This does not mean the item is safe.',
          ),
          if (isScreenshot) ...[
            const SizedBox(height: 12),
            const Text(
              'If another copy is available, these details may help:',
              style: TextStyle(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 6),
            const Text('• Upload a clearer image.'),
            const Text('• Include more of the message when practical.'),
            const Text('• Make sure visible links and text are readable.'),
          ],
          const SizedBox(height: 12),
          const Text(
            'Some cases cannot be resolved from the submitted item alone. Keep '
            'using the detector result and verify the source through a route you '
            'already trust.',
            style: TextStyle(color: AppColors.mutedText),
          ),
        ],
      ),
    );
  }
}

class _OrderedSection extends StatelessWidget {
  const _OrderedSection({required this.order, required this.child});

  final double order;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return FocusTraversalOrder(order: NumericFocusOrder(order), child: child);
  }
}

class _ResultHeading extends StatelessWidget {
  const _ResultHeading({
    required this.detector,
    required this.accountController,
  });

  final DetectorResultViewData detector;
  final AccountController? accountController;

  @override
  Widget build(BuildContext context) {
    final title = Semantics(
      header: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Analysis result',
            key: const Key('result-page-heading'),
            style: Theme.of(
              context,
            ).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w900),
          ),
        ],
      ),
    );
    final save = accountController == null
        ? null
        : _SaveResultAction(
            analysisId: detector.analysisId,
            controller: accountController!,
          );
    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth < 520 || save == null) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              title,
              if (save != null) ...[const SizedBox(height: 12), save],
            ],
          );
        }
        return Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(child: title),
            const SizedBox(width: 16),
            save,
          ],
        );
      },
    );
  }
}

class _SaveResultAction extends StatefulWidget {
  const _SaveResultAction({required this.analysisId, required this.controller});

  final String analysisId;
  final AccountController controller;

  @override
  State<_SaveResultAction> createState() => _SaveResultActionState();
}

class _SaveResultActionState extends State<_SaveResultAction> {
  bool _saved = false;

  @override
  void initState() {
    super.initState();
    widget.controller.addListener(_changed);
  }

  @override
  void dispose() {
    widget.controller.removeListener(_changed);
    super.dispose();
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  Future<void> _save() async {
    final saved = await widget.controller.saveAnalysis(widget.analysisId);
    if (saved && mounted) setState(() => _saved = true);
  }

  @override
  Widget build(BuildContext context) {
    if (!widget.controller.signedIn) return const SizedBox.shrink();
    return OutlinedButton.icon(
      key: const Key('result-save-analysis'),
      onPressed: _saved || widget.controller.busy ? null : _save,
      icon: Icon(_saved ? Icons.bookmark_added : Icons.bookmark_add_outlined),
      label: Text(_saved ? 'Saved' : 'Save result'),
    );
  }
}

class _InvestigatorLoading extends StatelessWidget {
  const _InvestigatorLoading();

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.disableAnimationsOf(context);
    return Semantics(
      liveRegion: true,
      label: 'Cyber Investigator is preparing a concise explanation.',
      child: _ResultSection(
        key: const Key('result-investigator-loading'),
        title: 'Cyber Investigator',
        icon: Icons.auto_awesome_outlined,
        color: AppColors.pink,
        child: Row(
          children: [
            if (reducedMotion)
              const Icon(Icons.hourglass_top, color: AppColors.pink)
            else
              const SizedBox.square(
                dimension: 22,
                child: CircularProgressIndicator(strokeWidth: 3),
              ),
            const SizedBox(width: 12),
            const Expanded(
              child: Text(
                'Preparing a short evidence-grounded explanation. The detector '
                'result below is already available.',
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InvestigatorSummary extends StatelessWidget {
  const _InvestigatorSummary({required this.experience});

  final ResultExperience experience;

  @override
  Widget build(BuildContext context) {
    return _ResultSection(
      key: const Key('result-investigator'),
      title: 'Cyber Investigator',
      icon: Icons.auto_awesome_outlined,
      color: AppColors.pink,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            experience.primaryExplanation.explanation,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(height: 1.45),
          ),
          const SizedBox(height: 8),
          const Text(
            'This explanation uses supplied detector evidence. It cannot change '
            'the result.',
            style: TextStyle(color: AppColors.mutedText, fontSize: 12),
          ),
        ],
      ),
    );
  }
}

class _RiskConfidenceSummary extends StatelessWidget {
  const _RiskConfidenceSummary({required this.risk, required this.confidence});

  final RiskLevel? risk;
  final ConfidenceLevel? confidence;

  @override
  Widget build(BuildContext context) {
    final riskCard = _OutcomeCard(
      key: const Key('result-risk'),
      title: 'Risk',
      value: risk?.label ?? 'Not classified',
      explanation: _riskExplanation(risk),
      icon: Icons.shield_outlined,
      color: _riskColor(risk),
    );
    final confidenceCard = _OutcomeCard(
      key: const Key('result-confidence'),
      title: 'Confidence',
      value: confidence?.label ?? 'Unavailable',
      explanation: _confidenceExplanation(confidence),
      icon: Icons.manage_search_outlined,
      color: AppColors.blue,
    );
    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth < 600) {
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

class _OutcomeCard extends StatelessWidget {
  const _OutcomeCard({
    required this.title,
    required this.value,
    required this.explanation,
    required this.icon,
    required this.color,
    super.key,
  });

  final String title;
  final String value;
  final String explanation;
  final IconData icon;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      container: true,
      label: '$title: $value. $explanation',
      child: ExcludeSemantics(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: color),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              value,
              style: TextStyle(
                color: color,
                fontSize: 22,
                fontWeight: FontWeight.w900,
              ),
            ),
            const SizedBox(height: 4),
            Text(explanation),
          ],
        ),
      ),
    );
  }
}

class _PrimaryReasonCard extends StatelessWidget {
  const _PrimaryReasonCard({required this.detector});

  final DetectorResultViewData detector;

  @override
  Widget build(BuildContext context) {
    final primary = discoveryEvidence(detector).firstOrNull;
    final title = detector.risk == null
        ? 'Not enough evidence to judge this item'
        : primary != null &&
              detector.suspiciousEvidence.any(
                (e) => e.evidenceId == primary.evidenceId,
              )
        ? clueTitle(primary)
        : detector.suspiciousEvidence.isNotEmpty
        ? 'Some supplied details need a closer look'
        : 'Few warning signs were found';
    return Column(
      key: const Key('result-primary-reason'),
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800),
        ),
      ],
    );
  }
}

class _ImmediateSafeActionCard extends StatelessWidget {
  const _ImmediateSafeActionCard({required this.action, required this.steps});

  final String action;
  final List<String> steps;

  @override
  Widget build(BuildContext context) {
    return Container(
      key: const Key('result-immediate-action'),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: ResultPalette.ink,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text(
            'Your next move',
            style: TextStyle(
              color: ResultPalette.blue,
              fontWeight: FontWeight.w800,
            ),
          ),
          const SizedBox(height: 6),
          Text(
            action,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w800,
              height: 1.4,
            ),
          ),
          if (steps.isNotEmpty)
            Material(
              type: MaterialType.transparency,
              child: ExpansionTile(
                key: const Key('result-next-steps'),
                tilePadding: EdgeInsets.zero,
                title: const Text('Show the steps'),
                children: [_NumberedList(items: steps)],
              ),
            ),
        ],
      ),
    );
  }
}

class _ModelDisclosure extends StatelessWidget {
  const _ModelDisclosure({required this.detector});

  final DetectorResultViewData detector;

  @override
  Widget build(BuildContext context) {
    final development =
        detector.modelVersion?.toLowerCase().contains('development') ?? false;
    final message = development
        ? 'Development predictor: deterministic and untrained. No approved '
              'empirical classifier is active.'
        : detector.modelVersion == null
        ? 'No URL classifier applied to this content. This remains a development '
              'and research demonstration.'
        : 'Detector version details are available below. This result is not a '
              'guarantee of safety.';
    return AppStateCard(
      key: const Key('result-model-disclosure'),
      title: 'Model status',
      message: message,
      tone: AppStateTone.information,
    );
  }
}

class _TeachingCard extends StatelessWidget {
  const _TeachingCard({required this.finding});

  final TeachingFinding finding;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      container: true,
      label: '${finding.title}. Grounded in ${finding.evidenceIds.join(', ')}.',
      child: Column(
        key: Key(finding.findingId),
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            finding.title,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 12),
          _TeachingRow(label: 'Observed', text: finding.observed),
          _TeachingRow(label: 'Why it matters', text: finding.whyItMatters),
          _TeachingRow(label: 'Pattern', text: finding.pattern),
          _TeachingRow(label: 'Safer action', text: finding.saferAction),
          _TeachingRow(
            label: 'Remember',
            text: finding.remember,
            highlight: true,
          ),
          Text(
            'Evidence: ${finding.evidenceIds.join(', ')}',
            style: const TextStyle(color: AppColors.mutedText, fontSize: 12),
          ),
        ],
      ),
    );
  }
}

class _TeachingRow extends StatelessWidget {
  const _TeachingRow({
    required this.label,
    required this.text,
    this.highlight = false,
  });

  final String label;
  final String text;
  final bool highlight;

  @override
  Widget build(BuildContext context) {
    final content = Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('$label:', style: const TextStyle(fontWeight: FontWeight.w800)),
        const SizedBox(height: 3),
        Text(text),
      ],
    );
    return Container(
      key: highlight ? const Key('result-remember') : null,
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 10),
      padding: highlight ? const EdgeInsets.all(12) : EdgeInsets.zero,
      decoration: highlight
          ? BoxDecoration(
              color: AppColors.cautionSurface,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.cautionBorder),
            )
          : null,
      child: content,
    );
  }
}

class _AttackAnatomySection extends StatefulWidget {
  const _AttackAnatomySection({required this.anatomy, required this.inputType});

  final AttackAnatomy anatomy;
  final InputType inputType;

  @override
  State<_AttackAnatomySection> createState() => _AttackAnatomySectionState();
}

class _AttackAnatomySectionState extends State<_AttackAnatomySection> {
  bool _expanded = true;

  bool get _isLink =>
      widget.inputType == InputType.url || widget.inputType == InputType.qr;

  String get _teaser => _isLink
      ? 'See how a link could borrow your trust.'
      : 'See how the request could influence a choice.';

  String get _introduction => _isLink
      ? 'If this link were part of an attack, here is one way the clues could fit together.'
      : 'If this were an attack, here is one way the clues could fit together.';

  String get _limitation => _isLink
      ? 'This is a defensive what-if based on the detected link pattern. It '
            'does not prove who created the link or reveal their actual thoughts. '
            'The destination was not opened.'
      : 'This is a defensive what-if based on the detected request. It does not '
            'prove who sent the message or reveal their actual thoughts.';

  @override
  Widget build(BuildContext context) {
    final items = widget.anatomy.items
        .where((item) => item.category != AnatomyCategory.defense)
        .toList(growable: false);
    if (widget.anatomy.status == AnatomyAvailability.empty || items.isEmpty) {
      return const DiscoveryPanel(
        key: Key('attack-anatomy-empty'),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Attack Anatomy',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
            ),
            SizedBox(height: 8),
            Text('No clear attack pattern to show from these clues.'),
          ],
        ),
      );
    }
    return Card(
      key: const Key('attack-anatomy'),
      child: ExpansionTile(
        key: const Key('attack-anatomy-toggle'),
        initiallyExpanded: true,
        onExpansionChanged: (expanded) => setState(() => _expanded = expanded),
        leading: const Icon(Icons.account_tree_outlined, color: AppColors.pink),
        title: Semantics(
          label:
              'Attack Anatomy, ${_expanded ? 'expanded' : 'collapsed'}. '
              '$_teaser ${_expanded ? 'Hide Attack Anatomy.' : 'Explore Attack Anatomy.'}',
          child: ExcludeSemantics(
            child: const Text(
              'Attack Anatomy',
              style: TextStyle(fontWeight: FontWeight.w900),
            ),
          ),
        ),
        subtitle: ExcludeSemantics(
          child: Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(_teaser),
                const SizedBox(height: 4),
                Text(
                  _expanded ? 'Hide Attack Anatomy' : 'Explore Attack Anatomy',
                  style: const TextStyle(
                    color: AppColors.blue,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ],
            ),
          ),
        ),
        childrenPadding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            key: const Key('attack-anatomy-content'),
            width: double.infinity,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SizedBox(height: 8),
                Text(
                  'How the pieces could fit',
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
                ),
                const SizedBox(height: 6),
                Text(
                  _introduction,
                  style: const TextStyle(color: AppColors.mutedText),
                ),
                const SizedBox(height: 14),
                ResultAnatomyPlayer(items: items, inputType: widget.inputType),
                ExpansionTile(
                  title: const Text('Read all parts'),
                  children: [_AnatomyBoard(items: items)],
                ),
                const SizedBox(height: 16),
                const Divider(),
                const SizedBox(height: 8),
                Text(
                  _limitation,
                  key: const Key('attack-anatomy-limitation'),
                  style: const TextStyle(
                    color: AppColors.mutedText,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _AnatomyBoard extends StatelessWidget {
  const _AnatomyBoard({required this.items});

  final List<AttackAnatomyItem> items;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final textScale = MediaQuery.textScalerOf(context).scale(1);
        final useGrid = constraints.maxWidth >= 720 && textScale <= 1.3;
        if (!useGrid) {
          return Column(
            children: [
              for (var index = 0; index < items.length; index++) ...[
                _AnatomyItemCard(item: items[index]),
                if (index != items.length - 1) const SizedBox(height: 10),
              ],
            ],
          );
        }
        final cardWidth = (constraints.maxWidth - 12) / 2;
        return Wrap(
          spacing: 12,
          runSpacing: 12,
          children: [
            for (final item in items)
              SizedBox(
                width: cardWidth,
                child: _AnatomyItemCard(item: item),
              ),
          ],
        );
      },
    );
  }
}

class _AnatomyItemCard extends StatelessWidget {
  const _AnatomyItemCard({required this.item});

  final AttackAnatomyItem item;

  IconData get _icon => switch (item.category) {
    AnatomyCategory.hook => Icons.campaign_outlined,
    AnatomyCategory.pressure => Icons.timer_outlined,
    AnatomyCategory.requestedAction => Icons.touch_app_outlined,
    AnatomyCategory.likelyGoal => Icons.flag_outlined,
    AnatomyCategory.potentialOutcome => Icons.hub_outlined,
    AnatomyCategory.defense => Icons.verified_user_outlined,
  };

  String get _role => switch (item.category) {
    AnatomyCategory.hook => 'What grabs attention',
    AnatomyCategory.pressure => 'What rushes the decision',
    AnatomyCategory.requestedAction => 'How resistance may be lowered',
    AnatomyCategory.likelyGoal => 'What the attacker may want',
    AnatomyCategory.potentialOutcome => 'What success could enable',
    AnatomyCategory.defense => 'What gives you control',
  };

  @override
  Widget build(BuildContext context) {
    final basisColor = item.basis == AnatomyBasis.inferred
        ? AppColors.yellow
        : AppColors.blue;
    return Semantics(
      container: true,
      label: '${item.title}. $_role. ${item.basis.label}. ${item.summary}',
      child: ExcludeSemantics(
        child: Container(
          key: Key(item.itemId),
          width: double.infinity,
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: AppColors.raisedSurface,
            borderRadius: BorderRadius.circular(18),
            border: Border.all(color: basisColor.withValues(alpha: 0.65)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: basisColor.withValues(alpha: 0.14),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(_icon, color: basisColor, size: 22),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.title,
                          style: const TextStyle(fontWeight: FontWeight.w900),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          _role,
                          style: const TextStyle(
                            color: AppColors.mutedText,
                            fontSize: 13,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: basisColor.withValues(alpha: 0.12),
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Text(
                  item.basis.label,
                  style: TextStyle(
                    color: basisColor,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Text(item.summary),
            ],
          ),
        ),
      ),
    );
  }
}

class _SaferExampleSection extends StatelessWidget {
  const _SaferExampleSection({
    required this.example,
    required this.primaryReason,
    required this.risk,
    required this.inputType,
  });

  final SaferExample? example;
  final String primaryReason;
  final RiskLevel? risk;
  final InputType inputType;

  @override
  Widget build(BuildContext context) {
    final linkExample = inputType == InputType.url || inputType == InputType.qr;
    final neutral =
        risk == RiskLevel.lowRisk || risk == null || example == null;
    final observedTitle = neutral
        ? 'What was observed in this analysis'
        : 'Concern found in this analysis';
    final observed = _ComparisonPanel(
      title: observedTitle,
      icon: Icons.search_outlined,
      color: AppColors.yellow,
      child: Text(primaryReason),
    );
    final safer = _ComparisonPanel(
      title: linkExample ? 'A clearer link example' : 'Made-up example message',
      icon: Icons.chat_bubble_outline,
      color: AppColors.green,
      badge: 'Synthetic',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            linkExample
                ? 'A website name you can pick out'
                : neutral
                ? 'An ordinary update without a sensitive request'
                : plainAction(example!.title),
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 10),
          Text(
            linkExample ? 'Example link' : 'Example message',
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 4),
          Container(
            key: const Key('safer-example-message'),
            width: double.infinity,
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: AppColors.surfaceInset,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.subtleBorder),
            ),
            child: Text(
              linkExample
                  ? 'https://example.com/help'
                  : neutral
                  ? 'The meeting starts at 3 tomorrow in the usual room. The agenda is in the calendar invitation. No reply is needed.'
                  : plainAction(example!.exampleText),
            ),
          ),
          const SizedBox(height: 12),
          Text(
            neutral ? 'What to notice' : 'What changed and why',
            style: const TextStyle(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 8),
          if (linkExample)
            const Text(
              'The main website name, example.com, is easy to pick out. There is no familiar brand hidden in extra words. A clear address still needs to match the website you meant to use.',
            ),
          if (!linkExample && neutral)
            const Text(
              'It gives a specific time and a place to check. It does not ask for a password, code, payment, or a rushed reply. Familiar wording alone still does not confirm the sender.',
            ),
          if (!linkExample && !neutral)
            for (final difference in example!.differences)
              Padding(
                padding: const EdgeInsets.only(bottom: 10),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      difference.title,
                      style: const TextStyle(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 2),
                    Text(plainAction(difference.explanation)),
                  ],
                ),
              ),
        ],
      ),
    );
    return _ResultSection(
      key: const Key('safer-example'),
      title: neutral ? 'Another Example' : 'Safer Example',
      icon: Icons.balance_outlined,
      color: AppColors.green,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          LayoutBuilder(
            builder: (context, constraints) {
              final textScale = MediaQuery.textScalerOf(context).scale(1);
              if (constraints.maxWidth < 650 || textScale > 1.3) {
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [observed, const SizedBox(height: 12), safer],
                );
              }
              return IntrinsicHeight(
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Expanded(child: observed),
                    const SizedBox(width: 12),
                    Expanded(child: safer),
                  ],
                ),
              );
            },
          ),
          const SizedBox(height: 12),
          Container(
            key: const Key('safer-example-disclaimer'),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: AppColors.cautionSurface,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.cautionBorder),
            ),
            child: Text(
              example?.disclaimer ??
                  'Clear wording alone does not prove a message is genuine.',
            ),
          ),
        ],
      ),
    );
  }
}

class _ComparisonPanel extends StatelessWidget {
  const _ComparisonPanel({
    required this.title,
    required this.icon,
    required this.color,
    required this.child,
    this.badge,
  });

  final String title;
  final IconData icon;
  final Color color;
  final Widget child;
  final String? badge;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.raisedSurface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: color.withValues(alpha: 0.7)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, color: color),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(fontWeight: FontWeight.w900),
                ),
              ),
            ],
          ),
          if (badge != null) ...[
            const SizedBox(height: 6),
            Text(
              badge!,
              style: TextStyle(color: color, fontWeight: FontWeight.w800),
            ),
          ],
          const SizedBox(height: 10),
          child,
        ],
      ),
    );
  }
}

class _EvidenceDetails extends StatelessWidget {
  const _EvidenceDetails({required this.detector});

  final DetectorResultViewData detector;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _EvidenceGroup(
          title: 'Suspicious evidence',
          items: detector.suspiciousEvidence,
          color: AppColors.yellow,
          emptyMessage:
              'No suspicious evidence was observed. This is not proof of safety.',
        ),
        if (detector.protectiveEvidence.isNotEmpty) ...[
          const Divider(height: 28),
          _EvidenceGroup(
            title: 'Protective observations',
            items: detector.protectiveEvidence,
            color: AppColors.green,
            emptyMessage: 'No protective observation was recorded.',
          ),
        ],
        if (detector.inputFacts.isNotEmpty) ...[
          const Divider(height: 28),
          const Text(
            'Input-specific facts',
            style: TextStyle(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 8),
          for (final fact in detector.inputFacts)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Text('${fact.label}: ${fact.value}'),
            ),
        ],
        const Divider(height: 28),
        const Text(
          'Uncertainty',
          style: TextStyle(fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: 6),
        Text(detector.uncertainty.summary),
        const SizedBox(height: 8),
        _BulletList(items: detector.uncertainty.factors),
      ],
    );
  }
}

class _EvidenceGroup extends StatelessWidget {
  const _EvidenceGroup({
    required this.title,
    required this.items,
    required this.color,
    required this.emptyMessage,
  });

  final String title;
  final List<Evidence> items;
  final Color color;
  final String emptyMessage;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: TextStyle(color: color, fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: 8),
        if (items.isEmpty)
          Text(emptyMessage)
        else
          for (final item in items)
            Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    item.title,
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 3),
                  Text(item.explanation),
                  const SizedBox(height: 4),
                  Text(
                    'Evidence: ${item.evidenceId}',
                    style: const TextStyle(
                      color: AppColors.mutedText,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
      ],
    );
  }
}

class _UnavailableChecks extends StatelessWidget {
  const _UnavailableChecks({required this.items});

  final List<UnavailableCheck> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (final item in items)
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: const Icon(Icons.remove_circle_outline),
            title: Text(item.title),
            subtitle: Text(item.reason),
          ),
      ],
    );
  }
}

class _KnowledgeCheckView extends StatelessWidget {
  const _KnowledgeCheckView({
    required this.check,
    required this.taughtClues,
    required this.qrRecap,
    required this.selectedAnswerId,
    required this.answerState,
    required this.answerResult,
    required this.answerError,
    required this.isPractice,
    required this.onTryAgain,
    required this.onSelected,
    required this.onSubmit,
  });

  final KnowledgeCheck check;
  final List<Evidence> taughtClues;
  final bool qrRecap;
  final String? selectedAnswerId;
  final ResultAnswerState answerState;
  final KnowledgeCheckAnswerResult? answerResult;
  final String? answerError;
  final bool isPractice;
  final VoidCallback onTryAgain;
  final ValueChanged<String> onSelected;
  final Future<void> Function()? onSubmit;

  @override
  Widget build(BuildContext context) {
    if (check.status == KnowledgeCheckStatus.noCheckAvailable) {
      return const AppStateCard(
        key: Key('result-knowledge-empty'),
        title: 'Knowledge Check',
        message:
            'There was not enough grounded evidence for a useful question.',
        tone: AppStateTone.neutral,
      );
    }
    final answered = answerState == ResultAnswerState.answered;
    return _ResultSection(
      key: const Key('result-knowledge-check'),
      title: 'Knowledge Check',
      icon: Icons.quiz_outlined,
      color: AppColors.yellow,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (check.checkId == 'check_v2_safe_verification_guidance') ...[
            const Text(
              'One useful habit',
              style: TextStyle(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 6),
            const Text(
              'To check an unexpected request, use an app, website, or phone number you already know. Contact details inside the request could lead back to the same person you are trying to check.',
              key: Key('quiz-general-teaching'),
            ),
            const SizedBox(height: 18),
          ],
          if (taughtClues.isNotEmpty) ...[
            const Text(
              'From your result',
              style: TextStyle(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 6),
            for (final clue in taughtClues)
              Text(
                clueMeaning(clue),
                key: Key('quiz-teaching-${clue.evidenceId}'),
              ),
            const SizedBox(height: 18),
          ],
          if (qrRecap) ...[
            const Text(
              'Reading a QR code shows what it contains. It does not prove who put it there or that its contents are trustworthy.',
            ),
            const SizedBox(height: 18),
          ],
          Text(
            check.question!,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 12),
          for (final option in check.options)
            _AnswerOption(
              option: option,
              selected: selectedAnswerId == option.answerId,
              enabled: !answered && answerState != ResultAnswerState.loading,
              onSelected: onSelected,
            ),
          if (isPractice)
            const Text('Practice round — your first answer stays saved.'),
          const SizedBox(height: 8),
          FilledButton(
            key: const Key('submit-result-knowledge'),
            onPressed: answered || answerState == ResultAnswerState.loading
                ? null
                : onSubmit,
            child: Text(
              answerState == ResultAnswerState.loading
                  ? 'Checking answer…'
                  : answered
                  ? 'Answer checked'
                  : 'Check answer',
            ),
          ),
          if (answerResult case final result?) ...[
            const SizedBox(height: 12),
            AppStateCard(
              key: const Key('result-answer-feedback'),
              title: result.correct ? 'Correct' : 'Not quite',
              message: result.explanation,
              tone: result.correct
                  ? AppStateTone.success
                  : AppStateTone.caution,
              liveRegion: true,
            ),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              key: const Key('retry-result-knowledge'),
              onPressed: onTryAgain,
              icon: const Icon(Icons.refresh),
              label: Text(result.correct ? 'Practice again' : 'Try again'),
            ),
          ],
          if (answerError != null) ...[
            const SizedBox(height: 12),
            AppStateCard(
              title: 'Answer could not be checked',
              message: answerError!,
              tone: AppStateTone.caution,
              liveRegion: true,
            ),
          ],
        ],
      ),
    );
  }
}

class _AnswerOption extends StatelessWidget {
  const _AnswerOption({
    required this.option,
    required this.selected,
    required this.enabled,
    required this.onSelected,
  });

  final KnowledgeCheckOption option;
  final bool selected;
  final bool enabled;
  final ValueChanged<String> onSelected;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Semantics(
        button: true,
        selected: selected,
        enabled: enabled,
        label: option.text,
        child: InkWell(
          key: Key('result-answer-${option.answerId}'),
          onTap: enabled ? () => onSelected(option.answerId) : null,
          borderRadius: BorderRadius.circular(12),
          child: Container(
            constraints: const BoxConstraints(minHeight: 52),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
            decoration: BoxDecoration(
              color: selected
                  ? AppColors.selectionSurface
                  : AppColors.raisedSurface,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(
                color: selected ? AppColors.focus : AppColors.subtleBorder,
                width: selected ? 2 : 1,
              ),
            ),
            child: Row(
              children: [
                Icon(
                  selected
                      ? Icons.radio_button_checked
                      : Icons.radio_button_off,
                  color: selected ? AppColors.focus : AppColors.mutedText,
                ),
                const SizedBox(width: 10),
                Expanded(child: Text(option.text)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TodayYouLearnedView extends StatelessWidget {
  const _TodayYouLearnedView({required this.summary, required this.detector});

  final TodayYouLearned summary;
  final DetectorResultViewData detector;

  @override
  Widget build(BuildContext context) {
    final taught = discoveryEvidence(detector).firstOrNull;
    return Container(
      key: const Key('result-today-you-learned'),
      padding: const EdgeInsets.all(22),
      decoration: BoxDecoration(
        color: ResultPalette.yellow,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                Icons.lightbulb_outline_rounded,
                color: ResultPalette.ink,
                size: 28,
              ),
              SizedBox(width: 10),
              Expanded(
                child: Text(
                  'Today You Learned',
                  style: TextStyle(
                    color: ResultPalette.ink,
                    fontSize: 23,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            taught == null
                ? 'If you are unsure, check through an app or contact method you already trust instead of following the message.'
                : clueTakeaway(taught),
            style: const TextStyle(
              color: ResultPalette.ink,
              fontSize: 19,
              height: 1.5,
            ),
          ),
        ],
      ),
    );
  }
}

class _TechnicalDetails extends StatelessWidget {
  const _TechnicalDetails({required this.detector, required this.experience});

  final DetectorResultViewData detector;
  final ResultExperience? experience;

  @override
  Widget build(BuildContext context) {
    return _ResultExpandableSection(
      key: const Key('result-technical-details'),
      title: 'Technical Details',
      icon: Icons.info_outline,
      color: AppColors.pink,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _ModelDisclosure(detector: detector),
          const SizedBox(height: 12),
          Text('Input type: ${_inputLabel(detector.inputType)}'),
          Text('Status: ${_statusLabel(detector.status)}'),
          Text('Stage: ${detector.stage.name}'),
          Text(
            detector.preliminary
                ? 'Result finality: Preliminary'
                : 'Result finality: Final for completed checks',
          ),
          Text('Detector schema: ${detector.schemaVersion}'),
          Text('Model: ${detector.modelVersion ?? 'Not applicable'}'),
          Text(
            'Feature schema: ${detector.featureSchemaVersion ?? 'Not applicable'}',
          ),
          Text('Decoder: ${detector.decoderVersion ?? 'Not applicable'}'),
          Text('Detector policy: ${detector.policyVersion}'),
          if (experience != null) ...[
            Text('Experience schema: ${experience!.schemaVersion}'),
            Text('Education catalog: ${experience!.catalogVersion}'),
            Text('Composition policy: ${experience!.compositionPolicyVersion}'),
          ],
        ],
      ),
    );
  }
}

class _ResultSection extends StatelessWidget {
  const _ResultSection({
    required this.title,
    required this.icon,
    required this.color,
    required this.child,
    super.key,
  });

  final String title;
  final IconData icon;
  final Color color;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return DiscoveryPanel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: color),
              const SizedBox(width: 10),
              Expanded(
                child: Semantics(
                  header: true,
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          SizedBox(width: double.infinity, child: child),
        ],
      ),
    );
  }
}

class _ResultExpandableSection extends StatefulWidget {
  const _ResultExpandableSection({
    required this.title,
    required this.icon,
    required this.color,
    required this.child,
    super.key,
  });

  final String title;
  final IconData icon;
  final Color color;
  final Widget child;

  @override
  State<_ResultExpandableSection> createState() =>
      _ResultExpandableSectionState();
}

class _ResultExpandableSectionState extends State<_ResultExpandableSection> {
  bool _expanded = false;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ExpansionTile(
        onExpansionChanged: (expanded) => setState(() => _expanded = expanded),
        leading: Icon(widget.icon, color: widget.color),
        title: Semantics(
          label: '${widget.title}, ${_expanded ? 'expanded' : 'collapsed'}',
          child: ExcludeSemantics(
            child: Text(
              widget.title,
              style: const TextStyle(fontWeight: FontWeight.w900),
            ),
          ),
        ),
        childrenPadding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        children: [SizedBox(width: double.infinity, child: widget.child)],
      ),
    );
  }
}

class _NumberedList extends StatelessWidget {
  const _NumberedList({required this.items});

  final List<String> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (var index = 0; index < items.length; index++)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 28,
                  height: 28,
                  alignment: Alignment.center,
                  decoration: const BoxDecoration(
                    color: AppColors.green,
                    shape: BoxShape.circle,
                  ),
                  child: Text(
                    '${index + 1}',
                    style: const TextStyle(
                      color: AppColors.background,
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(child: Text(items[index])),
              ],
            ),
          ),
      ],
    );
  }
}

class _BulletList extends StatelessWidget {
  const _BulletList({required this.items});

  final List<String> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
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

String _inputLabel(InputType type) => switch (type) {
  InputType.url => 'URL',
  InputType.qr => 'QR code',
  InputType.email => 'Email',
  InputType.sms => 'SMS',
  InputType.screenshot => 'Screenshot',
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

String _riskExplanation(RiskLevel? risk) => switch (risk) {
  RiskLevel.lowRisk => 'Few warning signs. Not a guarantee of safety.',
  RiskLevel.caution => 'Some warning signs. Pause and check another way.',
  RiskLevel.highRisk => 'Strong warning signs. Take care before acting.',
  null => 'No risk rating could be given.',
};

String _confidenceExplanation(ConfidenceLevel? confidence) =>
    switch (confidence) {
      ConfidenceLevel.low => 'The available evidence is limited.',
      ConfidenceLevel.moderate => 'Useful clues, with important gaps.',
      ConfidenceLevel.high =>
        'Strong evidence for the checks completed—not complete certainty.',
      null => 'Not enough evidence to judge confidence.',
    };

Color _riskColor(RiskLevel? risk) => switch (risk) {
  RiskLevel.lowRisk => AppColors.green,
  RiskLevel.caution => AppColors.yellow,
  RiskLevel.highRisk => AppColors.highRisk,
  null => AppColors.mutedText,
};
