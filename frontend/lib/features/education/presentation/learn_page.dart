import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../application/learn_controller.dart';
import '../data/education_api.dart';
import '../domain/learn_models.dart';

class LearnPage extends StatefulWidget {
  const LearnPage({required this.gateway, this.initialTopicId, super.key});

  final LearnGateway gateway;
  final String? initialTopicId;

  @override
  State<LearnPage> createState() => _LearnPageState();
}

class _LearnPageState extends State<LearnPage> {
  late final LearnController _controller;

  @override
  void initState() {
    super.initState();
    _controller = LearnController(widget.gateway)
      ..addListener(_onChanged)
      ..loadTopics();
    final initialTopicId = widget.initialTopicId;
    if (initialTopicId != null) {
      _controller.selectTopic(initialTopicId);
    }
  }

  void _onChanged() {
    if (mounted) {
      setState(() {});
    }
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_onChanged)
      ..dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final wide = constraints.maxWidth >= 900;
        return Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 1180),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 20, 20, 28),
              child: wide ? _wideLayout() : _narrowLayout(),
            ),
          ),
        );
      },
    );
  }

  Widget _wideLayout() {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SizedBox(width: 390, child: _topicList()),
        const SizedBox(width: 20),
        Expanded(child: _detailPane(showBack: false)),
      ],
    );
  }

  Widget _narrowLayout() {
    if (_controller.selectedTopicId != null) {
      return _detailPane(showBack: true);
    }
    return _topicList();
  }

  Widget _topicList() {
    return switch (_controller.listState) {
      LearnListState.loading => const _LearnLoading(
        key: Key('learn-list-loading'),
        message: 'Loading learning topics...',
      ),
      LearnListState.failure => _LearnError(
        key: const Key('learn-list-error'),
        message: _controller.listError!,
        onRetry: _controller.loadTopics,
      ),
      LearnListState.ready => ListView(
        key: const Key('learn-topic-list'),
        children: [
          Text(
            'Learn',
            style: Theme.of(
              context,
            ).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w900),
          ),
          const SizedBox(height: 6),
          const Text(
            'Short, practical lessons for checking links, messages, and QR codes.',
            style: TextStyle(color: AppColors.mutedText),
          ),
          const SizedBox(height: 20),
          for (final topic in _controller.topics) ...[
            _TopicCard(
              topic: topic,
              selected: topic.topicId == _controller.selectedTopicId,
              onTap: () => _controller.selectTopic(topic.topicId),
            ),
            const SizedBox(height: 12),
          ],
        ],
      ),
    };
  }

  Widget _detailPane({required bool showBack}) {
    return switch (_controller.detailState) {
      LearnDetailState.idle => const _LearnEmptyDetail(),
      LearnDetailState.loading => _LearnDetailShell(
        showBack: showBack,
        onBack: _controller.closeTopic,
        child: const _LearnLoading(
          key: Key('learn-detail-loading'),
          message: 'Opening this lesson...',
        ),
      ),
      LearnDetailState.failure => _LearnDetailShell(
        showBack: showBack,
        onBack: _controller.closeTopic,
        child: _LearnError(
          key: const Key('learn-detail-error'),
          message: _controller.detailError!,
          onRetry: () => _controller.selectTopic(_controller.selectedTopicId!),
        ),
      ),
      LearnDetailState.ready => _LearnDetailShell(
        showBack: showBack,
        onBack: _controller.closeTopic,
        child: _TopicDetail(topic: _controller.selectedTopic!),
      ),
    };
  }
}

class _LearnDetailShell extends StatelessWidget {
  const _LearnDetailShell({
    required this.showBack,
    required this.onBack,
    required this.child,
  });

  final bool showBack;
  final VoidCallback onBack;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (showBack) ...[
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              key: const Key('learn-back-button'),
              onPressed: onBack,
              icon: const Icon(Icons.arrow_back),
              label: const Text('All topics'),
            ),
          ),
          const SizedBox(height: 8),
        ],
        Expanded(child: child),
      ],
    );
  }
}

class _TopicCard extends StatelessWidget {
  const _TopicCard({
    required this.topic,
    required this.selected,
    required this.onTap,
  });

  final LearnTopicSummary topic;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      selected: selected,
      button: true,
      child: Card(
        color: selected
            ? AppColors.blue.withValues(alpha: 0.14)
            : AppColors.surface,
        child: InkWell(
          key: Key('learn-topic-${topic.topicId}'),
          onTap: onTap,
          borderRadius: BorderRadius.circular(20),
          child: Padding(
            padding: const EdgeInsets.all(18),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.menu_book_outlined, color: AppColors.yellow),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        topic.title,
                        style: const TextStyle(fontWeight: FontWeight.w800),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        topic.summary,
                        style: const TextStyle(color: AppColors.mutedText),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                const Icon(Icons.chevron_right, color: AppColors.blue),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TopicDetail extends StatefulWidget {
  const _TopicDetail({required this.topic});

  final LearnTopicDetail topic;

  @override
  State<_TopicDetail> createState() => _TopicDetailState();
}

class _TopicDetailState extends State<_TopicDetail> {
  String? _selectedAnswerId;
  bool _answered = false;

  @override
  void didUpdateWidget(covariant _TopicDetail oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.topic.topicId != widget.topic.topicId) {
      _selectedAnswerId = null;
      _answered = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    final topic = widget.topic;
    return ListView(
      key: const Key('learn-topic-detail'),
      children: [
        Text(
          topic.title,
          style: Theme.of(
            context,
          ).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: 8),
        Text(
          topic.summary,
          style: const TextStyle(color: AppColors.mutedText, fontSize: 16),
        ),
        const SizedBox(height: 20),
        _LessonCard(
          icon: Icons.lightbulb_outline,
          color: AppColors.blue,
          title: 'The idea',
          child: Text(topic.explanation),
        ),
        const SizedBox(height: 14),
        _LessonCard(
          icon: Icons.visibility_outlined,
          color: AppColors.learningHighlight,
          title: 'What it can look like',
          child: Text(topic.example),
        ),
        const SizedBox(height: 14),
        _LessonCard(
          icon: Icons.manage_search,
          color: AppColors.pink,
          title: 'Warning signs to notice',
          child: _TextBullets(items: topic.warningSigns),
        ),
        const SizedBox(height: 14),
        _LessonCard(
          icon: Icons.health_and_safety_outlined,
          color: AppColors.green,
          title: 'A safer habit',
          child: Text(topic.saferAction),
        ),
        if (topic.practice case final practice?) ...[
          const SizedBox(height: 14),
          _practiceCard(practice),
        ],
      ],
    );
  }

  Widget _practiceCard(LearnPracticeItem practice) {
    final correct = _selectedAnswerId == practice.correctAnswerId;
    return _LessonCard(
      key: const Key('learn-practice'),
      icon: Icons.quiz_outlined,
      color: AppColors.learningHighlight,
      title: 'Quick practice',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            practice.prompt,
            style: const TextStyle(fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 12),
          RadioGroup<String>(
            groupValue: _selectedAnswerId,
            onChanged: (value) {
              if (!_answered) {
                setState(() => _selectedAnswerId = value);
              }
            },
            child: Column(
              children: [
                for (final option in practice.options)
                  RadioListTile<String>(
                    key: Key('learn-practice-${option.answerId}'),
                    value: option.answerId,
                    enabled: !_answered,
                    title: Text(option.text),
                    contentPadding: EdgeInsets.zero,
                  ),
              ],
            ),
          ),
          const SizedBox(height: 8),
          FilledButton(
            key: const Key('check-learn-practice'),
            onPressed: _selectedAnswerId == null || _answered
                ? null
                : () => setState(() => _answered = true),
            child: const Text('Check my answer'),
          ),
          if (_answered) ...[
            const SizedBox(height: 12),
            Semantics(
              liveRegion: true,
              child: Text(
                '${correct ? "Good catch." : "Take another look."} '
                '${practice.explanation}',
                key: const Key('learn-practice-feedback'),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _LessonCard extends StatelessWidget {
  const _LessonCard({
    required this.icon,
    required this.color,
    required this.title,
    required this.child,
    super.key,
  });

  final IconData icon;
  final Color color;
  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: color),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 14),
            child,
          ],
        ),
      ),
    );
  }
}

class _TextBullets extends StatelessWidget {
  const _TextBullets({required this.items});

  final List<String> items;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        for (final item in items)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Padding(
                  padding: EdgeInsets.only(top: 7),
                  child: Icon(Icons.circle, size: 6, color: AppColors.pink),
                ),
                const SizedBox(width: 10),
                Expanded(child: Text(item)),
              ],
            ),
          ),
      ],
    );
  }
}

class _LearnLoading extends StatelessWidget {
  const _LearnLoading({required this.message, super.key});

  final String message;

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.disableAnimationsOf(context);
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (reducedMotion)
            const Icon(Icons.hourglass_top, color: AppColors.blue)
          else
            const CircularProgressIndicator(),
          const SizedBox(height: 14),
          Text(message),
        ],
      ),
    );
  }
}

class _LearnError extends StatelessWidget {
  const _LearnError({required this.message, required this.onRetry, super.key});

  final String message;
  final Future<void> Function() onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.info_outline, color: AppColors.yellow),
              const SizedBox(height: 12),
              Text(message, textAlign: TextAlign.center),
              const SizedBox(height: 14),
              OutlinedButton.icon(
                onPressed: onRetry,
                icon: const Icon(Icons.refresh),
                label: const Text('Try again'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _LearnEmptyDetail extends StatelessWidget {
  const _LearnEmptyDetail();

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Card(
        key: Key('learn-empty-detail'),
        child: Padding(
          padding: EdgeInsets.all(28),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.school_outlined, size: 42, color: AppColors.green),
              SizedBox(height: 14),
              Text('Choose a topic to begin.'),
            ],
          ),
        ),
      ),
    );
  }
}
