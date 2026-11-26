import 'dart:async';

import 'package:flutter/material.dart';
import 'package:video_player/video_player.dart';

import '../data/spike_manifest.dart';

class HistoryMotionPreviewPage extends StatefulWidget {
  const HistoryMotionPreviewPage({super.key});

  @override
  State<HistoryMotionPreviewPage> createState() =>
      _HistoryMotionPreviewPageState();
}

class _HistoryMotionPreviewPageState extends State<HistoryMotionPreviewPage>
    with WidgetsBindingObserver {
  SpikeManifest? _manifest;
  VideoPlayerController? _video;
  bool? _reduced;
  bool _loading = false;
  String? _error;
  int _stillIndex = 0;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    unawaited(_loadManifest());
  }

  Future<void> _loadManifest() async {
    try {
      final manifest = await SpikeManifest.load();
      if (mounted) setState(() => _manifest = manifest);
    } on Object {
      if (mounted) {
        setState(() => _error = 'The preview files could not be loaded.');
      }
    }
  }

  Future<void> _play({bool replay = false}) async {
    if (_loading) return;
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      var video = _video;
      if (video == null) {
        video = VideoPlayerController.asset(SpikeManifest.videoAsset);
        _video = video;
        video.addListener(_onVideo);
        await video.initialize().timeout(const Duration(seconds: 12));
        await video.setVolume(0);
      }
      if (!mounted) return;
      if (replay ||
          video.value.position.inMilliseconds >= SpikeManifest.durationMs) {
        await video.seekTo(Duration.zero);
      } else if (_reduced ?? MediaQuery.disableAnimationsOf(context)) {
        return;
      }
      await video.play();
    } on Object {
      final failed = _video;
      _video = null;
      failed?.removeListener(_onVideo);
      // A platform creation failure can leave the plugin's creation future
      // unresolved. Cleanup must not indefinitely hide the helpful error.
      if (failed != null) unawaited(_retire(failed));
      if (mounted) {
        setState(
          () => _error =
              'Video playback is unavailable. Try again or read the illustrated transcript below.',
        );
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _retire(VideoPlayerController video) async {
    try {
      await video.dispose().timeout(const Duration(seconds: 2));
    } on Object {
      // No platform ID exists when creation fails. Never expose native errors.
    }
  }

  void _onVideo() {
    if (!mounted) return;
    final value = _video?.value;
    if (value?.hasError ?? false) {
      setState(
        () => _error =
            'Video playback stopped. The transcript and still frames remain available.',
      );
    } else {
      setState(() {});
    }
  }

  Future<void> _setReduced(bool enabled) async {
    final video = _video;
    if (video != null) {
      await video.pause();
      _stillIndex = _manifest!.cueAt(video.value.position.inMilliseconds);
    }
    if (mounted) setState(() => _reduced = enabled);
  }

  Future<void> _showStill(int index) async {
    setState(() => _stillIndex = index);
    final video = _video;
    if (video?.value.isInitialized ?? false) {
      await video!.seekTo(
        Duration(milliseconds: _manifest!.cues[index].startMs),
      );
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state != AppLifecycleState.resumed) unawaited(_video?.pause());
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _video?.removeListener(_onVideo);
    final video = _video;
    if (video != null) unawaited(_retire(video));
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final manifest = _manifest;
    final reduced = _reduced ?? MediaQuery.disableAnimationsOf(context);
    final value = _video?.value;
    final initialized = value?.isInitialized ?? false;
    final playing = value?.isPlaying ?? false;
    final position = value?.position.inMilliseconds ?? 0;
    final cueIndex = reduced ? _stillIndex : manifest?.cueAt(position) ?? 0;
    final cue = manifest?.cues[cueIndex];
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 24),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 1160),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'History Lab',
                    style: Theme.of(context).textTheme.headlineMedium,
                  ),
                  const SizedBox(height: 6),
                  const Text(
                    'How one email spread around the world • 24-second preview',
                  ),
                  const SizedBox(height: 20),
                  Semantics(
                    label:
                        'Historical reconstruction: one inbox becomes many. Email pictures pop up across a world map, then fade away. We return to the original unopened email. The pictures show the idea of spread, not exact places, numbers or timing.',
                    image: true,
                    child: ExcludeSemantics(
                      child: AspectRatio(
                        aspectRatio: 16 / 9,
                        child: !reduced && initialized && _error == null
                            ? VideoPlayer(_video!)
                            : cue == null
                            ? const Center(child: CircularProgressIndicator())
                            : Image.asset(
                                cue.still,
                                fit: BoxFit.contain,
                                errorBuilder: (_, _, _) => const Center(
                                  child: Text(
                                    'Still frame unavailable. Read the transcript below.',
                                  ),
                                ),
                              ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  if (_error != null)
                    Semantics(liveRegion: true, child: Text(_error!)),
                  if (manifest != null) ...[
                    Text(
                      cue!.caption,
                      key: const Key('history-caption'),
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 8),
                    Text(cue.description),
                    const SizedBox(height: 16),
                    if (!reduced)
                      Wrap(
                        spacing: 12,
                        runSpacing: 10,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          FilledButton.icon(
                            onPressed: _loading
                                ? null
                                : playing
                                ? () => _video!.pause()
                                : () => _play(),
                            icon: Icon(
                              playing ? Icons.pause : Icons.play_arrow,
                            ),
                            label: Text(
                              _loading
                                  ? 'Loading video…'
                                  : playing
                                  ? 'Pause'
                                  : _error != null
                                  ? 'Retry video'
                                  : 'Play',
                            ),
                          ),
                          OutlinedButton.icon(
                            onPressed: _loading
                                ? null
                                : () => _play(replay: true),
                            icon: const Icon(Icons.replay),
                            label: const Text('Replay'),
                          ),
                          Text('${(position / 1000).floor()} / 24 seconds'),
                        ],
                      ),
                    SwitchListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Reduced motion'),
                      subtitle: const Text(
                        'Six still frames, at your own pace.',
                      ),
                      value: reduced,
                      onChanged: _loading
                          ? null
                          : (enabled) => _setReduced(enabled),
                    ),
                    if (reduced)
                      Wrap(
                        spacing: 12,
                        runSpacing: 10,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          OutlinedButton(
                            onPressed: _stillIndex == 0
                                ? null
                                : () => _showStill(_stillIndex - 1),
                            child: const Text('Previous frame'),
                          ),
                          FilledButton(
                            onPressed: _stillIndex == 5
                                ? null
                                : () => _showStill(_stillIndex + 1),
                            child: const Text('Next frame'),
                          ),
                          Text('Frame ${_stillIndex + 1} of 6'),
                        ],
                      ),
                    const SizedBox(height: 14),
                    ExpansionTile(
                      tilePadding: EdgeInsets.zero,
                      title: const Text('Read the transcript'),
                      children: [
                        for (var i = 0; i < manifest.cues.length; i++)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 18),
                            child: Align(
                              alignment: Alignment.centerLeft,
                              child: Text(
                                '${i + 1}. ${manifest.cues[i].caption}\n${manifest.cues[i].description}',
                              ),
                            ),
                          ),
                        const Padding(
                          padding: EdgeInsets.only(bottom: 16),
                          child: Text(
                            'Getting the email did not infect a computer by itself. Its attached file had to be opened and run. Not everyone who received it was infected. This preview stops before the full explanation.',
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    const Text(
                      'An illustrated story, not a real recording. No files are opened and nothing is sent. Your place is not saved in this preview.',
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
