import 'package:flutter/material.dart';

import '../../learning_studio/domain/daily_puzzle.dart';

const _gold = Color(0xffffd474);
const _mint = Color(0xff71e4b2);
const _soft = Color(0xffc2cfe3);

class DailyCard extends StatelessWidget {
  const DailyCard({required this.puzzle, super.key});
  final DailyPuzzle puzzle;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final stacked = box.maxWidth < 810 * MediaQuery.textScalerOf(context).scale(16) / 16;
      final pad = stacked ? 19.0 : 36.0;
      final intro = _Prompt(puzzle);
      final message = _Message(puzzle);
      return DecoratedBox(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(26),
          border: Border.all(color: puzzle.solved ? const Color(0xff367b69) : const Color(0xff304870)),
          gradient: const LinearGradient(
            colors: [Color(0xff162746), Color(0xff101d35), Color(0xff111d36)],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),
        ),
        child: Padding(
          padding: EdgeInsets.symmetric(horizontal: pad, vertical: stacked ? 23 : 32),
          child: stacked
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [intro, const SizedBox(height: 22), message],
                )
              : Row(
                  children: [
                    Expanded(flex: 46, child: intro),
                    const SizedBox(width: 34),
                    Expanded(flex: 54, child: message),
                  ],
                ),
        ),
      );
    },
  );
}

class _Prompt extends StatelessWidget {
  const _Prompt(this.puzzle);
  final DailyPuzzle puzzle;

  @override
  Widget build(BuildContext context) {
    final done = puzzle.solved;
    final last = puzzle.last;
    const explanation = TextStyle(color: _soft, fontSize: 18, height: 1.42);
    final accent = done ? _mint : _gold;
    final feedback = done ? puzzle.current.takeaway
        : last == null ? 'Tap the two red flags in this message.'
        : puzzle.current.clues[last].why;
    final still = MediaQuery.disableAnimationsOf(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(done ? Icons.check_circle_rounded : Icons.bolt_rounded, color: accent, size: 25),
            const SizedBox(width: 6),
            Expanded(
              child: Text(puzzle.extra ? 'BONUS PRACTICE' : 'DAILY CHALLENGE',
                style: TextStyle(fontSize: 14, letterSpacing: 1.6, fontWeight: FontWeight.w800, color: accent)),
            ),
          ],
        ),
        const SizedBox(height: 12),
        AnimatedSwitcher(
          duration: still ? Duration.zero : const Duration(milliseconds: 240),
          child: Text(
            done ? 'Both clues spotted!' : 'Can you spot the scam?',
            key: ValueKey(done),
            style: const TextStyle(fontSize: 32, height: 1.14, fontWeight: FontWeight.w800, letterSpacing: -1),
          ),
        ),
        const SizedBox(height: 12),
        Semantics(
          liveRegion: true,
          child: Stack(
            alignment: AlignmentDirectional.centerStart,
            children: [
              // Reserve the height of each hint so a tap never shifts the next clue.
              if (!done)
                for (final clue in puzzle.current.clues)
                  ExcludeSemantics(
                    child: Opacity(opacity: 0, child: Text(clue.why, style: explanation)),
                  ),
              Text(feedback, style: explanation),
            ],
          ),
        ),
        const SizedBox(height: 21),
        if (done)
          FilledButton.icon(
            key: const Key('daily-bonus'),
            onPressed: puzzle.another,
            icon: const Icon(Icons.replay_rounded, size: 20),
            label: const Text('Try another'),
            style: FilledButton.styleFrom(
              foregroundColor: const Color(0xff0a1b26),
              backgroundColor: _mint,
              textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
          )
        else
          Wrap(
            spacing: 14, runSpacing: 8, crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Row(mainAxisSize: MainAxisSize.min, children: [
                for (var i = 0; i < 2; i++) ...[
                  if (i > 0) const SizedBox(width: 6),
                  AnimatedContainer(
                    duration: still ? Duration.zero : const Duration(milliseconds: 250),
                    width: 47, height: 7,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(8),
                      color: puzzle.count > i ? _mint : const Color(0xff3a5070),
                    ),
                  ),
                ],
              ]),
              Text('${puzzle.count} of 2 found', style: const TextStyle(
                color: _soft, fontSize: 16, fontWeight: FontWeight.w600,
              )),
            ],
          ),
      ],
    );
  }
}

class _Message extends StatelessWidget {
  const _Message(this.puzzle);
  final DailyPuzzle puzzle;

  @override
  Widget build(BuildContext context) {
    final message = puzzle.current;
    final icon = switch (message.sender) {
      'Parcel Express' => Icons.inventory_2_rounded,
      'School support' => Icons.school_rounded,
      'Pixel Park Rewards' => Icons.card_giftcard_rounded,
      'Bank alerts' => Icons.account_balance_rounded,
      'Team captain' => Icons.sports_soccer_rounded,
      'Concert tickets' => Icons.confirmation_number_rounded,
      'IT desk' => Icons.computer_rounded,
      _ => Icons.work_rounded,
    };
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 19, 20, 16),
      decoration: BoxDecoration(
        color: const Color(0xffedf3ff),
        borderRadius: BorderRadius.circular(19),
        boxShadow: const [BoxShadow(color: Color(0x33000822), blurRadius: 24, offset: Offset(0, 8))],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(children: [
            CircleAvatar(backgroundColor: const Color(0xffd6e6ff), foregroundColor: const Color(0xff265292),
              radius: 21, child: Icon(icon, size: 23)),
            const SizedBox(width: 12),
            Expanded(child: Text(message.sender,
              style: const TextStyle(color: Color(0xff14294a), fontSize: 18, fontWeight: FontWeight.w800))),
            if (MediaQuery.sizeOf(context).width >= 600 && MediaQuery.textScalerOf(context).scale(16) < 21)
              const Text('Just now', style: TextStyle(fontSize: 15, color: Color(0xff506381))),
          ]),
          const SizedBox(height: 14),
          const Divider(color: Color(0xffcddbef), height: 1),
          const SizedBox(height: 11),
          Wrap(
            spacing: 4, runSpacing: 2,
            children: [
              for (int i = 0; i < message.clues.length; i++)
                _phrase(context, i, message.clues[i]),
            ],
          ),
        ],
      ),
    );
  }

  Widget _phrase(BuildContext context, int index, Clue clue) {
    final found = puzzle.found(index);
    final tried = puzzle.last == index && !found;
    final color = found ? const Color(0xff0e573b) : const Color(0xff162849);
    final bg = found ? const Color(0xffabefce) : tried ? const Color(0xffffe5ac) : Colors.transparent;
    return Semantics(
      button: true,
      selected: found,
      child: Material(
        color: bg,
        borderRadius: BorderRadius.circular(8),
        child: InkWell(
          key: Key('clue-$index'),
          onTap: puzzle.solved ? null : () => puzzle.choose(index),
          hoverColor: found ? Colors.transparent : const Color(0xffd5e5ff),
          focusColor: const Color(0xffb5d5ff),
          borderRadius: BorderRadius.circular(8),
          child: Stack(
            clipBehavior: Clip.none,
            children: [
              Container(
                constraints: const BoxConstraints(minHeight: 44),
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 9),
                child: Text(
                  clue.text,
                  style: TextStyle(
                    color: color, fontSize: 18, height: 1.35,
                    fontWeight: FontWeight.w500,
                    decoration: found ? TextDecoration.none : TextDecoration.underline,
                    decorationColor: const Color(0xff6986b6),
                    decorationStyle: TextDecorationStyle.dashed,
                  ),
                ),
              ),
              if (found)
                Positioned(
                  top: -4, right: -2,
                  child: Icon(Icons.check_circle_rounded, size: 16, color: color),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
