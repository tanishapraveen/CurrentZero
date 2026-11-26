import 'dart:convert';
import 'package:http/http.dart' as http;

/// Local-only review boundary. Not a product route, analysis endpoint or URL fetcher.
const cinematicReviewBase = String.fromEnvironment(
  'HISTORY_CINEMATIC_REVIEW_BASE',
  defaultValue: 'http://127.0.0.1:7386/',
);

class CinematicReviewChapter {
  const CinematicReviewChapter(
    this.title,
    this.start,
    this.end,
    this.still,
    this.description,
    this.copy,
  );
  final String title, still, description;
  final int start, end;
  final List<String> copy;
}

class CinematicReviewManifest {
  const CinematicReviewManifest(this.chapters);
  final List<CinematicReviewChapter> chapters;
  static const seconds = 252;

  static Uri resource(String file) {
    final base = Uri.parse(cinematicReviewBase);
    if (base.scheme != 'http' ||
        !['127.0.0.1', 'localhost'].contains(base.host) ||
        base.userInfo.isNotEmpty ||
        base.path != '/' ||
        base.hasQuery ||
        base.hasFragment ||
        !RegExp(r'^[a-zA-Z0-9-]+\.(json|mp4|jpg)$').hasMatch(file)) {
      throw const FormatException(
        'Review media must be a local bounded resource',
      );
    }
    return base.resolve(file);
  }

  static Future<CinematicReviewManifest> load() async {
    final response = await http
        .get(resource('manifest.json'))
        .timeout(const Duration(seconds: 10));
    if (response.statusCode != 200) {
      throw const FormatException('Review manifest unavailable');
    }
    return parse(response.body);
  }

  static CinematicReviewManifest parse(String source) {
    final data = jsonDecode(source) as Map<String, dynamic>;
    if (data['schema_version'] != 'history-cinematic-review-1.0.0' ||
        data['duration_seconds'] != seconds) {
      throw const FormatException('Unexpected film manifest');
    }
    final chapters = <CinematicReviewChapter>[];
    var end = 0;
    for (final raw in data['chapters'] as List<dynamic>) {
      final row = raw as Map<String, dynamic>;
      final start = row['start'] as int;
      final next = row['end'] as int;
      final still = row['still_file'] as String;
      final copy = (row['beats'] as List<dynamic>)
          .map((b) => (b as Map<String, dynamic>)['text'] as String)
          .toList();
      final title = row['title'] as String,
          description = row['description'] as String;
      if (start != end ||
          next <= start ||
          next > seconds ||
          !RegExp(r'^still-(0[1-9]|1[0-9])\.jpg$').hasMatch(still) ||
          copy.isEmpty ||
          copy.any((s) => s.trim().isEmpty) ||
          title.isEmpty ||
          description.isEmpty) {
        throw const FormatException('Incomplete film chapter');
      }
      chapters.add(
        CinematicReviewChapter(
          title,
          start,
          next,
          still,
          description,
          List.unmodifiable(copy),
        ),
      );
      end = next;
    }
    if (chapters.length != 19 ||
        end != seconds ||
        chapters.fold<int>(0, (sum, c) => sum + c.copy.length) != 43) {
      throw const FormatException('Incomplete film');
    }
    return CinematicReviewManifest(List.unmodifiable(chapters));
  }

  int chapterAt(int second) {
    final found = chapters.indexWhere((c) => second < c.end);
    return found < 0 ? chapters.length - 1 : found;
  }
}
