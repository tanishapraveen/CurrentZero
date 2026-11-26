import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';

import '../../domain/learning_game_models.dart';

/// Keeps the complete message as wrapping text. Interactive phrases are
/// selectable by pointer or Tab + Enter/Space, never destination links.
/// Screen readers use the complete message and adjacent standard choice list.
class InspectableMessage extends StatefulWidget {
  const InspectableMessage({
    required this.text,
    required this.options,
    required this.selected,
    required this.correct,
    required this.evaluated,
    required this.onSelect,
    super.key,
  });

  final String text;
  final List<LearningGameOption> options;
  final Set<String> selected;
  final Set<String> correct;
  final bool evaluated;
  final ValueChanged<String> onSelect;

  @override
  State<InspectableMessage> createState() => _InspectableMessageState();
}

class _InspectableMessageState extends State<InspectableMessage> {
  final _textKey = GlobalKey();
  final _focus = <String, FocusNode>{};
  final _taps = <String, TapGestureRecognizer>{};
  final _ranges = <String, TextSelection>{};

  @override
  void dispose() {
    for (final node in _focus.values) {
      node.dispose();
    }
    for (final tap in _taps.values) {
      tap.dispose();
    }
    super.dispose();
  }

  void _reveal(String id) {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || !_focus[id]!.hasPrimaryFocus) return;
      final paragraph = _textKey.currentContext?.findRenderObject();
      final range = _ranges[id];
      if (paragraph is! RenderParagraph || range == null) return;
      final boxes = paragraph.getBoxesForSelection(range);
      if (boxes.isEmpty) return;
      // Reveal the focused words rather than the top of a long paragraph.
      final viewport = RenderAbstractViewport.maybeOf(paragraph);
      final scroll = Scrollable.maybeOf(context);
      if (viewport == null || scroll == null) return;
      final target = viewport
          .getOffsetToReveal(paragraph, 0.4, rect: boxes.first.toRect())
          .offset;
      scroll.position.jumpTo(
        target.clamp(
          scroll.position.minScrollExtent,
          scroll.position.maxScrollExtent,
        ),
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    final options =
        widget.options
            .where((option) => widget.text.contains(option.label))
            .toList()
          ..sort(
            (a, b) => widget.text
                .indexOf(a.label)
                .compareTo(widget.text.indexOf(b.label)),
          );
    final spans = <InlineSpan>[];
    var cursor = 0;
    var renderedLength = 0;
    _ranges.clear();
    for (final option in options) {
      final start = widget.text.indexOf(option.label);
      assert(start >= cursor, 'Inspectable phrases must not overlap');
      final before = widget.text.substring(cursor, start);
      spans.add(TextSpan(text: before));
      renderedLength += before.length;
      final node = _focus.putIfAbsent(
        option.id,
        () => FocusNode(debugLabel: option.id),
      );
      final tap = _taps.putIfAbsent(option.id, TapGestureRecognizer.new);
      tap.onTap = widget.evaluated ? null : () => widget.onSelect(option.id);
      final selected = widget.selected.contains(option.id);
      final correct = widget.correct.contains(option.id);
      final color = widget.evaluated
          ? correct
                ? selected
                      ? const Color(0xff226342)
                      : const Color(0xff9c3026)
                : selected
                ? const Color(0xff775200)
                : const Color(0xff202a38)
          : const Color(0xff174a96);
      final marker = widget.evaluated
          ? correct
                ? selected
                      ? '✓ '
                      : '! '
                : selected
                ? '? '
                : ''
          : selected
          ? '• '
          : '';
      final status = widget.evaluated
          ? correct
                ? selected
                      ? 'Correctly found'
                      : 'Missed warning clue'
                : selected
                ? 'Not a warning clue here'
                : 'Ordinary context here'
          : selected
          ? 'Marked; activate to unmark'
          : 'Activate to mark';
      _ranges[option.id] = TextSelection(
        baseOffset: renderedLength,
        extentOffset: renderedLength + marker.length + option.label.length,
      );
      spans.add(
        TextSpan(
          text: '$marker${option.label}',
          semanticsLabel: '${option.label}. $status. ',
          recognizer: widget.evaluated ? null : tap,
          mouseCursor: widget.evaluated
              ? MouseCursor.defer
              : SystemMouseCursors.click,
          style: TextStyle(
            color: color,
            backgroundColor: node.hasPrimaryFocus
                ? const Color(0xffc5dcff)
                : selected || (widget.evaluated && correct)
                ? color.withValues(alpha: 0.12)
                : Colors.transparent,
            decoration: TextDecoration.underline,
            decorationStyle: node.hasPrimaryFocus
                ? TextDecorationStyle.double
                : TextDecorationStyle.solid,
            decorationColor: color,
            fontWeight: selected || node.hasPrimaryFocus
                ? FontWeight.w700
                : FontWeight.w500,
          ),
        ),
      );
      renderedLength += marker.length + option.label.length;
      cursor = start + option.label.length;
    }
    spans.add(TextSpan(text: widget.text.substring(cursor)));
    Widget content = Text.rich(
      TextSpan(children: spans),
      key: _textKey,
      style: const TextStyle(
        color: Color(0xff202a38),
        fontSize: 17,
        height: 1.8,
      ),
    );
    // Nested nonvisual focus targets keep Tab order identical to reading order.
    for (final option in options.reversed) {
      final node = _focus[option.id]!;
      content = Focus(
        key: Key('scene-region-${option.id}'),
        focusNode: node,
        includeSemantics: false,
        canRequestFocus: !widget.evaluated,
        onFocusChange: (_) {
          setState(() {});
          if (node.hasPrimaryFocus) _reveal(option.id);
        },
        onKeyEvent: (_, event) {
          if (!node.hasPrimaryFocus ||
              widget.evaluated ||
              event is! KeyDownEvent) {
            return KeyEventResult.ignored;
          }
          if (event.logicalKey == LogicalKeyboardKey.enter ||
              event.logicalKey == LogicalKeyboardKey.space) {
            widget.onSelect(option.id);
            return KeyEventResult.handled;
          }
          return KeyEventResult.ignored;
        },
        child: content,
      );
    }
    // A wrapped tappable TextSpan becomes one rectangular Web semantics target.
    // That rectangle can cover OTHER phrases on the intervening line, stealing
    // their mouse clicks. Keep glyph-level pointer hit testing, but expose the
    // message as read-only text; the adjacent checkbox list supplies accessible
    // named, checked controls without overlapping browser hit regions.
    return Semantics(
      container: true,
      label: widget.text,
      child: ExcludeSemantics(child: content),
    );
  }
}
