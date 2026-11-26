import 'package:flutter/material.dart';

import '../application/account_controller.dart';
import '../domain/account_models.dart';

String savedResultLabel(String? value) => switch (value) {
  'url' => 'Link',
  'qr' => 'QR',
  'sms' => 'SMS',
  null => 'Unavailable',
  _ =>
    value
        .split('_')
        .map(
          (word) => word.isEmpty
              ? word
              : '${word[0].toUpperCase()}${word.substring(1)}',
        )
        .join(' '),
};

Future<void> openSavedAnalysisDialog(
  BuildContext context,
  AccountController controller,
  String analysisId,
) => showDialog<void>(
  context: context,
  builder: (_) =>
      _SavedAnalysisDialog(controller: controller, analysisId: analysisId),
);

class _SavedAnalysisDialog extends StatefulWidget {
  const _SavedAnalysisDialog({
    required this.controller,
    required this.analysisId,
  });

  final AccountController controller;
  final String analysisId;

  @override
  State<_SavedAnalysisDialog> createState() => _SavedAnalysisDialogState();
}

class _SavedAnalysisDialogState extends State<_SavedAnalysisDialog> {
  late final String? _owner = widget.controller.user?.userId;
  late Future<SavedAnalysisDetail?> _detail;

  @override
  void initState() {
    super.initState();
    _detail = Future.microtask(
      () => widget.controller.openSavedAnalysis(widget.analysisId),
    );
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: widget.controller,
    builder: (context, _) => AlertDialog(
      key: const Key('saved-analysis-dialog'),
      title: const Text('Saved result'),
      content: SingleChildScrollView(
        child: _owner == null || widget.controller.user?.userId != _owner
            ? const Text('Sign in again to view your saved result.')
            : FutureBuilder<SavedAnalysisDetail?>(
                future: _detail,
                builder: (context, snapshot) {
                  if (snapshot.connectionState != ConnectionState.done) {
                    return const Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        CircularProgressIndicator(),
                        SizedBox(height: 12),
                        Text('Loading saved result…'),
                      ],
                    );
                  }
                  final detail = snapshot.data;
                  if (detail == null) {
                    return Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Text(
                          'This saved result could not load. Try again.',
                        ),
                        TextButton(
                          onPressed: () => setState(() {
                            _detail = widget.controller.openSavedAnalysis(
                              widget.analysisId,
                            );
                          }),
                          child: const Text('Try again'),
                        ),
                      ],
                    );
                  }
                  return Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('${savedResultLabel(detail.inputType)} analysis'),
                      const SizedBox(height: 12),
                      Text('Risk: ${savedResultLabel(detail.risk)}'),
                      Text(
                        'Confidence: ${savedResultLabel(detail.confidence)}',
                      ),
                      const SizedBox(height: 12),
                      Text(detail.uncertainty),
                      const SizedBox(height: 12),
                      Text(detail.recommendedAction),
                    ],
                  );
                },
              ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Close'),
        ),
      ],
    ),
  );
}
