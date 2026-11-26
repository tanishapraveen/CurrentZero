import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../learning_studio/data/learning_studio_api.dart';
import '../../learning_studio/domain/learning_studio_models.dart';
import '../../url_analysis/domain/analysis_models.dart';
import '../domain/result_discovery.dart';
import '../domain/result_experience_models.dart';

/// Matches the approved homepage without recoloring lessons or risk semantics.
abstract final class ResultPalette {
  static const ink = Color(0xff101625);
  static const paper = Color(0xfff3f1e9);
  static const blue = Color(0xffa8cbff);
  static const yellow = Color(0xffffd56a);
  static const muted = Color(0xffb9c4d7);
  static const surface = Color(0xff1b263b);

  static ChipThemeData chips({bool paper = false}) => ChipThemeData(
    backgroundColor: paper ? Colors.white : surface,
    selectedColor: blue,
    checkmarkColor: ink,
    side: BorderSide(color: paper ? const Color(0xff66758b) : muted),
    labelStyle: choiceLabel(paper: paper),
  );

  static TextStyle choiceLabel({bool paper = false, bool selected = false}) =>
      TextStyle(
        color: paper || selected ? ink : Colors.white,
        fontWeight: FontWeight.w600,
      );
}

class DiscoveryPanel extends StatelessWidget {
  const DiscoveryPanel({required this.child, this.paper = false, super.key});
  final Widget child;
  final bool paper;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      color: paper ? ResultPalette.paper : ResultPalette.surface,
      borderRadius: BorderRadius.circular(24),
    ),
    child: Theme(
      data: Theme.of(context).copyWith(
        chipTheme: ResultPalette.chips(paper: paper),
        textButtonTheme: paper
            ? TextButtonThemeData(
                style: TextButton.styleFrom(
                  foregroundColor: const Color(0xff23559a),
                  minimumSize: const Size(48, 48),
                ),
              )
            : Theme.of(context).textButtonTheme,
        colorScheme: paper
            ? const ColorScheme.light(
                primary: Color(0xff23559a),
                onSurface: ResultPalette.ink,
              )
            : Theme.of(context).colorScheme,
        textTheme: Theme.of(context).textTheme.apply(
          fontFamily: 'Roboto',
          bodyColor: paper ? ResultPalette.ink : Colors.white,
          displayColor: paper ? ResultPalette.ink : Colors.white,
        ),
      ),
      child: Material(
        type: MaterialType.transparency,
        child: DefaultTextStyle.merge(
          style: TextStyle(
            color: paper ? ResultPalette.ink : Colors.white,
            height: 1.45,
          ),
          child: child,
        ),
      ),
    ),
  );
}

/// Shows the current input separately from structured evidence. Nothing is saved.
class ResultClueScene extends StatefulWidget {
  const ResultClueScene({
    required this.detector,
    this.originalText,
    this.uploadedFilename,
    super.key,
  });
  final DetectorResultViewData detector;
  final String? originalText;
  final String? uploadedFilename;

  @override
  State<ResultClueScene> createState() => _ResultClueSceneState();
}

class _ResultClueSceneState extends State<ResultClueScene> {
  int _selected = 0;
  bool _all = false;

  @override
  void didUpdateWidget(covariant ResultClueScene oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.detector.analysisId != widget.detector.analysisId) {
      _selected = 0;
      _all = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    final clues = discoveryEvidence(widget.detector);
    final type = widget.detector.inputType;
    final (icon, title) = switch (type) {
      InputType.url => (Icons.language_rounded, 'Look inside the link'),
      InputType.qr => (Icons.qr_code_rounded, 'Behind the QR code'),
      InputType.email => (Icons.mail_outline_rounded, 'Look inside the email'),
      InputType.sms => (Icons.sms_outlined, 'Look inside the message'),
      InputType.screenshot => (
        Icons.crop_original_rounded,
        'Clues from the picture',
      ),
    };
    final shown = _all ? clues : clues.take(3).toList();
    final selected = clues.isEmpty
        ? null
        : clues[_selected.clamp(0, clues.length - 1)];
    return DiscoveryPanel(
      key: const Key('result-clue-scene'),
      paper: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Icon(icon, color: ResultPalette.ink),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(
                    fontSize: 23,
                    fontWeight: FontWeight.w800,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 18),
          Container(
            key: const Key('result-original-input'),
            margin: const EdgeInsets.only(bottom: 14),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: ResultPalette.blue.withValues(alpha: 0.4),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(switch (type) {
                  InputType.url => 'Your link',
                  InputType.email => 'Your email',
                  InputType.sms => 'Your message',
                  InputType.qr => 'Your QR image',
                  InputType.screenshot => 'Your screenshot',
                }, style: const TextStyle(fontWeight: FontWeight.w800)),
                const SizedBox(height: 8),
                // Plain text only: submitted links must never become actions.
                Text(
                  widget.originalText?.isNotEmpty == true
                      ? widget.originalText!
                      : widget.uploadedFilename?.isNotEmpty == true
                      ? widget.uploadedFilename!
                      : 'The original input is no longer available.',
                  key: const Key('result-original-input-value'),
                  style: const TextStyle(fontSize: 18, height: 1.45),
                ),
              ],
            ),
          ),
          if (selected == null)
            Text(
              widget.detector.risk == null
                  ? 'There is not enough evidence for a clue reveal.'
                  : 'No specific warning clue was found. That is not a guarantee of safety.',
            )
          else ...[
            Container(
              padding: const EdgeInsets.all(14),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(
                  type == InputType.sms ? 26 : 14,
                ),
                border: Border.all(
                  color: type == InputType.sms
                      ? ResultPalette.ink
                      : const Color(0xffcad1dc),
                  width: type == InputType.sms ? 6 : 1,
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: Row(
                      children: [
                        Icon(icon, size: 20, color: const Color(0xff23559a)),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            switch (type) {
                              InputType.url => 'Website address',
                              InputType.qr => 'Decoded link details',
                              InputType.email => 'Email clues',
                              InputType.sms => 'Message clues',
                              InputType.screenshot => 'Recognized details',
                            },
                            style: const TextStyle(fontWeight: FontWeight.w800),
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (type == InputType.qr)
                    const Padding(
                      padding: EdgeInsets.only(bottom: 12),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(
                            Icons.qr_code_2,
                            color: ResultPalette.ink,
                            size: 52,
                          ),
                          Padding(
                            padding: EdgeInsets.all(12),
                            child: Icon(
                              Icons.arrow_right_alt,
                              color: ResultPalette.ink,
                            ),
                          ),
                          Icon(Icons.link, color: Color(0xff23559a), size: 38),
                        ],
                      ),
                    ),
                  for (var i = 0; i < shown.length; i++)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 6),
                      child: TextButton(
                        key: Key('result-clue-$i'),
                        style: TextButton.styleFrom(
                          foregroundColor: ResultPalette.ink,
                          backgroundColor: i == _selected
                              ? ResultPalette.yellow
                              : Colors.transparent,
                          alignment: Alignment.centerLeft,
                          padding: const EdgeInsets.all(14),
                          minimumSize: const Size(48, 48),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                        onPressed: () => setState(() => _selected = i),
                        child: Semantics(
                          selected: i == _selected,
                          child: Text(
                            clueTitle(shown[i]),
                            style: const TextStyle(
                              fontSize: 17,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 14),
            TweenAnimationBuilder<double>(
              key: ValueKey(selected.evidenceId),
              tween: Tween(begin: 0, end: 1),
              duration: MediaQuery.disableAnimationsOf(context)
                  ? Duration.zero
                  : const Duration(milliseconds: 650),
              builder: (context, value, child) => Transform.translate(
                offset: Offset(0, 10 * (1 - value)),
                child: Opacity(opacity: 0.35 + value * 0.65, child: child),
              ),
              child: Semantics(
                liveRegion: true,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (selected.evidenceId == 'registered_domain_identified' &&
                        selected.observedValue != null)
                      Padding(
                        key: const Key('result-domain-reveal'),
                        padding: const EdgeInsets.only(bottom: 12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Text('Main website name'),
                            Text(
                              selected.observedValue!,
                              style: const TextStyle(
                                fontWeight: FontWeight.w800,
                                fontSize: 21,
                              ),
                            ),
                          ],
                        ),
                      ),
                    Text(
                      widget.detector.suspiciousEvidence.any(
                            (e) => e.evidenceId == selected.evidenceId,
                          )
                          ? 'Why it matters'
                          : 'What this does—and does not—tell us',
                      style: const TextStyle(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      clueMeaning(selected),
                      key: const Key('result-clue-meaning'),
                      style: const TextStyle(fontSize: 18),
                    ),
                    if (showClueObservedValue(selected) &&
                        selected.evidenceId !=
                            'registered_domain_identified') ...[
                      const SizedBox(height: 10),
                      Text(
                        'Detected: ${selected.observedValue!}',
                        key: const Key('result-clue-observed'),
                      ),
                    ],
                  ],
                ),
              ),
            ),
            Wrap(
              spacing: 12,
              children: [
                if (clues.length > 3)
                  TextButton(
                    onPressed: () => setState(() {
                      _all = !_all;
                      if (!_all) _selected = 0;
                    }),
                    child: Text(
                      _all
                          ? 'Show fewer clues'
                          : 'See all ${clues.length} clues',
                    ),
                  ),
              ],
            ),
          ],
        ],
      ),
    );
  }
}

class ResultAnatomyPlayer extends StatefulWidget {
  const ResultAnatomyPlayer({
    required this.items,
    required this.inputType,
    super.key,
  });
  final List<AttackAnatomyItem> items;
  final InputType inputType;

  @override
  State<ResultAnatomyPlayer> createState() => _ResultAnatomyPlayerState();
}

class _ResultAnatomyPlayerState extends State<ResultAnatomyPlayer>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 5),
  );
  int _step = 0;
  bool _playing = false;

  @override
  void initState() {
    super.initState();
    _motion.addStatusListener((status) {
      if (status != AnimationStatus.completed || !_playing) return;
      if (_step + 1 < widget.items.length) {
        setState(() => _step++);
        _motion.forward(from: 0);
      } else {
        setState(() => _playing = false);
      }
    });
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _motion.stop();
      _playing = false;
    }
  }

  @override
  void dispose() {
    _motion.dispose();
    super.dispose();
  }

  void _go(int step) {
    _motion.stop();
    setState(() {
      _playing = false;
      _step = step;
    });
    _motion.value = 1;
  }

  @override
  Widget build(BuildContext context) {
    final item = widget.items[_step];
    final reduced = MediaQuery.disableAnimationsOf(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        AnimatedBuilder(
          animation: _motion,
          builder: (context, _) => SizedBox(
            height: 170,
            child: CustomPaint(
              key: const Key('anatomy-visual'),
              painter: _AnatomyPainter(
                item.category,
                reduced ? 1 : _motion.value,
                item.educationalConcepts.contains(
                  EducationalConcept.credentialRequests,
                ),
                widget.inputType,
              ),
            ),
          ),
        ),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            for (var i = 0; i < widget.items.length; i++)
              ChoiceChip(
                key: Key('anatomy-step-$i'),
                labelStyle: ResultPalette.choiceLabel(selected: i == _step),
                label: Text('${i + 1}. ${widget.items[i].title}'),
                selected: i == _step,
                onSelected: (_) => _go(i),
              ),
          ],
        ),
        const SizedBox(height: 14),
        Semantics(
          liveRegion: !_playing,
          child: Column(
            key: ValueKey('anatomy-active-${item.itemId}'),
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '${item.basis == AnatomyBasis.observed ? 'Observed clue' : 'A possible explanation'} · ${_step + 1}/${widget.items.length}',
                style: const TextStyle(color: ResultPalette.blue),
              ),
              const SizedBox(height: 6),
              Text(
                item.summary,
                style: const TextStyle(fontSize: 18, height: 1.5),
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 12,
          runSpacing: 8,
          children: [
            if (!reduced)
              FilledButton.icon(
                key: const Key('anatomy-play'),
                onPressed: () {
                  if (_playing) {
                    _motion.stop();
                    setState(() => _playing = false);
                  } else {
                    setState(() {
                      _playing = true;
                      if (_step == widget.items.length - 1) _step = 0;
                    });
                    _motion.forward(from: 0);
                  }
                },
                icon: Icon(_playing ? Icons.pause : Icons.play_arrow),
                label: Text(_playing ? 'Pause' : 'Play the breakdown'),
              ),
            OutlinedButton(
              onPressed: _step == 0 ? null : () => _go(_step - 1),
              child: const Text('Back'),
            ),
            OutlinedButton(
              onPressed: _step == widget.items.length - 1
                  ? null
                  : () => _go(_step + 1),
              child: const Text('Next part'),
            ),
          ],
        ),
      ],
    );
  }
}

/// Objects illustrate the supplied stage, not a fabricated event at a destination.
class _AnatomyPainter extends CustomPainter {
  _AnatomyPainter(this.category, this.progress, this.account, this.inputType);
  final AnatomyCategory category;
  final double progress;
  final bool account;
  final InputType inputType;

  @override
  void paint(Canvas canvas, Size size) {
    final scale = math.min(size.width / 460, 1.0);
    canvas.save();
    canvas.translate((size.width - 460 * scale) / 2, 12);
    canvas.scale(scale);
    final line = Paint()
      ..color = ResultPalette.blue
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3;
    final fill = Paint()..color = ResultPalette.paper;
    // A message with an identity badge, never a depiction of a real sender.
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(16, 28, 132, 90),
        const Radius.circular(12),
      ),
      fill,
    );
    line.color = const Color(0xff56759d);
    if (inputType == InputType.url) {
      canvas.drawLine(const Offset(22, 53), const Offset(142, 53), line);
      for (var i = 0; i < 3; i++) {
        canvas.drawCircle(
          Offset(30.0 + i * 11, 41),
          3,
          Paint()..color = ResultPalette.ink,
        );
      }
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(31, 68, 102, 22),
          const Radius.circular(5),
        ),
        Paint()..color = ResultPalette.blue,
      );
    } else if (inputType == InputType.qr) {
      for (final offset in [
        const Offset(38, 50),
        const Offset(86, 50),
        const Offset(38, 86),
      ]) {
        canvas.drawRect(offset & const Size(23, 23), line);
        canvas.drawRect(
          (offset + const Offset(7, 7)) & const Size(9, 9),
          Paint()..color = ResultPalette.ink,
        );
      }
    } else if (inputType == InputType.screenshot) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(28, 49, 108, 52),
          const Radius.circular(4),
        ),
        line,
      );
      canvas.drawPath(
        Path()
          ..moveTo(33, 94)
          ..lineTo(67, 63)
          ..lineTo(89, 87)
          ..lineTo(111, 70)
          ..lineTo(131, 94),
        line,
      );
    } else {
      canvas.drawPath(
        Path()
          ..moveTo(22, 38)
          ..lineTo(82, 78)
          ..lineTo(142, 38),
        line,
      );
    }
    final shift = category == AnatomyCategory.hook ? -14 * progress : 0.0;
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(35 + shift, 12, 92, 26),
        const Radius.circular(6),
      ),
      Paint()..color = ResultPalette.yellow,
    );
    canvas.drawCircle(
      Offset(48 + shift, 25),
      5,
      Paint()..color = ResultPalette.ink,
    );
    canvas.drawLine(
      Offset(60 + shift, 25),
      Offset(111 + shift, 25),
      line..color = ResultPalette.ink,
    );
    line.color = ResultPalette.blue;
    canvas.drawLine(const Offset(173, 74), const Offset(279, 74), line);
    canvas.drawPath(
      Path()
        ..moveTo(267, 65)
        ..lineTo(280, 74)
        ..lineTo(267, 83),
      line,
    );
    canvas.drawCircle(
      Offset(177 + 94 * Curves.easeInOut.transform(progress), 74),
      6,
      Paint()..color = ResultPalette.yellow,
    );
    final center = const Offset(364, 74);
    if (category == AnatomyCategory.pressure) {
      canvas.drawCircle(center, 48, Paint()..color = ResultPalette.paper);
      canvas.drawCircle(center, 43, line);
      final angle = -math.pi / 2 + progress * math.pi * 1.5;
      canvas.drawLine(
        center,
        center + Offset(math.cos(angle), math.sin(angle)) * 30,
        line..color = ResultPalette.ink,
      );
      canvas.drawLine(center, center + const Offset(0, -20), line);
    } else if (account) {
      // An account key approaching a lock; never an assertion that access occurred.
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(342, 53, 60, 59),
          const Radius.circular(8),
        ),
        fill,
      );
      canvas.drawArc(
        const Rect.fromLTWH(354, 24, 36, 55),
        math.pi,
        math.pi,
        false,
        line,
      );
      canvas.drawCircle(
        const Offset(372, 78),
        5,
        Paint()..color = ResultPalette.ink,
      );
      final dx = progress * 14;
      canvas.drawCircle(
        Offset(309 + dx, 80),
        10,
        line..color = ResultPalette.yellow,
      );
      canvas.drawLine(Offset(319 + dx, 80), Offset(343 + dx, 80), line);
      canvas.drawLine(Offset(338 + dx, 80), Offset(338 + dx, 88), line);
    } else {
      // A destination window or requested information, without invented content.
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          const Rect.fromLTWH(310, 23, 122, 100),
          const Radius.circular(10),
        ),
        fill,
      );
      canvas.drawLine(const Offset(310, 45), const Offset(432, 45), line);
      for (var i = 0; i < 3; i++) {
        canvas.drawCircle(
          Offset(322.0 + i * 10, 34),
          2.5,
          Paint()..color = ResultPalette.ink,
        );
        canvas.drawLine(
          Offset(330, 62.0 + i * 18),
          Offset(405 - i * 12.0, 62.0 + i * 18),
          line,
        );
      }
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _AnatomyPainter oldDelegate) =>
      category != oldDelegate.category ||
      progress != oldDelegate.progress ||
      account != oldDelegate.account ||
      inputType != oldDelegate.inputType;
}

class ResultWhatIf extends StatefulWidget {
  const ResultWhatIf({required this.exercise, super.key});
  final DiscoveryExercise exercise;
  @override
  State<ResultWhatIf> createState() => _ResultWhatIfState();
}

class _ResultWhatIfState extends State<ResultWhatIf> {
  int _change = 0;

  @override
  void didUpdateWidget(covariant ResultWhatIf oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.exercise != widget.exercise) _change = 0;
  }

  @override
  Widget build(BuildContext context) {
    final account = widget.exercise == DiscoveryExercise.accountKey;
    final website =
        widget.exercise == DiscoveryExercise.website ||
        widget.exercise == DiscoveryExercise.qr;
    final prompt = account
        ? 'Please send your sign-in code.'
        : website
        ? 'Visit school.example.invalid to review a notice.'
        : 'Use the contact details in this message to check the notice.';
    final takeaway = account
        ? 'It sounds different. It still asks for a private code—a possible key to an account.'
        : website
        ? 'The appearance changed. The website address did not. A familiar look does not prove who runs it.'
        : 'The tone changed. The message still chooses who you contact. Check using an app or contact you already trust.';
    return DiscoveryPanel(
      key: const Key('result-what-if'),
      paper: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const Text(
            'Can looks prove trust?',
            style: TextStyle(fontSize: 23, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          const Text(
            'Try changing the appearance of this made-up example. Your analysis stays the same.',
          ),
          const SizedBox(height: 16),
          AnimatedContainer(
            duration: MediaQuery.disableAnimationsOf(context)
                ? Duration.zero
                : const Duration(milliseconds: 300),
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: _change == 2 ? const Color(0xffe3edfc) : Colors.white,
              borderRadius: BorderRadius.circular(_change == 2 ? 4 : 18),
              border: Border.all(color: const Color(0xff9aa7bb)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (_change == 2)
                  const Padding(
                    padding: EdgeInsets.only(bottom: 10),
                    child: Row(
                      children: [
                        Icon(Icons.shield_outlined, color: Color(0xff23559a)),
                        SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            'EXAMPLE SERVICE',
                            style: TextStyle(fontWeight: FontWeight.w800),
                          ),
                        ),
                      ],
                    ),
                  ),
                Text(
                  '${_change == 0
                      ? 'URGENT! '
                      : _change == 1
                      ? 'Whenever you have a moment: '
                      : 'Dear customer, '}$prompt',
                  key: const Key('what-if-message'),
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
              for (final (index, label) in [
                (0, 'Original'),
                (1, 'Remove the rush'),
                (2, 'Make it look official'),
              ])
                ChoiceChip(
                  key: Key('what-if-$index'),
                  labelStyle: ResultPalette.choiceLabel(paper: true),
                  selected: _change == index,
                  label: Text(label),
                  onSelected: (_) => setState(() => _change = index),
                ),
            ],
          ),
          if (_change != 0)
            Padding(
              padding: const EdgeInsets.only(top: 14),
              child: Semantics(
                liveRegion: true,
                child: Text(
                  takeaway,
                  key: const Key('what-if-takeaway'),
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class ResultLessonCard extends StatefulWidget {
  const ResultLessonCard({
    required this.detector,
    this.learningEnabled = const bool.fromEnvironment(
      'ENABLE_V2_LEARNING_STUDIO',
    ),
    super.key,
  });
  final DetectorResultViewData detector;
  final bool learningEnabled;

  @override
  State<ResultLessonCard> createState() => _ResultLessonCardState();
}

class _ResultLessonCardState extends State<ResultLessonCard> {
  late final Future<LearningCatalogSnapshot> _catalog =
      BundledLearningStudioGateway(rootBundle).loadCatalog();

  @override
  Widget build(BuildContext context) {
    final suggestion = suggestResultLesson(widget.detector);
    return FutureBuilder<LearningCatalogSnapshot>(
      future: _catalog,
      builder: (context, snapshot) {
        final lesson = snapshot.data?.catalog.lesson(suggestion.lessonId);
        if (lesson == null ||
            !(ResultLearningLink.maybeOf(context)?.enabled ??
                widget.learningEnabled)) {
          return const SizedBox.shrink();
        }
        return DiscoveryPanel(
          key: const Key('result-recommended-lesson'),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Icon(
                Icons.auto_stories_rounded,
                size: 40,
                color: ResultPalette.yellow,
              ),
              const SizedBox(height: 12),
              const Text(
                'Take this skill with you.',
                style: TextStyle(fontSize: 27, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 8),
              Text(
                lesson.title,
                style: const TextStyle(fontSize: 21, color: ResultPalette.blue),
              ),
              const SizedBox(height: 6),
              Text(suggestion.reason),
              const SizedBox(height: 16),
              FilledButton.icon(
                key: const Key('start-result-lesson'),
                onPressed: () {
                  final link = ResultLearningLink.maybeOf(context);
                  if (link != null) {
                    link.openLesson(lesson.lessonId);
                  } else {
                    Navigator.of(
                      context,
                    ).pushNamed('/learn/lesson/${lesson.lessonId}');
                  }
                },
                icon: const Icon(Icons.arrow_forward),
                label: Text('Try this lesson · ${lesson.estimatedMinutes} min'),
              ),
            ],
          ),
        );
      },
    );
  }
}

/// Uses the shell's guarded navigation; recommendations cannot bypass an unsent-input prompt.
class ResultLearningLink extends InheritedWidget {
  const ResultLearningLink({
    required this.enabled,
    required this.openLesson,
    required super.child,
    super.key,
  });
  final bool enabled;
  final ValueChanged<String> openLesson;
  static ResultLearningLink? maybeOf(BuildContext context) =>
      context.dependOnInheritedWidgetOfExactType<ResultLearningLink>();
  @override
  bool updateShouldNotify(ResultLearningLink oldWidget) =>
      enabled != oldWidget.enabled || openLesson != oldWidget.openLesson;
}
