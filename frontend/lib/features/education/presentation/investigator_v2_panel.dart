import 'dart:async';

import 'package:flutter/material.dart';

import '../../../core/design_system/app_components.dart';
import '../../../core/theme/app_theme.dart';
import '../application/investigator_v2_controller.dart';
import '../data/investigator_v2_api.dart';
import '../domain/investigator_v2_models.dart';

class InvestigatorV2Panel extends StatefulWidget {
  const InvestigatorV2Panel({
    required this.analysisId,
    required this.gateway,
    required this.staticFallbackExplanation,
    super.key,
  });

  final String analysisId;
  final InvestigatorV2Gateway gateway;
  final String staticFallbackExplanation;

  @override
  State<InvestigatorV2Panel> createState() => _InvestigatorV2PanelState();
}

class _InvestigatorV2PanelState extends State<InvestigatorV2Panel> {
  late InvestigatorV2Controller _controller;

  @override
  void initState() {
    super.initState();
    _createController();
    _scheduleLoad();
  }

  @override
  void didUpdateWidget(covariant InvestigatorV2Panel oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.analysisId == widget.analysisId &&
        identical(oldWidget.gateway, widget.gateway)) {
      return;
    }
    _controller
      ..removeListener(_changed)
      ..dispose();
    _createController();
    _scheduleLoad();
  }

  void _createController() {
    _controller = InvestigatorV2Controller(
      gateway: widget.gateway,
      analysisId: widget.analysisId,
    )..addListener(_changed);
  }

  void _scheduleLoad() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) unawaited(_controller.load());
    });
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  Widget _responseRegion(InvestigatorAnswerPlacement placement) {
    final isPending =
        _controller.state == InvestigatorV2State.responding &&
        _controller.pendingPlacement == placement;
    final hasError =
        _controller.errorMessage != null &&
        _controller.errorPlacement == placement;
    final isCurrent =
        _controller.currentAnswer != null &&
        _controller.answerPlacement == placement;
    final hasCompletionState =
        isCurrent &&
        _controller.pendingPlacement == null &&
        _controller.liveAnnouncement != null;
    if (!isPending && !hasError && !isCurrent) {
      return const SizedBox.shrink();
    }
    return Padding(
      padding: const EdgeInsets.only(top: 14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (isPending)
            _ResponseState(
              message:
                  _controller.liveAnnouncement ??
                  'Preparing the selected answer.',
              loading: true,
            )
          else if (hasError) ...[
            _ResponseState(
              message:
                  _controller.liveAnnouncement ??
                  'That question could not be answered.',
              loading: false,
            ),
            const SizedBox(height: 10),
            AppStateCard(
              key: const Key('investigator-v2-response-error'),
              title: 'That question could not be answered',
              message: _controller.errorMessage!,
              tone: AppStateTone.caution,
            ),
          ] else if (hasCompletionState)
            _ResponseState(
              message: _controller.liveAnnouncement!,
              loading: false,
            ),
          if (isCurrent) ...[
            if (!isPending && (hasCompletionState || hasError))
              const SizedBox(height: 10),
            _CurrentAnswer(answer: _controller.currentAnswer!),
          ],
        ],
      ),
    );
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
    final state = _controller.state;
    final answer = _controller.currentAnswer;
    return AppPanel(
      key: const Key('investigator-v2-panel'),
      accent: AppColors.pink.withValues(alpha: 0.82),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Icon(Icons.auto_awesome_outlined, color: AppColors.pink),
              const SizedBox(width: 10),
              Expanded(
                child: Semantics(
                  header: true,
                  child: Text(
                    'Cyber Investigator',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          const Text(
            'What would you like to understand?',
            style: TextStyle(color: AppColors.mutedText),
          ),
          const SizedBox(height: 16),
          if (state == InvestigatorV2State.idle ||
              state == InvestigatorV2State.loading)
            const _InvestigatorLoading()
          else if (state == InvestigatorV2State.failure)
            _InvestigatorUnavailable(
              message: _controller.errorMessage!,
              staticExplanation: widget.staticFallbackExplanation,
              onRetry: _controller.load,
            )
          else ...[
            if (answer != null)
              _responseRegion(InvestigatorAnswerPlacement.overview),
            _DepthControl(
              options: _controller.session!.depthOptions,
              selected: _controller.depth,
              enabled: _controller.depthSelectionEnabled,
              onSelected: _controller.selectDepth,
            ),
            _responseRegion(InvestigatorAnswerPlacement.depth),
            const SizedBox(height: 18),
            _GuidedQuestions(
              questions: _controller.currentFollowUps,
              enabled: _controller.questionSelectionEnabled,
              onSelected: _controller.askFollowUp,
            ),
            _responseRegion(InvestigatorAnswerPlacement.guided),
          ],
        ],
      ),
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
      label: 'Interactive Investigator is loading.',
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
            child: Text('Preparing analysis-specific guided questions…'),
          ),
        ],
      ),
    );
  }
}

class _InvestigatorUnavailable extends StatelessWidget {
  const _InvestigatorUnavailable({
    required this.message,
    required this.staticExplanation,
    required this.onRetry,
  });

  final String message;
  final String staticExplanation;
  final Future<void> Function() onRetry;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        AppStateCard(
          key: const Key('investigator-v2-unavailable'),
          title: 'Interactive Investigator is unavailable',
          message: message,
          tone: AppStateTone.caution,
          liveRegion: true,
          action: OutlinedButton.icon(
            onPressed: onRetry,
            icon: const Icon(Icons.refresh),
            label: const Text('Retry'),
          ),
        ),
        const SizedBox(height: 12),
        Text(
          staticExplanation,
          key: const Key('investigator-v2-static-fallback'),
        ),
      ],
    );
  }
}

class _DepthControl extends StatelessWidget {
  const _DepthControl({
    required this.options,
    required this.selected,
    required this.enabled,
    required this.onSelected,
  });

  final List<InvestigatorDepthOptionV2> options;
  final InvestigatorDepthV2 selected;
  final bool enabled;
  final ValueChanged<InvestigatorDepthV2> onSelected;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Explanation detail',
          style: TextStyle(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 4),
        Text(
          options.firstWhere((item) => item.depth == selected).description,
          style: const TextStyle(color: AppColors.mutedText),
        ),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final option in options)
              Semantics(
                button: true,
                selected: option.depth == selected,
                label: '${option.label} explanation detail',
                child: OutlinedButton(
                  key: Key('investigator-depth-${option.depth.wireValue}'),
                  onPressed: enabled ? () => onSelected(option.depth) : null,
                  style: option.depth == selected
                      ? OutlinedButton.styleFrom(
                          backgroundColor: AppColors.selectionSurface,
                          side: const BorderSide(color: AppColors.focus),
                        )
                      : null,
                  child: Text(option.label),
                ),
              ),
          ],
        ),
      ],
    );
  }
}

class _GuidedQuestions extends StatelessWidget {
  const _GuidedQuestions({
    required this.questions,
    required this.enabled,
    required this.onSelected,
  });

  final List<InvestigatorFollowUpV2> questions;
  final bool enabled;
  final Future<void> Function(InvestigatorFollowUpV2) onSelected;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Text(
          'Guided questions',
          style: TextStyle(fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 8),
        for (final question in questions)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: OutlinedButton.icon(
              key: Key('investigator-follow-up-${question.followUpId}'),
              onPressed: enabled ? () => onSelected(question) : null,
              icon: const Icon(Icons.arrow_forward),
              label: Align(
                alignment: Alignment.centerLeft,
                child: Text(question.label),
              ),
            ),
          ),
      ],
    );
  }
}

class _ResponseState extends StatelessWidget {
  const _ResponseState({required this.message, required this.loading});

  final String message;
  final bool loading;

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.disableAnimationsOf(context);
    return Semantics(
      key: const Key('investigator-v2-live-status'),
      liveRegion: true,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        decoration: BoxDecoration(
          color: AppColors.selectionSurface,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: AppColors.focus),
        ),
        child: Row(
          children: [
            if (loading && !reducedMotion)
              const SizedBox.square(
                dimension: 18,
                child: CircularProgressIndicator(strokeWidth: 2.5),
              )
            else
              Icon(
                loading ? Icons.hourglass_top : Icons.check_circle_outline,
                color: AppColors.focus,
                size: 20,
              ),
            const SizedBox(width: 10),
            Expanded(
              child: Text(
                message,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _CurrentAnswer extends StatelessWidget {
  const _CurrentAnswer({required this.answer});

  final InvestigatorAnswerV2 answer;

  @override
  Widget build(BuildContext context) {
    final depthLabel = switch (answer.depth) {
      InvestigatorDepthV2.simple => 'Simple',
      InvestigatorDepthV2.detailed => 'Detailed',
      InvestigatorDepthV2.technical => 'Technical',
    };
    return Focus(
      key: const Key('investigator-v2-answer-focus'),
      child: Semantics(
        container: true,
        label: 'Current Investigator answer, $depthLabel detail.',
        child: Container(
          key: const Key('investigator-v2-current-answer'),
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: AppColors.raisedSurface,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.pink.withValues(alpha: 0.55)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Semantics(
                header: true,
                child: Text(
                  'Current answer · $depthLabel',
                  style: const TextStyle(fontWeight: FontWeight.w900),
                ),
              ),
              const SizedBox(height: 8),
              Text(answer.answer),
              if (answer.whyThisMatters case final why?) ...[
                const SizedBox(height: 12),
                const Text(
                  'Why this matters',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                Text(why),
              ],
              if (answer.evidenceReferences.isNotEmpty) ...[
                const SizedBox(height: 12),
                const Text(
                  'Evidence used',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                for (final evidence in answer.evidenceReferences)
                  Text('• ${evidence.label}'),
              ],
              if (answer.safeActions.isNotEmpty) ...[
                const SizedBox(height: 12),
                const Text(
                  'Safe actions',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                for (final action in answer.safeActions)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 6),
                    child: Text('• ${action.title}: ${action.explanation}'),
                  ),
              ],
              if (answer.limitations.isNotEmpty) ...[
                const SizedBox(height: 12),
                const Text(
                  'Keep in mind',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                for (final limitation in answer.limitations)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 6),
                    child: Text('• ${limitation.explanation}'),
                  ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
