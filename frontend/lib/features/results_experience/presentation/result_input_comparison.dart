import 'package:flutter/material.dart';

import '../../message_analysis/data/message_analysis_api.dart';
import '../../message_analysis/domain/message_models.dart';
import '../../url_analysis/data/url_analysis_api.dart';
import '../../url_analysis/domain/analysis_models.dart';
import '../domain/guided_changes.dart';
import '../domain/result_discovery.dart';
import '../domain/result_experience_models.dart';
import 'result_discovery_widgets.dart';

class ResultComparisonScope extends InheritedWidget {
  const ResultComparisonScope({
    required this.urlGateway,
    required this.messageGateway,
    required super.child,
    super.key,
  });
  final UrlAnalysisGateway urlGateway;
  final MessageAnalysisGateway messageGateway;
  static ResultComparisonScope? of(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<ResultComparisonScope>();
  @override
  bool updateShouldNotify(ResultComparisonScope oldWidget) =>
      urlGateway != oldWidget.urlGateway ||
      messageGateway != oldWidget.messageGateway;
}

/// Clickable guided edits, not a text editor. Raw input is never persisted here.
class ResultInputComparison extends StatefulWidget {
  const ResultInputComparison({
    required this.original,
    this.originalText,
    this.qrWebsiteAddress,
    this.messageSubmission,
    super.key,
  });
  final DetectorResultViewData original;
  final String? originalText;
  final String? qrWebsiteAddress;
  final MessageSubmission? messageSubmission;
  @override
  State<ResultInputComparison> createState() => _ResultInputComparisonState();
}

class _ResultInputComparisonState extends State<ResultInputComparison> {
  late GuidedChangeSet _set;
  int _selected = 0;
  int _request = 0;
  bool _busy = false;
  String? _error;
  DetectorResultViewData? _changed;
  bool get _qrAddressOnly =>
      widget.original.inputType == InputType.qr &&
      widget.qrWebsiteAddress != null;

  @override
  void initState() {
    super.initState();
    _set = guidedChanges(
      widget.original,
      widget.originalText,
      qrWebsiteAddress: widget.qrWebsiteAddress,
    );
  }

  @override
  void didUpdateWidget(covariant ResultInputComparison oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.original.analysisId != widget.original.analysisId ||
        oldWidget.originalText != widget.originalText ||
        oldWidget.qrWebsiteAddress != widget.qrWebsiteAddress) {
      _request++;
      _set = guidedChanges(
        widget.original,
        widget.originalText,
        qrWebsiteAddress: widget.qrWebsiteAddress,
      );
      _selected = 0;
      _changed = null;
      _busy = false;
      _error = null;
    }
  }

  Future<void> _select(int index) async {
    final revision = ++_request;
    final choice = _set.choices[index];
    final api = ResultComparisonScope.of(context);
    setState(() {
      _selected = index;
      _changed = null;
      _error = null;
      _busy = false;
    });
    // Styling changes no submitted text. Missing originals remain teaching
    // examples, never a fake comparison against an image's risk score.
    if (index == 0 ||
        choice.styled ||
        (!_set.isOriginal && !_set.exampleCanBeChecked) ||
        api == null) {
      return;
    }
    setState(() => _busy = true);
    try {
      final DetectorResultViewData changed;
      if (_set.type == InputType.url) {
        changed = DetectorResultViewData.fromAnalysis(
          await api.urlGateway.analyzeUrl(choice.text),
        );
      } else {
        final prior = widget.messageSubmission;
        changed = DetectorResultViewData.fromMessage(
          await api.messageGateway.analyzeMessage(
            MessageSubmission(
              messageType: _set.type == InputType.email
                  ? MessageType.email
                  : MessageType.sms,
              body: choice.text,
              displayedSender: prior?.displayedSender,
              subject: prior?.subject,
              claimedOrganization: prior?.claimedOrganization,
              userContext: prior?.userContext,
            ),
          ),
        );
      }
      if (mounted && revision == _request) setState(() => _changed = changed);
    } on Object {
      if (mounted && revision == _request) {
        setState(
          () => _error =
              'The new check could not finish. The explanation above still shows what changed.',
        );
      }
    } finally {
      if (mounted && revision == _request) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final choice = _set.choices[_selected];
    return DiscoveryPanel(
      paper: true,
      key: const Key('result-guided-change'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text(
            'Try a change',
            style: TextStyle(fontSize: 23, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          const Text(
            'Choose a change. See what it does—and what stays the same.',
          ),
          const SizedBox(height: 14),
          Text(
            _selected == 0 || choice.styled
                ? _set.sourceNote
                : !_set.isOriginal
                ? (_set.exampleCanBeChecked
                      ? 'Practice text with this change'
                      : _set.sourceNote)
                : _qrAddressOnly
                ? 'Your QR website address with this change'
                : _set.type == InputType.url
                ? 'Your link with this change'
                : 'Your message with this change',
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
          const SizedBox(height: 8),
          if (_qrAddressOnly) ...[
            const Text(
              'Other link details are removed. This exercise checks the website address, not the full QR link.',
            ),
            const SizedBox(height: 8),
          ],
          AnimatedContainer(
            duration: MediaQuery.disableAnimationsOf(context)
                ? Duration.zero
                : const Duration(milliseconds: 250),
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: choice.styled ? const Color(0xffe3edfc) : Colors.white,
              borderRadius: BorderRadius.circular(choice.styled ? 4 : 18),
              border: Border.all(color: const Color(0xff9aa7bb)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (choice.styled)
                  const Padding(
                    padding: EdgeInsets.only(bottom: 12),
                    child: Row(
                      children: [
                        Icon(Icons.shield_outlined),
                        SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            'ACCOUNT NOTICE',
                            style: TextStyle(fontWeight: FontWeight.w800),
                          ),
                        ),
                      ],
                    ),
                  ),
                Text(
                  choice.text,
                  key: const Key('guided-change-preview'),
                  style: const TextStyle(fontSize: 18),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (var index = 0; index < _set.choices.length; index++)
                ChoiceChip(
                  key: Key('guided-change-$index'),
                  selected: _selected == index,
                  label: Text(_set.choices[index].label),
                  labelStyle: ResultPalette.choiceLabel(paper: true),
                  onSelected: (_) => _select(index),
                ),
            ],
          ),
          if (_selected != 0) ...[
            const SizedBox(height: 14),
            Semantics(
              liveRegion: true,
              child: Text(
                choice.explanation,
                key: const Key('guided-change-explanation'),
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
            if (_busy)
              const Padding(
                padding: EdgeInsets.only(top: 10),
                child: Text('Checking this version…'),
              ),
            if (_changed case final changed?) ...[
              const SizedBox(height: 12),
              Semantics(
                liveRegion: true,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _set.exampleCanBeChecked
                          ? 'Changed practice text: ${changed.risk?.label ?? 'Not classified'}'
                          : _qrAddressOnly
                          ? 'Changed address: ${changed.risk?.label ?? 'Not classified'}'
                          : 'Risk: ${widget.original.risk?.label ?? 'Not classified'} → ${changed.risk?.label ?? 'Not classified'}',
                      key: const Key('comparison-risk'),
                    ),
                    Text(
                      _qrAddressOnly || _set.exampleCanBeChecked
                          ? 'Confidence: ${changed.confidence?.label ?? 'Unavailable'}'
                          : 'Confidence: ${widget.original.confidence?.label ?? 'Unavailable'} → ${changed.confidence?.label ?? 'Unavailable'}',
                    ),
                    if (!_qrAddressOnly && !_set.exampleCanBeChecked)
                      ..._differences(changed),
                    if (_set.exampleCanBeChecked)
                      for (final clue in discoveryEvidence(changed).take(3))
                        Text(clueTitle(clue)),
                    if (changed.status != AnalysisStatus.complete)
                      const Text(
                        'Some checks could not finish for this version.',
                      ),
                  ],
                ),
              ),
            ],
            if (_error != null) Text(_error!),
            const SizedBox(height: 10),
            Text(
              _set.exampleCanBeChecked
                  ? 'This checks the practice text, not your image. Your screenshot result stays unchanged.'
                  : 'Your original result stays unchanged. A change is not a guarantee of safety.',
            ),
          ],
        ],
      ),
    );
  }

  List<Widget> _differences(DetectorResultViewData after) {
    final old = {
      for (final e in widget.original.suspiciousEvidence) e.evidenceId: e,
    };
    final next = {for (final e in after.suspiciousEvidence) e.evidenceId: e};
    final removed = old.keys.where((id) => !next.containsKey(id)).toList();
    final added = next.keys.where((id) => !old.containsKey(id)).toList();
    return [
      if (removed.isEmpty && added.isEmpty)
        const Text('The warning clues stayed the same.'),
      for (final id in removed)
        Text('No longer detected: ${clueTitle(old[id]!)}'),
      for (final id in added) Text('New clue: ${clueTitle(next[id]!)}'),
      for (final id in next.keys.where(old.containsKey).take(3))
        Text('Still present: ${clueTitle(next[id]!)}'),
    ];
  }
}
