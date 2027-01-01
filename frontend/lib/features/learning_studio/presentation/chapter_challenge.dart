import 'package:flutter/material.dart';

import '../domain/learning_studio_models.dart';

const checkpointTitles = ['The school alert', 'The ticket deal', 'The mystery update'];

typedef _Clue = ({String line, String why, bool risk});
typedef _Case = ({
  String sender, IconData icon, String situation, List<_Clue> evidence,
  String mission, List<String> actions, List<int> order, List<String> hints,
  String lesson,
});

const _cases = <_Case>[
  (
    sender: 'Student services', icon: Icons.school_rounded,
    situation: 'A message arrives just before class. Tap two details that make it risky.',
    evidence: [
      (line: 'Good morning, Alex.', risk: false,
        why: 'Even an unfamiliar sender might know your name. Look at the request.'),
      (line: 'Your account closes in 5 minutes.', risk: true,
        why: 'A short deadline pressures you to act before checking.'),
      (line: 'Reply with your sign-in code to stay connected.', risk: true,
        why: 'Sharing a code could let someone else sign in.'),
    ],
    mission: 'Check your account first, then alert your school. Tap the two actions in order.',
    actions: ['Forward the code to the sender', 'Report the message to school IT', 'Open your saved school portal'],
    order: [2,1],
    hints: ['Keep the code private. Open an app you already use.', 'First, check the account through your usual portal.', ''],
    lesson: 'You checked the claim independently and kept your sign-in code private.',
  ),
  (
    sender: 'Ticket exchange', icon: Icons.confirmation_number_rounded,
    situation: 'A seller sends you a screenshot of concert tickets. Tap two details that put your payment at risk.',
    evidence: [
      (line: 'Pay me outside the ticket app.', risk: true,
        why: 'Leaving the platform could cost you its buyer protections.'),
      (line: 'The concert starts at 7 pm.', risk: false,
        why: 'Anyone can copy public event details. Look at how the seller wants to be paid.'),
      (line: 'Send a gift card code for the deposit.', risk: true,
        why: 'A stranger can spend that code before you get a ticket.'),
    ],
    mission: 'Check the listing, then decide what to do about the payment request. Tap in order.',
    actions: ['Open the original ticket app', 'Send a small test payment', 'Report the off-platform request'],
    order: [0,2],
    hints: ['', 'Even a small payment can be lost. Stay in the app.', 'Check the listing through the original app first.'],
    lesson: 'You checked the listing at its source. A screenshot alone cannot prove the seller owns a ticket.',
  ),
  (
    sender: 'Update center', icon: Icons.system_update_alt_rounded,
    situation: 'A pop-up interrupts a download on a school laptop. Tap two details that call for caution.',
    evidence: [
      (line: 'The download came from an unrelated site.', risk: true,
        why: 'An unexpected change of source deserves verification.'),
      (line: 'Pause your security software to install.', risk: true,
        why: 'This request would remove a safeguard during installation.'),
      (line: 'Version 3.2 is available.', risk: false,
        why: 'A version number can appear on any pop-up. What action is requested?'),
    ],
    mission: 'The file has not been opened. Stop the download first, then get help. Tap in order.',
    actions: ['Ask school IT through its usual help desk', 'Cancel the download and leave the file closed', 'Run the file to see what happens'],
    order: [1,0],
    hints: ['Stop the download before contacting support.', '', 'Opening an unknown file could put the device at risk.'],
    lesson: 'You stopped the unexpected download and contacted a trusted help desk without running the file.',
  ),
];

class ChapterChallenge extends StatefulWidget {
  const ChapterChallenge({required this.path, required this.color, required this.onSolved,
    required this.canAdvance, super.key});
  final LearningPathId path;
  final Color color;
  final VoidCallback onSolved;
  final bool canAdvance;

  @override
  State<ChapterChallenge> createState() => _ChapterChallengeState();
}

class _ChapterChallengeState extends State<ChapterChallenge> {
  _Case get data => _cases[widget.path.index];
  final _found = <int>{};
  final _scroll = ScrollController();
  int _phase = 0;
  int _placed = 0;
  String? _hint;
  int? _miss;
  static const _mint = Color(0xff79e8ba);
  static const _body = TextStyle(color: Color(0xffd4e2f7), fontSize: 17, height: 1.38);

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  void _next() {
    setState(() {
      _phase++;
      _hint = null;
      _miss = null;
    });
    if (_scroll.hasClients) _scroll.jumpTo(0);
    if (_phase == 2) widget.onSolved();
  }

  void _tap(int i) {
    if (_phase == 0) {
      final clue = data.evidence[i];
      setState(() {
        _miss = clue.risk ? null : i;
        if (clue.risk) _found.add(i);
        _hint = clue.why;
      });
    } else if (_phase == 1) {
      if (i == data.order[_placed]) {
        _placed++;
        if (_placed == data.order.length) {
          _next();
        } else {
          setState(() {
            _hint = 'First step done. What comes next?';
            _miss = null;
          });
        }
      } else {
        setState(() {
          _miss = i;
          _hint = data.hints[i];
        });
      }
    }
  }

  Widget _option(int i) {
    final clues = _phase == 0;
    final selected = clues ? _found.contains(i) : data.order.take(_placed).contains(i);
    final text = clues ? data.evidence[i].line : data.actions[i];
    final accent = selected ? _mint : _miss == i ? const Color(0xffffd47a) : widget.color;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Semantics(selected: selected, child: Material(
        color: selected || _miss == i ? accent.withValues(alpha:.12) : const Color(0xff1b2c47),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14),
          side: BorderSide(color: selected || _miss == i ? accent : const Color(0xff3c5273))),
        child: InkWell(
          key: Key(clues ? 'evidence-$i' : 'action-$i'),
          onTap: selected || clues && _found.length == 2 ? null : () => _tap(i),
          borderRadius: BorderRadius.circular(14),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(children: [
              Icon(selected ? Icons.check_circle_rounded : (clues ? Icons.search_rounded : Icons.touch_app_outlined),
                color: accent, size: 23),
              const SizedBox(width: 12),
              Expanded(child: Text(text, style: _body.copyWith(color: selected ? _mint : Colors.white))),
            ]),
          ),
        ),
      )),
    );
  }

  @override
  Widget build(BuildContext context) {
    final complete = _phase == 2;
    final investigate = _phase == 0;
    final showAction = complete || investigate && _found.length == 2;
    final messages = investigate
        ? data.evidence.map((e) => e.why)
        : [...data.hints, 'First step done. What comes next?'];
    return Dialog(
      backgroundColor: const Color(0xff101b30),
      insetPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 24),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(25)),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 530),
        child: SingleChildScrollView(
          controller: _scroll, padding: const EdgeInsets.fromLTRB(22,14,22,24),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Expanded(child: Text(complete ? 'Challenge complete' : investigate ? '1 of 2 · Investigate' : '2 of 2 · Respond',
                style: TextStyle(color: complete ? _mint : widget.color, fontSize: 16, fontWeight: FontWeight.bold))),
              IconButton(onPressed: () => Navigator.pop(context,false),
                tooltip: 'Close challenge', icon: const Icon(Icons.close_rounded)),
            ]),
            if (complete) ...[
              const SizedBox(height: 12),
              const Icon(Icons.emoji_events_rounded, color: Color(0xffffd46e),size: 70),
              const SizedBox(height: 15),
            ],
            Semantics(header: true, liveRegion: true,
              child: Text(complete ? 'Case closed!' : checkpointTitles[widget.path.index],
                textAlign: complete ? TextAlign.center : TextAlign.start,
                style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold, color: Colors.white))),
            const SizedBox(height: 12),
            Text(complete ? data.lesson : investigate ? data.situation : data.mission, style: _body,
                textAlign: complete ? TextAlign.center : TextAlign.start),
            if (!complete) ...[
              const SizedBox(height: 20),
              Row(children: [
                Icon(investigate ? data.icon : Icons.checklist_rounded, color: widget.color),
                const SizedBox(width: 10),
                Expanded(child: Text(investigate ? data.sender : 'Your response', style: _body)),
                Text('${investigate ? _found.length : _placed} / 2',
                  style: TextStyle(color: widget.color, fontWeight: FontWeight.bold, fontSize: 16)),
              ]),
              const SizedBox(height: 9),
              for (int i = 0; i < 3; i++) _option(i),
              const SizedBox(height: 12),
              // Size this slot using the actual font scale and available width.
              Stack(alignment: AlignmentDirectional.centerStart, children: [
                for (final message in messages)
                  ExcludeSemantics(child: Opacity(opacity: 0, child: Text(message, style: _body))),
                if (_hint case final hint?)
                  Semantics(liveRegion: true, child: Text(hint,
                    style: _body.copyWith(color: _miss == null ? _mint : const Color(0xffffd47a)))),
              ]),
            ],
            if (investigate || complete) ...[
              const SizedBox(height: 20),
              FilledButton(
                key: showAction ? const Key('challenge-next') : null,
                onPressed: !showAction ? null : complete ? () => Navigator.pop(context,widget.canAdvance) : _next,
                style: FilledButton.styleFrom(backgroundColor: widget.color,
                    foregroundColor: const Color(0xff080e1b), padding: const EdgeInsets.all(15)),
                child: Text(complete ? widget.canAdvance ? 'Next chapter' : 'Back to the path' : 'Choose your response',
                  textAlign: TextAlign.center, style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold)),
              ),
            ],
          ]),
        ),
      ),
    );
  }
}
