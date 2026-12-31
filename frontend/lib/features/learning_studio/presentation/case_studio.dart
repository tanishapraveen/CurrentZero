import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'case_cat.dart';
import 'case_plans.dart';

/// A compact entrance to the existing catalog. Only lessons with
/// matching case plans switch players. Other routes retain their usual UI.
class CaseStudio extends StatelessWidget {
  const CaseStudio({
    required this.catalog,
    required this.controller,
    required this.onNavigate,
    super.key,
  });

  final LearningCatalog catalog;
  final LearningStudioController controller;
  final ValueChanged<String> onNavigate;

  String _name(LearningLesson lesson) =>
      casePlans[lesson.lessonId]?.name ?? lesson.title;

  void _open(LearningLesson lesson) {
    onNavigate('/learn/lesson/${lesson.lessonId}');
  }

  LearningLesson? _unfinished() {
    for (final id in controller.casePositions.keys.toList().reversed) {
      if (controller.completedLessonIds.contains(id)) continue;
      final lesson = catalog.lesson(id);
      if (lesson != null) return lesson;
    }
    final prior = controller.continueLesson();
    if (prior == null || controller.completedLessonIds.contains(prior.lessonId)) {
      return null;
    }
    return prior;
  }

  @override
  Widget build(BuildContext context) {
    final done = controller.completedLessonIds;
    final resume = _unfinished();
    final active = resume ?? controller.recommendation();
    final paths = [...catalog.paths]..sort((a, b) => a.order - b.order);
    final count = catalog.lessons.where((l) => done.contains(l.lessonId)).length;
    final allDone = count == catalog.lessons.length;
    final currentPath = active?.pathId ?? paths.firstOrNull?.pathId;
    final session = controller.signedIn ? '' : ' this session';
    return SingleChildScrollView(
      key: const Key('case-studio'),
      padding: const EdgeInsets.fromLTRB(18, 22, 18, 40),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 700),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text(
                'Byte’s Learning Studio',
                style: TextStyle(fontSize: 30, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 20),
              Row(
                children: [
                  CaseCat(
                    mood: allDone ? CaseMood.happy : CaseMood.curious,
                    size: MediaQuery.sizeOf(context).width < 490 ? 68 : 104,
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          active != null
                              ? _name(active)
                              : allDone
                              ? 'Path complete!'
                              : 'Choose a lesson',
                          key: const Key('case-studio-title'),
                          style: const TextStyle(
                            fontSize: 24,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          '$count of ${catalog.lessons.length} lessons done$session',
                          style: const TextStyle(
                            fontSize: 17,
                            color: AppColors.textSecondary,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 18),
              if (active != null || allDone)
                FilledButton(
                  key: const Key('case-studio-primary'),
                  style: FilledButton.styleFrom(
                    backgroundColor: AppColors.caution,
                    foregroundColor: AppColors.canvas,
                    minimumSize: const Size(48, 54),
                    padding: const EdgeInsets.all(14),
                    textStyle: const TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  onPressed: () {
                    if (active != null) {
                      _open(active);
                    } else {
                      onNavigate('/learn/games');
                    }
                  },
                  child: Text(
                    active == null
                        ? 'Practice with a game'
                        : resume != null
                        ? 'Continue lesson'
                        : count == 0
                        ? 'Start learning'
                        : 'Start next lesson',
                  ),
                ),
              const SizedBox(height: 24),
              for (final path in paths)
                _path(path, active?.lessonId, path.pathId == currentPath),
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  if (!allDone)
                    TextButton.icon(
                      onPressed: () => onNavigate('/learn/games'),
                      icon: const Icon(Icons.sports_esports_outlined),
                      label: const Text('Games', style: TextStyle(fontSize: 17)),
                    ),
                  TextButton.icon(
                    onPressed: () => onNavigate('/learn/history'),
                    icon: const Icon(Icons.history_edu_outlined),
                    label: const Text(
                      'History Lab',
                      style: TextStyle(fontSize: 17),
                    ),
                  ),
                ],
              ),
              if (controller.offline)
                const Text(
                  'Using offline lessons.',
                  style: TextStyle(fontSize: 16, color: AppColors.textSecondary),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _path(LearningPath path, String? activeId, bool open) {
    final done = controller.completedLessonIds;
    final count = path.lessonIds.where(done.contains).length;
    return ExpansionTile(
      key: ValueKey((path.wireId, open)),
      initiallyExpanded: open,
      tilePadding: const EdgeInsets.symmetric(horizontal: 4, vertical: 6),
      title: Wrap(
        spacing: 12,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          Text(
            path.title,
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700),
          ),
          Text(
            '$count / ${path.lessonIds.length}',
            style: const TextStyle(fontSize: 17, color: AppColors.action),
          ),
        ],
      ),
      children: [
        for (final id in path.lessonIds)
          if (catalog.lesson(id) case final lesson?)
            ListTile(
              key: Key('case-node-$id'),
              contentPadding: const EdgeInsets.symmetric(
                horizontal: 6,
                vertical: 4,
              ),
              onTap: () => _open(lesson),
              leading: Icon(
                done.contains(id)
                    ? Icons.check_circle
                    : id == activeId
                    ? Icons.play_circle_fill
                    : Icons.radio_button_unchecked,
                color: done.contains(id)
                    ? AppColors.protective
                    : id == activeId
                    ? AppColors.caution
                    : AppColors.textMuted,
                semanticLabel: done.contains(id)
                    ? 'Completed'
                    : id == activeId
                    ? 'Next lesson'
                    : 'Available',
              ),
              title: Text(
                _name(lesson),
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: id == activeId ? FontWeight.w800 : FontWeight.w500,
                ),
              ),
            ),
      ],
    );
  }
}
