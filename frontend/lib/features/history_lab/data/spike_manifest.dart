import 'dart:convert';

import 'package:flutter/services.dart';

class HistoryCue {
  const HistoryCue({
    required this.startMs,
    required this.endMs,
    required this.caption,
    required this.description,
    required this.still,
  });

  final int startMs;
  final int endMs;
  final String caption;
  final String description;
  final String still;
}

class SpikeManifest {
  const SpikeManifest(this.cues);

  static const assetRoot = 'assets/history_lab/spike/';
  static const videoAsset = '${assetRoot}history-spike.mp4';
  static const durationMs = 24000;
  final List<HistoryCue> cues;

  static Future<SpikeManifest> load() async =>
      parse(await rootBundle.loadString('${assetRoot}manifest.json'));

  static SpikeManifest parse(String source) {
    final data = jsonDecode(source) as Map<String, dynamic>;
    if (data['schema_version'] != 'history-motion-spike-1.0.0' ||
        data['duration_ms'] != durationMs) {
      throw const FormatException('Unsupported preview manifest');
    }
    final raw = data['cues'] as List<dynamic>;
    final cues = <HistoryCue>[];
    var previousEnd = 0;
    for (final item in raw) {
      final row = item as Map<String, dynamic>;
      final start = row['start_ms'] as int;
      final end = row['end_ms'] as int;
      final still = row['still'] as String;
      final caption = row['caption'] as String;
      final description = row['description'] as String;
      if (start != previousEnd ||
          end <= start ||
          end > durationMs ||
          !RegExp(r'^still-0[1-6]\.jpg$').hasMatch(still) ||
          caption.isEmpty ||
          description.isEmpty) {
        throw const FormatException('Invalid bounded preview cue');
      }
      cues.add(
        HistoryCue(
          startMs: start,
          endMs: end,
          caption: caption,
          description: description,
          still: '$assetRoot$still',
        ),
      );
      previousEnd = end;
    }
    if (cues.length != 6 || previousEnd != durationMs) {
      throw const FormatException('Incomplete preview sequence');
    }
    return SpikeManifest(List.unmodifiable(cues));
  }

  int cueAt(int milliseconds) {
    for (var i = 0; i < cues.length; i++) {
      if (milliseconds < cues[i].endMs) return i;
    }
    return cues.length - 1;
  }
}
