import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../../accounts/application/account_controller.dart';
import '../../url_analysis/domain/analysis_models.dart';
import '../application/education_controller.dart';
import '../data/education_api.dart';
import '../domain/education_models.dart';

class EducationExperience extends StatefulWidget {
  const EducationExperience({
    required this.analysisId,
    required this.gateway,
    this.accountController,
    this.analysisResult,
    this.evidenceSupplement,
    this.onReady,
    super.key,
  });

  final String analysisId;
  final EducationGateway gateway;
  final AccountController? accountController;
  final AnalysisResult? analysisResult;
  final Widget? evidenceSupplement;
  final VoidCallback? onReady;

  @override
  State<EducationExperience> createState() => _EducationExperienceState();
}

class _EducationExperienceState extends State<EducationExperience> {
  late EducationController _controller;
  String? _selectedAnswerId;
  bool _readyNotified = false;

  @override
  void initState() {
    super.initState();
    _createController();
    _scheduleLoad();
  }

  @override
  void didUpdateWidget(covariant EducationExperience oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.analysisId == widget.analysisId &&
        identical(oldWidget.gateway, widget.gateway)) {
      return;
    }
    _controller
      ..removeListener(_onChanged)
      ..dispose();
    _selectedAnswerId = null;
    _readyNotified = false;
    _createController();
    _scheduleLoad();
  }

  void _createController() {
    _controller = EducationController(widget.gateway, widget.analysisId)
      ..addListener(_onChanged);
  }

  void _scheduleLoad() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && _controller.state == EducationViewState.idle) {
        _load();
      }
    });
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_onChanged)
      ..dispose();
    super.dispose();
  }

  void _onChanged() {
    if (mounted) {
      setState(() {});
      if (_controller.state == EducationViewState.ready && !_readyNotified) {
        _readyNotified = true;
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (mounted) widget.onReady?.call();
        });
      }
    }
  }

  Future<void> _load() async {
    setState(() => _selectedAnswerId = null);
    await _controller.load();
  }

  Future<void> _answer(String answerId) async {
    await _controller.answer(answerId);
    if (_controller.answerState == AnswerViewState.answered) {
      await widget.accountController?.refresh();
    }
  }

  @override
  Widget build(BuildContext context) {
    final experience = switch (_controller.state) {
      EducationViewState.idle => _InvestigatorEntry(onPressed: _load),
      EducationViewState.loading => const _EducationLoading(),
      EducationViewState.failure => _EducationFailure(
        message: _controller.errorMessage!,
        onRetry: _load,
      ),
      EducationViewState.ready => _readyExperience(),
    };
    return experience;
  }

  Widget _readyExperience() {
    return Column(
      key: const Key('education-experience'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _InvestigatorReportView(
          report: _controller.investigator!,
          analysisResult: widget.analysisResult,
          evidenceSupplement: widget.evidenceSupplement,
        ),
        const SizedBox(height: 16),
        _KnowledgeCheckView(
          check: _controller.knowledgeCheck!,
          selectedAnswerId: _selectedAnswerId,
          answerState: _controller.answerState,
          answerResult: _controller.answerResult,
          errorMessage: _controller.answerErrorMessage,
          onSelected: (answerId) {
            if (_controller.answerState != AnswerViewState.answered) {
              setState(() => _selectedAnswerId = answerId);
            }
          },
          onSubmit: _selectedAnswerId == null
              ? null
              : () => _answer(_selectedAnswerId!),
        ),
        const SizedBox(height: 16),
        _TodayYouLearnedView(summary: _controller.todayYouLearned!),
        const SizedBox(height: 16),
        _TechnicalDetails(
          report: _controller.investigator!,
          analysisResult: widget.analysisResult,
        ),
        if (widget.accountController != null) ...[
          const SizedBox(height: 16),
          _SaveAnalysisAction(
            analysisId: widget.analysisId,
            controller: widget.accountController!,
          ),
        ],
      ],
    );
  }
}

class _SaveAnalysisAction extends StatefulWidget {
  const _SaveAnalysisAction({
    required this.analysisId,
    required this.controller,
  });

  final String analysisId;
  final AccountController controller;

  @override
  State<_SaveAnalysisAction> createState() => _SaveAnalysisActionState();
}

class _SaveAnalysisActionState extends State<_SaveAnalysisAction> {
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
    final signedIn = widget.controller.signedIn;
    return _EducationCard(
      icon: _saved
          ? Icons.bookmark_added_outlined
          : Icons.bookmark_add_outlined,
      color: AppColors.green,
      title: _saved ? 'Saved to history' : 'Keep this result',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            signedIn
                ? 'Saving keeps this structured result in your account history.'
                : 'Analysis works without an account. Open Account when you want to save results.',
          ),
          if (signedIn && !_saved) ...[
            const SizedBox(height: 12),
            FilledButton.icon(
              key: const Key('save-analysis'),
              onPressed: widget.controller.busy ? null : _save,
              icon: const Icon(Icons.bookmark_add_outlined),
              label: const Text('Save analysis'),
            ),
          ],
        ],
      ),
    );
  }
}

class _InvestigatorEntry extends StatelessWidget {
  const _InvestigatorEntry({required this.onPressed});

  final Future<void> Function() onPressed;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Cyber Investigator explanation',
      container: true,
      child: _EducationCard(
        key: const Key('investigator-entry'),
        icon: Icons.auto_awesome_outlined,
        color: AppColors.pink,
        title: 'Cyber Investigator',
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'See what the app noticed, why it matters, and what to do next. '
              'The explanation cannot change the result.',
            ),
            const SizedBox(height: 16),
            FilledButton.icon(
              key: const Key('open-investigator-button'),
              onPressed: onPressed,
              icon: const Icon(Icons.school_outlined),
              label: const Text('Explain this result'),
            ),
          ],
        ),
      ),
    );
  }
}

class _EducationLoading extends StatelessWidget {
  const _EducationLoading();

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.disableAnimationsOf(context);
    return Semantics(
      liveRegion: true,
      label: 'Preparing a short explanation',
      child: _EducationCard(
        key: const Key('investigator-loading'),
        icon: Icons.school_outlined,
        color: AppColors.blue,
        title: 'Preparing your explanation',
        child: Row(
          children: [
            if (reducedMotion)
              const Icon(Icons.hourglass_top, color: AppColors.blue)
            else
              const SizedBox.square(
                dimension: 22,
                child: CircularProgressIndicator(strokeWidth: 3),
              ),
            const SizedBox(width: 12),
            const Expanded(
              child: Text('Turning the evidence into short learning points...'),
            ),
          ],
        ),
      ),
    );
  }
}

class _EducationFailure extends StatelessWidget {
  const _EducationFailure({required this.message, required this.onRetry});

  final String message;
  final Future<void> Function() onRetry;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      liveRegion: true,
      label: "We couldn't load the explanation. $message",
      child: _EducationCard(
        key: const Key('investigator-error'),
        icon: Icons.info_outline,
        color: AppColors.yellow,
        title: "We couldn't load the explanation",
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(message),
            const SizedBox(height: 16),
            OutlinedButton.icon(
              key: const Key('retry-investigator-button'),
              onPressed: onRetry,
              icon: const Icon(Icons.refresh),
              label: const Text('Try again'),
            ),
          ],
        ),
      ),
    );
  }
}

class _InvestigatorReportView extends StatelessWidget {
  const _InvestigatorReportView({
    required this.report,
    required this.analysisResult,
    required this.evidenceSupplement,
  });

  final InvestigatorReport report;
  final AnalysisResult? analysisResult;
  final Widget? evidenceSupplement;

  @override
  Widget build(BuildContext context) {
    final displayedRisk = analysisResult?.risk?.level ?? report.risk;
    final displayedConfidence =
        analysisResult?.confidence?.level ?? report.confidence;
    final limitations = report.explanations
        .where(
          (item) =>
              item.section == InvestigatorSectionKind.uncertainty ||
              item.section == InvestigatorSectionKind.unavailableChecks,
        )
        .toList(growable: false);
    return Column(
      key: const Key('investigator-report'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _FirstViewportSummary(
          report: report,
          risk: displayedRisk,
          confidence: displayedConfidence,
        ),
        if (report.fallbackUsed) ...[
          const SizedBox(height: 12),
          const _FallbackNotice(),
        ],
        const SizedBox(height: 16),
        _EducationCard(
          key: const Key('why-flagged'),
          icon: Icons.flag_outlined,
          color: AppColors.caution,
          title: 'Why This Was Flagged',
          child: report.teachingFindings.isEmpty
              ? const Text(
                  'The app did not find a warning sign that could become a lesson.',
                )
              : Column(
                  children: [
                    for (
                      var index = 0;
                      index < report.teachingFindings.length;
                      index++
                    ) ...[
                      _TeachingFindingView(
                        finding: report.teachingFindings[index],
                      ),
                      if (index != report.teachingFindings.length - 1)
                        const Divider(height: 28),
                    ],
                  ],
                ),
        ),
        const SizedBox(height: 16),
        _EducationCard(
          key: const Key('investigator-action'),
          icon: Icons.health_and_safety_outlined,
          color: AppColors.green,
          title: 'Next Steps',
          child: _BulletList(
            intro: report.recommendedAction.summary,
            items: report.recommendedAction.steps,
          ),
        ),
        const SizedBox(height: 16),
        _EducationCard(
          key: const Key('scammer-strategy'),
          icon: Icons.psychology_alt_outlined,
          color: AppColors.pink,
          title: "Inside the Scammer's Strategy",
          child: _StrategyList(items: report.strategyInsights),
        ),
        const SizedBox(height: 16),
        _EducationCard(
          key: const Key('what-you-can-learn'),
          icon: Icons.school_outlined,
          color: AppColors.learningHighlight,
          title: 'What You Can Learn',
          child: _LessonList(items: report.reusableLessons),
        ),
        const SizedBox(height: 16),
        _ExpandableEducationCard(
          key: const Key('evidence-details'),
          icon: Icons.fact_check_outlined,
          color: AppColors.yellow,
          title: 'Evidence Details',
          child: _EvidenceDetails(
            analysisResult: analysisResult,
            supplement: evidenceSupplement,
          ),
        ),
        const SizedBox(height: 16),
        _ExpandableEducationCard(
          key: const Key('investigator-limitations'),
          icon: Icons.help_outline,
          color: AppColors.uncertainty,
          title: 'Unavailable Checks',
          child: _ExplanationList(items: limitations),
        ),
      ],
    );
  }
}

class _FirstViewportSummary extends StatelessWidget {
  const _FirstViewportSummary({
    required this.report,
    required this.risk,
    required this.confidence,
  });

  final InvestigatorReport report;
  final RiskLevel? risk;
  final ConfidenceLevel? confidence;

  @override
  Widget build(BuildContext context) {
    final version = report.analysisVersions.modelVersion;
    final isDevelopment =
        version?.toLowerCase().contains('development') ?? false;
    return Card(
      key: const Key('investigator-primary'),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: const BorderSide(color: AppColors.pink, width: 1.5),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(Icons.auto_awesome_outlined, color: AppColors.pink),
                SizedBox(width: 10),
                Expanded(
                  child: Text(
                    'Cyber Investigator',
                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(report.primaryExplanation.explanation),
            const SizedBox(height: 5),
            const Text(
              'This explanation uses only the evidence shown here. It cannot change the result.',
              style: TextStyle(color: AppColors.mutedText, fontSize: 12),
            ),
            const Divider(height: 20),
            LayoutBuilder(
              builder: (context, constraints) {
                final riskTile = _OutcomeTile(
                  key: const Key('investigator-risk'),
                  heading: 'Risk',
                  value: risk?.label ?? 'Not classified',
                  explanation: _briefRisk(risk),
                  color: _riskColor(risk),
                );
                final confidenceTile = _OutcomeTile(
                  key: const Key('investigator-confidence'),
                  heading: 'Confidence',
                  value: confidence?.label ?? 'Unavailable',
                  explanation: _briefConfidence(confidence),
                  color: AppColors.blue,
                );
                if (constraints.maxWidth < 560) {
                  return Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      riskTile,
                      const SizedBox(height: 8),
                      confidenceTile,
                    ],
                  );
                }
                return IntrinsicHeight(
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Expanded(child: riskTile),
                      const SizedBox(width: 10),
                      Expanded(child: confidenceTile),
                    ],
                  ),
                );
              },
            ),
            const Divider(height: 20),
            Column(
              key: const Key('primary-reason'),
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Primary Reason',
                  style: TextStyle(
                    color: AppColors.importantTakeaway,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 2),
                Text(report.primaryExplanation.title),
              ],
            ),
            const SizedBox(height: 8),
            Semantics(
              label: isDevelopment
                  ? 'Development predictor disclosure'
                  : 'Detector version disclosure',
              child: Container(
                key: const Key('predictor-disclosure'),
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 8,
                ),
                decoration: BoxDecoration(
                  color: AppColors.pink.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(
                    color: AppColors.pink.withValues(alpha: 0.7),
                  ),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(
                      Icons.science_outlined,
                      size: 18,
                      color: AppColors.pink,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        isDevelopment
                            ? 'Development predictor: deterministic and untrained.'
                            : 'Detector version is listed in Technical Details.',
                        style: const TextStyle(fontSize: 12),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _OutcomeTile extends StatelessWidget {
  const _OutcomeTile({
    required this.heading,
    required this.value,
    required this.explanation,
    required this.color,
    super.key,
  });

  final String heading;
  final String value;
  final String explanation;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: '$heading: $value. $explanation',
      container: true,
      child: Container(
        padding: const EdgeInsets.all(10),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.07),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: color.withValues(alpha: 0.75)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(heading, style: const TextStyle(fontWeight: FontWeight.w800)),
            const SizedBox(height: 2),
            Text(
              value,
              style: TextStyle(
                color: color,
                fontSize: 18,
                fontWeight: FontWeight.w900,
              ),
            ),
            const SizedBox(height: 2),
            Text(explanation, style: const TextStyle(fontSize: 12)),
          ],
        ),
      ),
    );
  }
}

String _briefRisk(RiskLevel? risk) => switch (risk) {
  RiskLevel.lowRisk => 'Fewer warning signs; not a safety guarantee.',
  RiskLevel.caution => 'Pause before acting. Check the request another way.',
  RiskLevel.highRisk => 'Do not follow the request. Check it another way.',
  null => 'No risk classification was produced.',
};

String _briefConfidence(ConfidenceLevel? confidence) => switch (confidence) {
  ConfidenceLevel.low => 'Available observations are limited.',
  ConfidenceLevel.moderate => 'Specific clues exist, with important limits.',
  ConfidenceLevel.high => 'Confidence applies only to completed checks.',
  null => 'No confidence classification was produced.',
};

class _TeachingFindingView extends StatelessWidget {
  const _TeachingFindingView({required this.finding});

  final TeachingFinding finding;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: '${finding.title}. Evidence ${finding.evidenceIds.join(', ')}',
      child: Column(
        key: Key(finding.findingId),
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            finding.title,
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 10),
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
        Text(
          '$label:',
          style: TextStyle(
            color: highlight ? AppColors.importantTakeaway : null,
            fontWeight: FontWeight.w700,
          ),
        ),
        const SizedBox(height: 2),
        Text(text),
      ],
    );
    if (!highlight) {
      return Padding(padding: const EdgeInsets.only(bottom: 9), child: content);
    }
    return Container(
      key: const Key('remember-callout'),
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 9),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.cautionSurface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppColors.cautionBorder),
      ),
      child: content,
    );
  }
}

class _StrategyList extends StatelessWidget {
  const _StrategyList({required this.items});

  final List<StrategyInsight> items;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return const Text('No extra strategy lesson was needed for this result.');
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'These are defensive patterns to recognize, not instructions for misuse.',
          style: TextStyle(color: AppColors.mutedText),
        ),
        const SizedBox(height: 10),
        for (final item in items)
          _LabeledInsight(title: item.title, text: item.explanation),
      ],
    );
  }
}

class _LessonList extends StatelessWidget {
  const _LessonList({required this.items});

  final List<ReusableLesson> items;

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return const Text('No extra learning point was needed for this result.');
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final item in items)
          _LabeledInsight(title: item.title, text: item.takeaway),
      ],
    );
  }
}

class _LabeledInsight extends StatelessWidget {
  const _LabeledInsight({required this.title, required this.text});

  final String title;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: const TextStyle(fontWeight: FontWeight.w800)),
          const SizedBox(height: 3),
          Text(text),
        ],
      ),
    );
  }
}

class _EvidenceDetails extends StatelessWidget {
  const _EvidenceDetails({
    required this.analysisResult,
    required this.supplement,
  });

  final AnalysisResult? analysisResult;
  final Widget? supplement;

  @override
  Widget build(BuildContext context) {
    final evidence = analysisResult == null
        ? const <Evidence>[]
        : [
            ...analysisResult!.suspiciousEvidence,
            ...analysisResult!.protectiveEvidence,
          ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (evidence.isEmpty)
          const Text('There is no extra evidence to show.')
        else
          for (final item in evidence)
            Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    item.title,
                    style: const TextStyle(fontWeight: FontWeight.w800),
                  ),
                  const SizedBox(height: 3),
                  Text(item.explanation),
                  if (item.observedValue != null) ...[
                    const SizedBox(height: 5),
                    SelectableText(
                      'Observed value: ${item.observedValue}',
                      style: const TextStyle(fontFamily: 'monospace'),
                    ),
                  ],
                  const SizedBox(height: 3),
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
        if (supplement != null) ...[const Divider(height: 24), supplement!],
      ],
    );
  }
}

class _TechnicalDetails extends StatelessWidget {
  const _TechnicalDetails({required this.report, required this.analysisResult});

  final InvestigatorReport report;
  final AnalysisResult? analysisResult;

  @override
  Widget build(BuildContext context) {
    return _ExpandableEducationCard(
      key: const Key('technical-details'),
      icon: Icons.info_outline,
      color: AppColors.pink,
      title: 'Technical Details',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Education schema: ${report.schemaVersion}'),
          Text('Education catalog: ${report.catalogVersion}'),
          Text(
            'Model: ${report.analysisVersions.modelVersion ?? 'Not applicable'}',
          ),
          Text(
            'Feature schema: '
            '${report.analysisVersions.featureSchemaVersion ?? 'Not applicable'}',
          ),
          Text(
            'Decoder: ${report.analysisVersions.decoderVersion ?? 'Not applicable'}',
          ),
          Text('Policy: ${report.analysisVersions.policyVersion}'),
          if (analysisResult != null) ...[
            Text('Public result schema: ${analysisResult!.schemaVersion}'),
            Text('Input type: ${analysisResult!.inputType.name.toUpperCase()}'),
            Text('Status: ${analysisResult!.status.name}'),
            Text('Stage: ${analysisResult!.stage.name}'),
            Text(
              analysisResult!.preliminary
                  ? 'Result finality: Preliminary'
                  : 'Result finality: Final for completed checks',
            ),
          ],
        ],
      ),
    );
  }
}

class _ExpandableEducationCard extends StatelessWidget {
  const _ExpandableEducationCard({
    required this.icon,
    required this.color,
    required this.title,
    required this.child,
    super.key,
  });

  final IconData icon;
  final Color color;
  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ExpansionTile(
        leading: Icon(icon, color: color),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w800)),
        childrenPadding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        children: [SizedBox(width: double.infinity, child: child)],
      ),
    );
  }
}

class _FallbackNotice extends StatelessWidget {
  const _FallbackNotice();

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Built-in explanation used',
      child: Container(
        key: const Key('investigator-fallback'),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: AppColors.blue.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.blue),
        ),
        child: const Text(
          'The optional explanation service was unavailable. The built-in evidence '
          'guide was used instead. The result did not change.',
        ),
      ),
    );
  }
}

class _ExplanationList extends StatelessWidget {
  const _ExplanationList({required this.items});

  final List<InvestigatorExplanation> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (var index = 0; index < items.length; index++) ...[
          _ExplanationBody(explanation: items[index]),
          if (index != items.length - 1) const Divider(height: 28),
        ],
      ],
    );
  }
}

class _ExplanationBody extends StatelessWidget {
  const _ExplanationBody({required this.explanation});

  final InvestigatorExplanation explanation;

  @override
  Widget build(BuildContext context) {
    final references = [
      ...explanation.evidenceIds.map((id) => 'Evidence: $id'),
      ...explanation.uncertaintyIds.map((id) => 'Limit: $id'),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (explanation.section != InvestigatorSectionKind.risk &&
            explanation.section != InvestigatorSectionKind.confidence) ...[
          Text(
            explanation.title,
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 6),
        ],
        Text(explanation.explanation),
        if (references.isNotEmpty) ...[
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: references
                .map(
                  (reference) => Chip(
                    visualDensity: VisualDensity.compact,
                    label: Text(reference),
                  ),
                )
                .toList(growable: false),
          ),
        ],
      ],
    );
  }
}

class _KnowledgeCheckView extends StatelessWidget {
  const _KnowledgeCheckView({
    required this.check,
    required this.selectedAnswerId,
    required this.answerState,
    required this.answerResult,
    required this.errorMessage,
    required this.onSelected,
    required this.onSubmit,
  });

  final KnowledgeCheck check;
  final String? selectedAnswerId;
  final AnswerViewState answerState;
  final KnowledgeCheckAnswerResult? answerResult;
  final String? errorMessage;
  final ValueChanged<String> onSelected;
  final Future<void> Function()? onSubmit;

  @override
  Widget build(BuildContext context) {
    if (check.status == KnowledgeCheckStatus.noCheckAvailable) {
      return const _EducationCard(
        key: Key('knowledge-check-unavailable'),
        icon: Icons.quiz_outlined,
        color: AppColors.learningHighlight,
        title: 'Knowledge Check',
        child: Text('There was not enough evidence for a useful question.'),
      );
    }
    final answered = answerState == AnswerViewState.answered;
    return _EducationCard(
      key: const Key('knowledge-check'),
      icon: Icons.quiz_outlined,
      color: AppColors.learningHighlight,
      title: 'Knowledge Check',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            check.question!,
            style: Theme.of(
              context,
            ).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 12),
          for (final option in check.options)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: _AnswerOption(
                option: option,
                selected: selectedAnswerId == option.answerId,
                enabled: !answered && answerState != AnswerViewState.loading,
                onTap: () => onSelected(option.answerId),
              ),
            ),
          const SizedBox(height: 8),
          FilledButton(
            key: const Key('submit-knowledge-answer'),
            onPressed: answered || answerState == AnswerViewState.loading
                ? null
                : onSubmit,
            child: answerState == AnswerViewState.loading
                ? const SizedBox.square(
                    dimension: 20,
                    child: CircularProgressIndicator(strokeWidth: 3),
                  )
                : const Text('Check my answer'),
          ),
          if (answerResult != null) ...[
            const SizedBox(height: 14),
            _AnswerFeedback(result: answerResult!),
          ],
          if (errorMessage != null) ...[
            const SizedBox(height: 12),
            Semantics(
              liveRegion: true,
              child: Text(
                errorMessage!,
                key: const Key('knowledge-answer-error'),
                style: const TextStyle(color: AppColors.yellow),
              ),
            ),
          ],
          const SizedBox(height: 8),
          Text(
            'Grounded in: ${check.evidenceIds.join(', ')}',
            style: const TextStyle(color: AppColors.mutedText, fontSize: 12),
          ),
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
    required this.onTap,
  });

  final KnowledgeCheckOption option;
  final bool selected;
  final bool enabled;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'Answer option: ${option.text}',
      button: true,
      selected: selected,
      enabled: enabled,
      child: Material(
        key: Key('knowledge-option-surface-${option.answerId}'),
        color: selected ? AppColors.selectionSurface : AppColors.raisedSurface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(14),
          side: BorderSide(
            color: selected ? AppColors.selection : AppColors.subtleBorder,
            width: selected ? 2 : 1,
          ),
        ),
        child: InkWell(
          key: Key('knowledge-option-${option.answerId}'),
          onTap: enabled ? onTap : null,
          borderRadius: BorderRadius.circular(14),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              children: [
                Icon(
                  selected
                      ? Icons.radio_button_checked
                      : Icons.radio_button_off,
                  color: selected ? AppColors.selection : AppColors.mutedText,
                ),
                const SizedBox(width: 12),
                Expanded(child: Text(option.text)),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _AnswerFeedback extends StatelessWidget {
  const _AnswerFeedback({required this.result});

  final KnowledgeCheckAnswerResult result;

  @override
  Widget build(BuildContext context) {
    final color = result.correct ? AppColors.green : AppColors.yellow;
    final title = result.correct ? "That's right" : 'Not quite';
    return Semantics(
      liveRegion: true,
      label: '$title. ${result.explanation}',
      child: Container(
        key: const Key('knowledge-answer-feedback'),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.09),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: color),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: const TextStyle(fontWeight: FontWeight.w800)),
            const SizedBox(height: 4),
            Text(result.explanation),
          ],
        ),
      ),
    );
  }
}

class _TodayYouLearnedView extends StatelessWidget {
  const _TodayYouLearnedView({required this.summary});

  final TodayYouLearned summary;

  @override
  Widget build(BuildContext context) {
    return _EducationCard(
      key: const Key('today-you-learned'),
      icon: Icons.lightbulb_outline,
      color: AppColors.learningHighlight,
      title: 'Today You Learned',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (var index = 0; index < summary.concepts.length; index++) ...[
            Text(
              summary.concepts[index].title,
              style: const TextStyle(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 4),
            Text(summary.concepts[index].takeaway),
            if (index != summary.concepts.length - 1) const Divider(height: 24),
          ],
          const SizedBox(height: 14),
          Container(
            key: const Key('today-safe-habit'),
            width: double.infinity,
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: AppColors.cautionSurface,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: AppColors.cautionBorder),
            ),
            child: Text('Safe habit: ${summary.safeHabit}'),
          ),
        ],
      ),
    );
  }
}

class _EducationCard extends StatelessWidget {
  const _EducationCard({
    required this.icon,
    required this.color,
    required this.title,
    required this.child,
    super.key,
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
            Semantics(
              header: true,
              child: Row(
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
            ),
            const SizedBox(height: 14),
            child,
          ],
        ),
      ),
    );
  }
}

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
                const Icon(Icons.circle, size: 6, color: AppColors.green),
                const SizedBox(width: 10),
                Expanded(child: Text(item)),
              ],
            ),
          ),
      ],
    );
  }
}

Color _riskColor(RiskLevel? level) => switch (level) {
  RiskLevel.lowRisk => AppColors.green,
  RiskLevel.caution => AppColors.caution,
  RiskLevel.highRisk => AppColors.highRisk,
  null => AppColors.mutedText,
};
