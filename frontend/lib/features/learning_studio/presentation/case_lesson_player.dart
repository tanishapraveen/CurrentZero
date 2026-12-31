import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'case_cat.dart';
import 'case_plans.dart';

/// Only the catalog check and lesson completion use the progress gateway.
/// Once recorded, the first response is never overwritten by guided practice.
class CaseLessonPlayer extends StatefulWidget {
  const CaseLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onNavigate,
    super.key,
  });

  final LearningLesson lesson;
  final LearningStudioController controller;
  final ValueChanged<String> onNavigate;

  @override
  State<CaseLessonPlayer> createState() => _CaseLessonPlayerState();
}

class _CaseLessonPlayerState extends State<CaseLessonPlayer> {
  final _scroll = ScrollController();
  final _focus = FocusNode(skipTraversal: true);
  final _feedback = GlobalKey();
  int _index = 0;
  bool _review = false;
  bool _done = false;
  bool _saving = false;
  String? _receipt;
  CaseChoice? _choice;

  CasePlan get _plan => casePlans[widget.lesson.lessonId]!;
  LearningComponent get _check => widget.lesson.components.singleWhere(
    (c) => c.kind == LearningComponentKind.knowledgeCheck,
  );
  bool get _atCheck => _index == _plan.practice.length;
  bool get _atReview => _index > _plan.practice.length;
  CaseStep get _step {
    if (_atReview) return _plan.review;
    if (_atCheck) return _plan.check(_check);
    return _plan.practice[_index];
  }
  bool get _solved => _choice?.id == _step.correct;
  bool get _last => _atReview || (_atCheck && !_review);
  bool get _completed =>
      widget.controller.completedLessonIds.contains(widget.lesson.lessonId);

  @override
  void initState() {
    super.initState();
    final saved = widget.controller.casePositions[widget.lesson.lessonId];
    if (!_completed && saved != null) {
      _index = saved.step;
      _review = saved.review;
    }
    _rememberStep();
  }

  void _rememberStep() {
    if (_completed) return;
    final positions = widget.controller.casePositions;
    final id = widget.lesson.lessonId;
    positions.remove(id);
    positions[id] = (step: _index, review: _review);
  }

  @override
  void dispose() {
    _scroll.dispose();
    _focus.dispose();
    super.dispose();
  }

  void _startPage() {
    if (_scroll.hasClients) _scroll.jumpTo(0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _focus.requestFocus();
    });
  }

  Future<void> _pick(CaseChoice answer) async {
    if (_saving || _solved || _done) return;
    final controller = widget.controller;
    final original = controller.answers[_check.componentId];
    final record = _atCheck && !_completed && original == null;
    final missedEarlier =
        !_completed && original != null && original != _step.correct;
    setState(() {
      _choice = answer;
      if (_atCheck && (answer.id != _step.correct || missedEarlier)) {
        _review = true;
      }
      _saving = record;
    });
    _rememberStep();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final target = _feedback.currentContext;
      if (target != null) {
        Scrollable.ensureVisible(
          target,
          alignmentPolicy: ScrollPositionAlignmentPolicy.keepVisibleAtEnd,
          duration: AppMotion.duration(context, AppMotion.fast),
        );
      }
    });
    if (record) {
      await controller.answer(widget.lesson, _check, answer.id);
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _advance() async {
    if (_saving || !_solved || _done) return;
    if (!_last) {
      setState(() {
        _index++;
        _choice = null;
      });
      _rememberStep();
      _startPage();
      return;
    }
    final controller = widget.controller;
    final replay = _completed;
    if (!replay) {
      setState(() => _saving = true);
      await controller.complete(widget.lesson);
      if (!mounted) return;
    }
    setState(() {
      _saving = false;
      _done = true;
      _receipt = replay ? 'Practice complete' : controller.progressMessage;
    });
    _startPage();
  }

  void _replay() {
    setState(() {
      _index = 0;
      _review = false;
      _done = false;
      _choice = null;
      _receipt = null;
    });
    _startPage();
  }

  Widget _heading(String label) => Focus(
    focusNode: _focus,
    child: Semantics(
      header: true,
      child: Text(
        label,
        style: const TextStyle(
          color: AppColors.textPrimary,
          fontSize: 27,
          height: 1.2,
          fontWeight: FontWeight.w800,
        ),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final total = _plan.practice.length + 1;
    final current = _atReview ? total : _index + 1;
    final mood = _done || _solved
        ? CaseMood.happy
        : _choice == null
        ? CaseMood.curious
        : CaseMood.thinking;
    final compact = MediaQuery.textScalerOf(context).scale(18) > 24;
    return SingleChildScrollView(
      key: const Key('case-lesson'),
      controller: _scroll,
      padding: const EdgeInsets.fromLTRB(18, 18, 18, 40),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 660),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Row(
                children: [
                  IconButton(
                    onPressed: () => widget.onNavigate('/learn'),
                    tooltip: 'Back to Learning Studio',
                    icon: const Icon(Icons.arrow_back),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: LinearProgressIndicator(
                      value: (_done || _atReview)
                          ? 1
                          : (_index + (_solved ? 1 : 0)) / total,
                      semanticsLabel: 'Case progress',
                      color: AppColors.protective,
                      backgroundColor: AppColors.surfaceInteractive,
                      minHeight: 10,
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  const SizedBox(width: 12),
                  ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 112),
                    child: Text(
                      _done ? 'Done' : _atReview ? 'Review' : '$current / $total',
                      style: const TextStyle(fontSize: 17),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 14),
              if (_done)
                ..._finish()
              else ...[
                _prompt(mood, compact: compact),
                const SizedBox(height: 20),
                _message(_step),
                if (!_step.findClue) ...[
                  const SizedBox(height: 20),
                  _answers(_step, compact: compact),
                ],
                if (_choice case final choice?)
                  Column(
                    key: _feedback,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      const SizedBox(height: 18),
                      Semantics(
                        liveRegion: true,
                        child: Text(
                          choice.feedback,
                          style: TextStyle(
                            fontSize: 18,
                            height: 1.4,
                            color: _solved
                                ? AppColors.protective
                                : AppColors.caution,
                          ),
                        ),
                      ),
                      if (_solved || _saving) ...[
                        const SizedBox(height: 18),
                        _action(
                          key: const Key('case-next'),
                          label: _saving
                              ? 'Saving…'
                              : _last
                              ? 'Finish case'
                              : _atCheck
                              ? 'Try a fresh example'
                              : 'Continue',
                          onPressed: _saving ? null : _advance,
                        ),
                      ],
                    ],
                  ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  // Byte asks the question. Keep the sender inside a separate message card.
  Widget _prompt(CaseMood mood, {required bool compact}) {
    final guide = Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        CaseCat(mood: mood, size: compact ? 64 : 80),
        const ExcludeSemantics(
          child: Text(
            'Byte',
            style: TextStyle(
              fontSize: 17,
              fontWeight: FontWeight.w700,
              color: AppColors.action,
            ),
          ),
        ),
      ],
    );
    final question = _heading(_step.question);
    if (compact) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [guide, const SizedBox(height: 12), question],
      );
    }
    return Row(
      children: [guide, const SizedBox(width: 16), Expanded(child: question)],
    );
  }

  Widget _message(CaseStep step) => DecoratedBox(
    decoration: BoxDecoration(
      color: const Color(0xffeef4ff),
      borderRadius: BorderRadius.circular(AppRadii.card),
    ),
    child: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            step.sender,
            style: const TextStyle(
              color: Color(0xff384d78),
              fontSize: 17,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 10),
          if (step.message case final copy?)
            Text(
              copy,
              style: const TextStyle(
                color: AppColors.canvas,
                fontSize: 19,
                height: 1.4,
              ),
            )
          else
            _answers(step, compact: true),
        ],
      ),
    ),
  );

  Widget _answers(CaseStep step, {required bool compact}) {
    final children = <Widget>[
      for (final choice in step.choices)
        _ChoiceButton(
          key: ValueKey('case-choice-${choice.id}'),
          choice: choice,
          light: step.findClue,
          chosen: _choice?.id == choice.id,
          correct: choice.id == step.correct,
          onPressed: _saving || _solved ? null : () => _pick(choice),
        ),
    ];
    if (step.compare && !compact && MediaQuery.sizeOf(context).width >= 640) {
      return Row(
        children: [
          Expanded(child: children.first),
          const SizedBox(width: 12),
          Expanded(child: children.last),
        ],
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final child in children) ...[
          if (child != children.first) const SizedBox(height: 12),
          child,
        ],
      ],
    );
  }

  Widget _action({
    required Key key,
    required String label,
    required VoidCallback? onPressed,
  }) => FilledButton(
    key: key,
    onPressed: onPressed,
    style: FilledButton.styleFrom(
      backgroundColor: AppColors.caution,
      foregroundColor: AppColors.canvas,
      minimumSize: const Size(48, 54),
      padding: const EdgeInsets.all(15),
      textStyle: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
    ),
    child: Text(label, textAlign: TextAlign.center),
  );

  List<Widget> _finish() {
    final next = widget.controller.recommendation();
    final nextName = next == null ? null : casePlans[next.lessonId]?.name;
    return [
      const Center(child: CaseCat(mood: CaseMood.happy, size: 124)),
      const SizedBox(height: 16),
      _heading(_plan.skill),
      const SizedBox(height: 12),
      Text(_plan.takeaway, style: const TextStyle(fontSize: 19, height: 1.4)),
      const SizedBox(height: 16),
      if (_receipt case final receipt?)
        Semantics(
          liveRegion: true,
          child: Text(
            receipt,
            style: const TextStyle(color: AppColors.textSecondary, fontSize: 16),
          ),
        ),
      const SizedBox(height: 20),
      _action(
        key: const Key('case-forward'),
        label: next == null ? 'Back to Learn' : 'Next · ${nextName ?? next.title}',
        onPressed: () => widget.onNavigate(
          next == null ? '/learn' : '/learn/lesson/${next.lessonId}',
        ),
      ),
      const SizedBox(height: 10),
      TextButton(
        key: const Key('case-replay'),
        onPressed: _replay,
        child: const Text('Replay this case', style: TextStyle(fontSize: 17)),
      ),
    ];
  }
}

class _ChoiceButton extends StatelessWidget {
  const _ChoiceButton({
    required this.choice,
    required this.light,
    required this.chosen,
    required this.correct,
    required this.onPressed,
    super.key,
  });

  final CaseChoice choice;
  final bool light;
  final bool chosen;
  final bool correct;
  final VoidCallback? onPressed;

  @override
  Widget build(BuildContext context) {
    final accent = correct ? AppColors.protective : AppColors.caution;
    final ink = chosen || light ? AppColors.canvas : AppColors.textPrimary;
    final fill = chosen ? accent : light ? Colors.white : AppColors.surface;
    return OutlinedButton(
      onPressed: onPressed,
      style: OutlinedButton.styleFrom(
        backgroundColor: fill,
        foregroundColor: ink,
        disabledBackgroundColor: fill,
        disabledForegroundColor: ink,
        alignment: Alignment.centerLeft,
        minimumSize: const Size(48, 56),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 13),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadii.control),
        ),
        textStyle: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
        side: BorderSide(
          color: chosen ? accent : AppColors.strongBorder,
          width: 1.5,
        ),
      ),
      child: Row(
        children: [
          Expanded(child: Text(choice.label)),
          const SizedBox(width: 8),
          Icon(
            chosen
                ? correct
                    ? Icons.check_circle_outline
                    : Icons.lightbulb_outline
                : Icons.radio_button_unchecked,
            semanticLabel: chosen ? (correct ? 'Correct' : 'Try again') : null,
          ),
        ],
      ),
    );
  }
}
