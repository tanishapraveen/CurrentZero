import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'lesson_follow_up.dart';

class LearningComponentView extends StatelessWidget {
  const LearningComponentView({
    required this.lesson,
    required this.component,
    required this.controller,
    required this.onNavigate,
    super.key,
  });

  final LearningLesson lesson;
  final LearningComponent component;
  final LearningStudioController controller;
  final ValueChanged<String> onNavigate;

  @override
  Widget build(BuildContext context) => switch (component.kind) {
    LearningComponentKind.textBlock => _LearningCard(
      paper: true,
      icon: Icons.menu_book_outlined,
      title: component.string('heading'),
      child: Text(component.string('body')),
    ),
    LearningComponentKind.keyIdea => _LearningCard(
      paper: true,
      icon: Icons.lightbulb_outline,
      color: AppColors.caution,
      title: component.string('title'),
      child: Text(component.string('body')),
    ),
    LearningComponentKind.rememberCard => _LearningCard(
      paper: true,
      icon: Icons.bookmark_outline,
      color: AppColors.learning,
      title: component.string('title'),
      child: Text(component.string('takeaway')),
    ),
    LearningComponentKind.diagram => _Diagram(
      component: component,
      key: Key('learning-diagram-${component.componentId}'),
    ),
    LearningComponentKind.interactiveExample ||
    LearningComponentKind.multipleChoice ||
    LearningComponentKind.scenarioDecision ||
    LearningComponentKind.knowledgeCheck => _AnswerActivity(
      lesson: lesson,
      component: component,
      controller: controller,
    ),
    LearningComponentKind.redFlagReveal => _RedFlagReveal(
      component: component,
      controller: controller,
    ),
    // Retain wire compatibility with historical catalogs, not the retired UI.
    LearningComponentKind.flashcardSet => const SizedBox.shrink(),
    LearningComponentKind.technicalDeepDive => _LearningCard(
      paper: true,
      icon: Icons.code,
      color: AppColors.action,
      title: component.string('title'),
      child: Text(component.string('body')),
    ),
    LearningComponentKind.tryThisSkill => _LearningCard(
      icon: Icons.science_outlined,
      color: AppColors.protective,
      title: component.string('title'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(component.string('description')),
          const SizedBox(height: AppSpacing.md),
          OutlinedButton.icon(
            onPressed: () => onNavigate(component.string('internal_route')),
            icon: const Icon(Icons.arrow_forward),
            label: Text(component.string('action_label')),
          ),
        ],
      ),
    ),
    LearningComponentKind.historicalConnection => _LearningCard(
      paper: true,
      icon: Icons.history_edu_outlined,
      color: AppColors.learning,
      title: component.string('title'),
      child: Text(component.string('body')),
    ),
    LearningComponentKind.summary => _LearningCard(
      icon: Icons.check_circle_outline,
      color: AppColors.protective,
      title: component.string('title'),
      child: _Bullets(items: component.strings('points')),
    ),
  };
}

class _LearningCard extends StatelessWidget {
  const _LearningCard({
    required this.icon,
    required this.title,
    required this.child,
    this.color = AppColors.action,
    this.paper = false,
  });

  final IconData icon;
  final String title;
  final Widget child;
  final Color color;
  final bool paper;

  @override
  Widget build(BuildContext context) {
    return Card(
      color: paper ? AppColors.paper : null,
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(icon, color: paper ? AppColors.canvas : color),
                const SizedBox(width: AppSpacing.sm),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w800,
                      color: paper ? AppColors.canvas : AppColors.textPrimary,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.md),
            DefaultTextStyle.merge(
              style: TextStyle(
                color: paper
                    ? AppColors.surfaceRaised
                    : AppColors.textSecondary,
                fontSize: paper ? 19 : 17,
                height: 1.55,
              ),
              child: child,
            ),
          ],
        ),
      ),
    );
  }
}

class _AnswerActivity extends StatelessWidget {
  const _AnswerActivity({
    required this.lesson,
    required this.component,
    required this.controller,
  });

  final LearningLesson lesson;
  final LearningComponent component;
  final LearningStudioController controller;

  @override
  Widget build(BuildContext context) {
    final title = switch (component.kind) {
      LearningComponentKind.interactiveExample => component.string('title'),
      LearningComponentKind.scenarioDecision => component.string('title'),
      LearningComponentKind.knowledgeCheck => 'Knowledge check',
      _ => 'Try it',
    };
    final prompt = switch (component.kind) {
      LearningComponentKind.interactiveExample => component.string('prompt'),
      LearningComponentKind.scenarioDecision => component.string('scenario'),
      _ => component.string('question'),
    };
    final selected = controller.answers[component.componentId];
    final answered = selected != null;
    final correct = answered && selected == component.correctAnswerId;
    return _LearningCard(
      icon: component.kind == LearningComponentKind.knowledgeCheck
          ? Icons.quiz_outlined
          : Icons.touch_app_outlined,
      color: AppColors.caution,
      title: title,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(prompt),
          const SizedBox(height: AppSpacing.md),
          RadioGroup<String>(
            groupValue: selected,
            onChanged: answered
                ? (_) {}
                : (value) {
                    if (value != null) {
                      controller.answer(lesson, component, value);
                    }
                  },
            child: Column(
              children: [
                for (final option in component.objects('options'))
                  Semantics(
                    selected: selected == option['answer_id'],
                    button: true,
                    child: RadioListTile<String>(
                      key: Key(
                        'learning-answer-${component.componentId}-${option['answer_id']}',
                      ),
                      value: option['answer_id']! as String,
                      enabled: !answered,
                      title: Text(option['text']! as String),
                      contentPadding: EdgeInsets.zero,
                    ),
                  ),
              ],
            ),
          ),
          if (answered) ...[
            const SizedBox(height: AppSpacing.sm),
            Semantics(
              liveRegion: true,
              child: Text(
                correct
                    ? 'Good call. ${component.string('explanation')}'
                    : 'Not quite. ${component.string('explanation')}',
                key: Key('learning-feedback-${component.componentId}'),
                style: TextStyle(
                  color: correct ? AppColors.protective : AppColors.caution,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
            if (!correct &&
                component.kind == LearningComponentKind.knowledgeCheck)
              LessonFollowUpPractice(
                key: ValueKey('follow-up-${component.componentId}'),
                lessonId: lesson.lessonId,
              ),
          ],
        ],
      ),
    );
  }
}

class _RedFlagReveal extends StatelessWidget {
  const _RedFlagReveal({required this.component, required this.controller});

  final LearningComponent component;
  final LearningStudioController controller;

  @override
  Widget build(BuildContext context) {
    final revealed = controller.revealedComponents.contains(
      component.componentId,
    );
    return _LearningCard(
      icon: Icons.flag_outlined,
      color: AppColors.learning,
      title: component.string('title'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SelectableText(component.string('example_text')),
          const SizedBox(height: AppSpacing.md),
          FilledButton.tonalIcon(
            key: Key('reveal-${component.componentId}'),
            onPressed: () => controller.reveal(component.componentId),
            icon: const Icon(Icons.visibility_outlined),
            label: Text(revealed ? 'Clues revealed' : 'Reveal the clues'),
          ),
          if (revealed) ...[
            const SizedBox(height: AppSpacing.md),
            for (final target in component.objects('targets')) ...[
              Text(
                target['label']! as String,
                style: const TextStyle(fontWeight: FontWeight.w800),
              ),
              Text(target['explanation']! as String),
              const SizedBox(height: AppSpacing.sm),
            ],
          ],
        ],
      ),
    );
  }
}

class _Diagram extends StatefulWidget {
  const _Diagram({required this.component, super.key});

  final LearningComponent component;

  @override
  State<_Diagram> createState() => _DiagramState();
}

class _DiagramState extends State<_Diagram> {
  var _active = 0;

  @override
  Widget build(BuildContext context) {
    final nodes = widget.component.objects('nodes');
    final active = nodes[_active];
    return _LearningCard(
      icon: Icons.account_tree_outlined,
      color: AppColors.learning,
      title: widget.component.string('title'),
      child: Semantics(
        label: widget.component.string('text_alternative'),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Wrap(
              alignment: WrapAlignment.center,
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: AppSpacing.xs,
              runSpacing: AppSpacing.xs,
              children: [
                for (var index = 0; index < nodes.length; index++) ...[
                  ChoiceChip(
                    key: Key(
                      'diagram-${widget.component.componentId}-${nodes[index]['node_id']}',
                    ),
                    selected: index == _active,
                    onSelected: (_) => setState(() => _active = index),
                    label: Text(nodes[index]['label']! as String),
                  ),
                  if (index < nodes.length - 1)
                    const Icon(Icons.arrow_forward, color: AppColors.textMuted),
                ],
              ],
            ),
            const SizedBox(height: AppSpacing.md),
            AnimatedContainer(
              duration: AppMotion.duration(context, AppMotion.standard),
              curve: AppMotion.curve,
              padding: const EdgeInsets.all(AppSpacing.md),
              decoration: BoxDecoration(
                color: AppColors.surfaceInset,
                borderRadius: BorderRadius.circular(AppRadii.control),
                border: Border.all(color: AppColors.subtleBorder),
              ),
              child: Text(
                active['detail']! as String,
                key: Key('diagram-detail-${widget.component.componentId}'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Bullets extends StatelessWidget {
  const _Bullets({required this.items});

  final List<String> items;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      for (final item in items)
        Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.xs),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Padding(
                padding: EdgeInsets.only(top: 7),
                child: Icon(Icons.circle, size: 7, color: AppColors.protective),
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(child: Text(item)),
            ],
          ),
        ),
    ],
  );
}
