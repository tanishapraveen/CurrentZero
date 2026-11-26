import 'dart:async';
import 'package:flutter/material.dart';
import 'package:video_player/video_player.dart';
import 'features/history_lab/data/cinematic_review_manifest.dart';

/// Isolated Flutter media acceptance harness; no account, detector or product route.
void main() => runApp(
  MaterialApp(
    title: 'History Lab — final film review',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      fontFamilyFallback: const ['HistorySymbols'],
      scaffoldBackgroundColor: const Color(0xff071820),
      colorSchemeSeed: const Color(0xff87baaf),
    ),
    home: const CinematicReviewPage(),
  ),
);

class CinematicReviewPage extends StatefulWidget {
  const CinematicReviewPage({super.key, this.initialManifest});
  final CinematicReviewManifest? initialManifest;
  @override
  State<CinematicReviewPage> createState() => _CinematicReviewPageState();
}

class _CinematicReviewPageState extends State<CinematicReviewPage>
    with WidgetsBindingObserver {
  CinematicReviewManifest? _manifest;
  VideoPlayerController? _video;
  String? _error;
  bool _busy = false;
  bool? _reduced;
  int _index = 0;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _manifest = widget.initialManifest;
    if (_manifest == null) unawaited(_load());
  }

  Future<void> _load() async {
    try {
      final m = await CinematicReviewManifest.load();
      if (mounted) setState(() => _manifest = m);
    } on Object {
      if (mounted) {
        setState(() => _error = 'The local review server is unavailable.');
      }
    }
  }

  void _changed() {
    if (mounted) {
      setState(() {
        if (_video?.value.hasError ?? false) {
          _error =
              'Playback stopped. The transcript and still scenes remain available.';
        }
      });
    }
  }

  Future<void> _play({bool replay = false}) async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      var v = _video;
      if (v == null) {
        v = VideoPlayerController.networkUrl(
          CinematicReviewManifest.resource('iloveyou-cinematic-web.mp4'),
        );
        _video = v;
        v.addListener(_changed);
        await v.initialize().timeout(const Duration(seconds: 15));
        await v.setVolume(0);
      }
      if (!mounted) return;
      if (replay || v.value.position >= v.value.duration) {
        await v.seekTo(Duration.zero);
      }
      if (!mounted) return;
      if (!(_reduced ?? MediaQuery.disableAnimationsOf(context))) {
        await v.play();
      }
    } on Object {
      final failed = _video;
      _video = null;
      failed?.removeListener(_changed);
      if (failed != null) unawaited(_retire(failed));
      if (mounted) {
        setState(
          () => _error =
              'Video is unavailable. Use the transcript or still scenes, or retry.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _retire(VideoPlayerController v) async {
    try {
      await v.dispose().timeout(const Duration(seconds: 2));
    } on Object {
      /* A failed decoder must not block the text equivalent. */
    }
  }

  Future<void> _mode(bool value) async {
    await _video?.pause();
    if (mounted) {
      setState(() {
        _reduced = value;
        _index =
            _manifest?.chapterAt(_video?.value.position.inSeconds ?? 0) ?? 0;
      });
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState s) {
    if (s != AppLifecycleState.resumed) unawaited(_video?.pause());
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    final v = _video;
    v?.removeListener(_changed);
    if (v != null) unawaited(_retire(v));
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final m = _manifest, v = _video;
    final reduced = _reduced ?? MediaQuery.disableAnimationsOf(context);
    final playing = v?.value.isPlaying ?? false;
    final index = reduced
        ? _index
        : m?.chapterAt(v?.value.position.inSeconds ?? 0) ?? 0;
    final chapter = m?.chapters[index];
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 1200),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'ILOVEYOU · 2000',
                    style: Theme.of(context).textTheme.headlineMedium,
                  ),
                  const Text('4:12 · Silent film · Final owner review'),
                  const SizedBox(height: 16),
                  Semantics(
                    image: true,
                    label: chapter?.description ?? 'ILOVEYOU historical film',
                    child: ExcludeSemantics(
                      child: AspectRatio(
                        aspectRatio: 16 / 9,
                        child:
                            !reduced &&
                                (v?.value.isInitialized ?? false) &&
                                _error == null
                            ? VideoPlayer(v!)
                            : chapter != null
                            ? Image.network(
                                CinematicReviewManifest.resource(
                                  chapter.still,
                                ).toString(),
                                fit: BoxFit.contain,
                                errorBuilder: (_, _, _) => const Center(
                                  child: Text(
                                    'Read the scene description below.',
                                  ),
                                ),
                              )
                            : const Center(child: CircularProgressIndicator()),
                      ),
                    ),
                  ),
                  if (_error != null)
                    Semantics(liveRegion: true, child: Text(_error!)),
                  const SizedBox(height: 16),
                  if (m != null) ...[
                    if (!reduced)
                      Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          FilledButton(
                            onPressed: _busy
                                ? null
                                : playing
                                ? () => v!.pause()
                                : () => _play(),
                            child: Text(
                              _busy
                                  ? 'Loading…'
                                  : playing
                                  ? 'Pause'
                                  : 'Play',
                            ),
                          ),
                          OutlinedButton(
                            onPressed: _busy ? null : () => _play(replay: true),
                            child: const Text('Replay'),
                          ),
                          Text(
                            '${v?.value.position.inSeconds ?? 0} / 252 seconds',
                          ),
                        ],
                      ),
                    if (!reduced && (v?.value.isInitialized ?? false))
                      VideoProgressIndicator(
                        v!,
                        allowScrubbing: true,
                        padding: const EdgeInsets.symmetric(vertical: 18),
                        colors: const VideoProgressColors(
                          playedColor: Color(0xff87baaf),
                        ),
                      ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Reduced motion'),
                      subtitle: const Text(
                        'Still scenes with the complete film text, at your pace.',
                      ),
                      value: reduced,
                      onChanged: _busy ? null : _mode,
                    ),
                    if (reduced) ...[
                      Text(
                        chapter!.title,
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                      for (final line in chapter.copy)
                        Padding(
                          padding: const EdgeInsets.only(top: 10),
                          child: Text(
                            line,
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                        ),
                      const SizedBox(height: 12),
                      Text(chapter.description),
                      const SizedBox(height: 12),
                      Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: [
                          OutlinedButton(
                            onPressed: _index == 0
                                ? null
                                : () => setState(() => _index--),
                            child: const Text('Previous scene'),
                          ),
                          FilledButton(
                            onPressed: _index == 18
                                ? null
                                : () => setState(() => _index++),
                            child: const Text('Next scene'),
                          ),
                          Text('${_index + 1} of 19'),
                        ],
                      ),
                    ],
                    ExpansionTile(
                      title: const Text(
                        'Full transcript and visual descriptions',
                      ),
                      children: [
                        for (final c in m.chapters)
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            child: Align(
                              alignment: Alignment.centerLeft,
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    c.title,
                                    style: Theme.of(
                                      context,
                                    ).textTheme.titleLarge,
                                  ),
                                  for (final line in c.copy) Text(line),
                                  const SizedBox(height: 8),
                                  Text(c.description),
                                ],
                              ),
                            ),
                          ),
                        const Text(
                          'The attachment had to be opened and allowed to run; receiving the email alone was not enough. Map positions, envelope counts and file tiles are illustrative. NASA recovery reflects the May 2000 report, not proof of permanent loss.',
                        ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
