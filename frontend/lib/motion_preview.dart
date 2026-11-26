import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'features/learning_studio/presentation/motion_study/walk_phone_motion.dart';
import 'features/learning_studio/presentation/motion_study/walk_phone_painter.dart';

/// Standalone visual acceptance entrypoint. Not imported by the product router;
/// no API client, auth, game scoring, analytics, or persistence is initialized.
void main() => runApp(const MotionPreviewApp());

class MotionPreviewApp extends StatelessWidget {
  const MotionPreviewApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Character movement preview',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      brightness: Brightness.dark,
      colorScheme: ColorScheme.fromSeed(
        seedColor: const Color(0xff85c4d9),
        brightness: Brightness.dark,
      ),
      scaffoldBackgroundColor: const Color(0xff111820),
      useMaterial3: true,
    ),
    home: const MotionPreviewPage(),
  );
}

class MotionPreviewPage extends StatefulWidget {
  const MotionPreviewPage({super.key});

  @override
  State<MotionPreviewPage> createState() => _MotionPreviewPageState();
}

class _MotionPreviewPageState extends State<MotionPreviewPage>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: Duration(milliseconds: (motionStudyDuration * 1000).round()),
  );
  bool _started = false;
  bool _reduced = false;
  bool _slow = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final reduced = MediaQuery.disableAnimationsOf(context);
    if (!_started || reduced != _reduced) {
      _started = true;
      _reduced = reduced;
      if (reduced) {
        _motion.stop();
      } else {
        _motion.forward();
      }
    }
  }

  @override
  void dispose() {
    _motion.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 1000),
            child: AnimatedBuilder(
              animation: _motion,
              builder: (context, _) {
                final frame = WalkPhoneFrame.at(
                  _motion.value * motionStudyDuration,
                );
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Text(
                      'Movement preview',
                      style: TextStyle(
                        fontSize: 26,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Walk. Stop. Take out the phone. Look at the screen.',
                      style: TextStyle(color: Color(0xffc0cbd5)),
                    ),
                    const SizedBox(height: 18),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(16),
                      child: LayoutBuilder(
                        builder: (context, constraints) => SizedBox(
                          height: math.min(
                            constraints.maxWidth * 470 / 760,
                            math.max(
                              210,
                              MediaQuery.sizeOf(context).height - 280,
                            ),
                          ),
                          child: Semantics(
                            label: frame.description,
                            image: true,
                            child: CustomPaint(
                              key: const Key('motion-study-canvas'),
                              painter: WalkPhonePainter(frame),
                            ),
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            frame.stage,
                            key: const Key('motion-stage'),
                            style: const TextStyle(fontWeight: FontWeight.w600),
                          ),
                        ),
                        Text(
                          '${frame.seconds.toStringAsFixed(1)} / $motionStudyDuration s',
                          style: const TextStyle(color: Color(0xffb3c0ca)),
                        ),
                      ],
                    ),
                    Slider(
                      key: const Key('motion-scrubber'),
                      value: _motion.value,
                      semanticFormatterCallback: (v) =>
                          '${(v * motionStudyDuration).toStringAsFixed(1)} seconds',
                      onChanged: (value) {
                        _motion.stop();
                        _motion.value = value;
                      },
                    ),
                    Wrap(
                      spacing: 12,
                      runSpacing: 8,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        if (!_reduced)
                          FilledButton.icon(
                            key: const Key('motion-play'),
                            onPressed: () => setState(() {
                              if (_motion.isAnimating) {
                                _motion.stop();
                              } else {
                                _motion.forward(
                                  from: _motion.value == 1 ? 0 : _motion.value,
                                );
                              }
                            }),
                            icon: Icon(
                              _motion.isAnimating
                                  ? Icons.pause
                                  : Icons.play_arrow,
                            ),
                            label: Text(
                              _motion.isAnimating
                                  ? 'Pause'
                                  : _motion.value == 1
                                  ? 'Replay'
                                  : 'Play',
                            ),
                          ),
                        if (!_reduced)
                          FilterChip(
                            label: const Text('Half speed'),
                            selected: _slow,
                            onSelected: (value) => setState(() {
                              final playing = _motion.isAnimating;
                              _slow = value;
                              _motion.duration = Duration(
                                milliseconds:
                                    (motionStudyDuration *
                                            (value ? 2000 : 1000))
                                        .round(),
                              );
                              if (playing) _motion.forward();
                            }),
                          ),
                        for (final step in [
                          ('Walk', 1.3),
                          ('Stop', 5.3),
                          ('Pocket', 6.5),
                          ('Read', 10.5),
                        ])
                          OutlinedButton(
                            onPressed: () => setState(() {
                              _motion.stop();
                              _motion.value =
                                  motionPlaybackTime(step.$2) /
                                  motionStudyDuration;
                            }),
                            child: Text(step.$1),
                          ),
                      ],
                    ),
                    if (_reduced)
                      const Padding(
                        padding: EdgeInsets.only(top: 12),
                        child: Text(
                          'Reduced motion: use the scene buttons or slider to inspect still frames.',
                        ),
                      ),
                    const SizedBox(height: 14),
                    const Text(
                      'Character study only · not yet applied to the games',
                      style: TextStyle(fontSize: 12, color: Color(0xffa4b3bf)),
                    ),
                  ],
                );
              },
            ),
          ),
        ),
      ),
    ),
  );
}
