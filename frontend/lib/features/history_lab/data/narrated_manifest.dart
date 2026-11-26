import 'dart:convert';
import 'package:flutter/services.dart';

class NarratedChapter {
  const NarratedChapter(
    this.title,
    this.start,
    this.end,
    this.description,
    this.lines,
  );
  final String title, description;
  final int start, end;
  final List<String> lines;
}

class NarratedCue {
  const NarratedCue(this.text, this.start, this.end);
  final String text;
  final double start, end;
}

/// Bundled media only. No provider, account, network API or submitted user data.
class NarratedManifest {
  const NarratedManifest(this.seconds, this.chapters, this.cues);
  static const root = 'assets/history_lab/narrated/';
  final int seconds;
  final List<NarratedChapter> chapters;
  final List<NarratedCue> cues;
  static Future<NarratedManifest> load() async =>
      parse(await rootBundle.loadString('${root}manifest.json'));
  static NarratedManifest parse(String source) {
    final data = jsonDecode(source) as Map<String, dynamic>;
    if (data['schema_version'] != 'history-narrated-review-1.0.0' ||
        data['film_version'] != 'iloveyou-narrated-1.0.0' ||
        data['duration_seconds'] != 251) {
      throw const FormatException('Unexpected narrated film');
    }
    final chapters = <NarratedChapter>[];
    var last = 0;
    for (final raw in data['chapters'] as List<dynamic>) {
      final c = raw as Map<String, dynamic>;
      final start = c['start'] as int, end = c['end'] as int;
      final lines = (c['narration'] as List<dynamic>).cast<String>();
      final title = c['title'] as String,
          description = c['description'] as String;
      if (start != last ||
          end <= start ||
          end > 251 ||
          lines.isEmpty ||
          lines.any((s) => s.trim().isEmpty) ||
          title.isEmpty ||
          description.isEmpty) {
        throw const FormatException('Incomplete narrated chapter');
      }
      chapters.add(
        NarratedChapter(
          title,
          start,
          end,
          description,
          List.unmodifiable(lines),
        ),
      );
      last = end;
    }
    if (chapters.length != 19 ||
        last != 251 ||
        chapters.fold<int>(0, (n, c) => n + c.lines.length) != 48) {
      throw const FormatException('Incomplete narrated film');
    }
    final cues = <NarratedCue>[];
    var cueEnd = 0.0;
    for (final raw in data['captions'] as List<dynamic>) {
      final c = raw as Map<String, dynamic>;
      final start = (c['start'] as num).toDouble(),
          end = (c['end'] as num).toDouble();
      final text = c['text'] as String;
      if (!start.isFinite ||
          !end.isFinite ||
          start < cueEnd ||
          end <= start ||
          end > 251 ||
          text.trim().isEmpty ||
          text.length > 100) {
        throw const FormatException('Invalid caption timing');
      }
      cues.add(NarratedCue(text, start, end));
      cueEnd = end;
    }
    if (cues.isEmpty ||
        cues.map((c) => c.text.replaceAll('\n', ' ')).join(' ') !=
            chapters.expand((c) => c.lines).join(' ')) {
      throw const FormatException('Caption text must match locked narration');
    }
    return NarratedManifest(
      251,
      List.unmodifiable(chapters),
      List.unmodifiable(cues),
    );
  }

  String captionAt(double seconds) {
    for (final c in cues) {
      if (seconds >= c.start && seconds < c.end) return c.text;
    }
    return '';
  }
}
