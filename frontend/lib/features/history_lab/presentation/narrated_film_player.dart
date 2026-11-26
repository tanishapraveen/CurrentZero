import 'dart:async';
import 'package:flutter/material.dart';
import 'package:video_player/video_player.dart';
import '../data/history_film.dart';
import '../data/narrated_manifest.dart';

/// Shared local-media player. No provider calls, autoplay, or progress writes.
class NarratedFilmPlayer extends StatefulWidget {
  const NarratedFilmPlayer({super.key, this.initialManifest});
  final NarratedManifest? initialManifest;
  @override
  State<NarratedFilmPlayer> createState() => _NarratedFilmPlayerState();
}

class _NarratedFilmPlayerState extends State<NarratedFilmPlayer>
    with WidgetsBindingObserver {
  NarratedManifest? _manifest;
  VideoPlayerController? _video;
  String? _error;
  bool _busy = false, _muted = false, _captions = false;
  bool? _reduced;
  bool _routeVisible = true;
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _manifest = widget.initialManifest;
    if (_manifest == null) unawaited(_load());
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    // Pushing a route leaves this widget mounted. Returning never auto-plays.
    _routeVisible = ModalRoute.isCurrentOf(context) ?? true;
    if (!_routeVisible) unawaited(_video?.pause());
  }

  Future<void> _load() async {
    try {
      final m = await NarratedManifest.load();
      if (mounted) setState(() => _manifest = m);
    } on Object {
      if (mounted) {
        setState(() => _error = 'The bundled film files are unavailable.');
      }
    }
  }

  void _changed() {
    if (mounted) {
      setState(() {
        if (_video?.value.hasError ?? false) {
          _error = 'Playback stopped. The transcript remains available.';
        }
      });
    }
  }

  Future<void> _retire(VideoPlayerController? v) async {
    v?.removeListener(_changed);
    try {
      await v?.dispose().timeout(const Duration(seconds: 2));
    } on Object {
      /* Text equivalent must remain usable. */
    }
  }

  Future<void> _play({bool replay = false, Duration? seek}) async {
    if (_busy || _manifest == null) return;
    final reduced = _reduced ?? MediaQuery.disableAnimationsOf(context);
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      var v = _video;
      if (v == null) {
        v = VideoPlayerController.asset(
          '${NarratedManifest.root}iloveyou-narrated-${reduced ? 'reduced' : 'web'}.mp4',
        );
        _video = v;
        v.addListener(_changed);
        await v.initialize().timeout(const Duration(seconds: 15));
        await v.setVolume(_muted ? 0 : 1);
      }
      if (!mounted) return;
      if (replay || v.value.position >= v.value.duration) {
        await v.seekTo(Duration.zero);
      } else if (seek != null) {
        await v.seekTo(seek);
      }
      if (mounted && _routeVisible) await v.play();
    } on Object {
      final failed = _video;
      _video = null;
      unawaited(_retire(failed));
      if (mounted) {
        setState(
          () => _error = 'Video is unavailable. Read the transcript or retry.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _mode(bool value) async {
    if (_busy) return;
    setState(() => _busy = true);
    final old = _video;
    _video = null;
    await _retire(old);
    if (mounted) {
      setState(() {
        _reduced = value;
        _busy = false;
      });
    }
    // Changing mode never starts audio unexpectedly; Play is always explicit.
  }

  Future<void> _sound() async {
    setState(() => _muted = !_muted);
    await _video?.setVolume(_muted ? 0 : 1);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState s) {
    if (s != AppLifecycleState.resumed) unawaited(_video?.pause());
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    unawaited(_retire(_video));
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final m = _manifest, v = _video;
    final reduced = _reduced ?? MediaQuery.disableAnimationsOf(context);
    final playing = v?.value.isPlaying ?? false;
    final seconds = (v?.value.position.inMilliseconds ?? 0) / 1000;
    final caption = m?.captionAt(seconds) ?? '';
    return SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 1200),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  HistoryFilm.title,
                  style: Theme.of(context).textTheme.headlineMedium,
                ),
                const Text(
                  '4:11 · Narrated by Max · Captions and transcript available',
                ),
                const SizedBox(height: 16),
                Semantics(
                  image: true,
                  label:
                      'ILOVEYOU historical film. A full transcript and visual descriptions are below.',
                  child: ExcludeSemantics(
                    child: AspectRatio(
                      aspectRatio: 16 / 9,
                      child: (v?.value.isInitialized ?? false) && _error == null
                          ? VideoPlayer(v!)
                          : Image.asset(
                              '${NarratedManifest.root}poster.jpg',
                              fit: BoxFit.cover,
                              errorBuilder: (_, _, _) => const Center(
                                child: Text('Press Play to watch the story.'),
                              ),
                            ),
                    ),
                  ),
                ),
                if (_captions)
                  ExcludeSemantics(
                    child: Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(12),
                      color: Colors.black,
                      child: Text(
                        caption,
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontSize: 20,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                if (_error != null)
                  Semantics(liveRegion: true, child: Text(_error!)),
                const SizedBox(height: 16),
                if (m != null) ...[
                  Wrap(
                    spacing: 12,
                    runSpacing: 12,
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
                      OutlinedButton(
                        onPressed: _busy ? null : _sound,
                        child: Text(_muted ? 'Sound off' : 'Sound on'),
                      ),
                      OutlinedButton(
                        onPressed: () => setState(() => _captions = !_captions),
                        child: Text(_captions ? 'Captions on' : 'Captions off'),
                      ),
                      Text('${_time(seconds.floor())} / ${_time(m.seconds)}'),
                    ],
                  ),
                  if (v?.value.isInitialized ?? false)
                    VideoProgressIndicator(
                      v!,
                      allowScrubbing: true,
                      padding: const EdgeInsets.symmetric(vertical: 18),
                    ),
                  SwitchListTile(
                    contentPadding: EdgeInsets.zero,
                    title: const Text('Reduced motion'),
                    subtitle: const Text(
                      'Still scenes with the same narration. Press Play after switching.',
                    ),
                    value: reduced,
                    onChanged: _busy ? null : _mode,
                  ),
                  ExpansionTile(
                    title: const Text('Chapters'),
                    children: [
                      for (final c in m.chapters)
                        ListTile(
                          title: Text(c.title),
                          onTap: _busy
                              ? null
                              : () => _play(seek: Duration(seconds: c.start)),
                        ),
                    ],
                  ),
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
                                  style: Theme.of(context).textTheme.titleLarge,
                                ),
                                const Text('Narration'),
                                for (final line in c.lines) Text(line),
                                const SizedBox(height: 8),
                                Text('Visual: ${c.description}'),
                              ],
                            ),
                          ),
                        ),
                      const Text(
                        'The attachment had to be opened and allowed to run. Receiving the email alone was not enough. Visual quantities are illustrative; NASA recovery reflects the May 2000 report.',
                      ),
                    ],
                  ),
                ],
                const SizedBox(height: 16),
                const Text(HistoryFilm.credit),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

String _time(int seconds) =>
    '${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}';
