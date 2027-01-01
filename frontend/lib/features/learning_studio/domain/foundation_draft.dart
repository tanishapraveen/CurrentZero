/// Local state for one unfinished exercise. No credentials, personal input
/// or message content are collected. Only the catalog check is scored.
final class FoundationDraft {
  int stage = 0;
  int? selected;
  int? risk;
  int? confidence;
  final Set<int> picked = {};
  String? response;
  String? hint;
  bool showOriginal = false;
}
