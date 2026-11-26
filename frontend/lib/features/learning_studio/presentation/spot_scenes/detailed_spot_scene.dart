import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../../core/design_system/design_tokens.dart';
import '../../domain/learning_game_models.dart';
import 'inspectable_message.dart';
import 'spot_scene_plans.dart';

const _ink = Color(0xff202a38);
const _muted = Color(0xff536174);
const _paper = Color(0xfffafbfc);
const _line = Color(0xffd2d9e2);
const _blue = Color(0xff174a96);

/// Real widgets, not an image of text: every inspected detail retains its
/// governed option ID, full readable content, focus target and semantic name.
class DetailedSpotScene extends StatefulWidget {
  const DetailedSpotScene({
    required this.challenge,
    required this.selected,
    required this.evaluated,
    required this.onSelect,
    super.key,
  });

  final LearningGameChallenge challenge;
  final Set<String> selected;
  final bool evaluated;
  final ValueChanged<String> onSelect;

  @override
  State<DetailedSpotScene> createState() => _DetailedSpotSceneState();
}

class _DetailedSpotSceneState extends State<DetailedSpotScene>
    with SingleTickerProviderStateMixin {
  late final AnimationController _motion = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 2600),
  );
  bool _opened = false;
  bool _calendar = false;
  bool _started = false;
  final _contentFocus = FocusNode();
  SpotScenePlan get plan => detailedSpotPlans[widget.challenge.id]!;
  bool get reduced => MediaQuery.disableAnimationsOf(context);

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (reduced) {
      _motion.stop();
      _motion.value = 1;
    } else if (!_started) {
      _started = true;
      _motion.forward();
    }
  }

  @override
  void dispose() {
    _motion.dispose();
    _contentFocus.dispose();
    super.dispose();
  }

  void _open() {
    setState(() => _opened = true);
    if (!reduced) _motion.forward(from: 0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _contentFocus.requestFocus();
    });
  }

  @override
  Widget build(BuildContext context) => Column(
    key: Key('detailed-spot-${widget.challenge.id}'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      const Text(
        'Underlined phrases are answer choices—not all are warning signs. Tap again to unmark.',
        key: Key('spot-instructions'),
        style: TextStyle(color: AppColors.textSecondary, height: 1.5),
      ),
      const SizedBox(height: 14),
      Focus(
        focusNode: _contentFocus,
        skipTraversal: true,
        child: _settingFrame(),
      ),
      const SizedBox(height: 12),
      if (!_opened)
        Align(
          alignment: Alignment.centerLeft,
          child: FilledButton.icon(
            key: Key('spot-open-${widget.challenge.id}'),
            onPressed: _open,
            icon: const Icon(Icons.search),
            label: Text(plan.openLabel),
          ),
        )
      else ...[
        if (!widget.evaluated) ...[
          Material(
            color: AppColors.surfaceRaised,
            borderRadius: BorderRadius.circular(12),
            child: ExpansionTile(
              key: const Key('spot-phrase-list'),
              title: const Text('Choose phrases from a list'),
              subtitle: const Text(
                'Optional larger controls · Tab, then Space to mark',
              ),
              children: [
                for (final option in widget.challenge.options.where(
                  (item) => !item.id.endsWith('_none'),
                ))
                  CheckboxListTile(
                    key: Key('spot-choice-${option.id}'),
                    value: widget.selected.contains(option.id),
                    onChanged: (_) => widget.onSelect(option.id),
                    activeColor: AppColors.action,
                    title: Text(option.label),
                    controlAffinity: ListTileControlAffinity.leading,
                  ),
              ],
            ),
          ),
          const SizedBox(height: 12),
        ],
        if (widget.evaluated) ...[
          const Text(
            '✓ Correct choice · ! Missed clue · ? Not a warning sign here',
            style: TextStyle(height: 1.5),
          ),
          const SizedBox(height: 16),
          Text(
            'What each detail means',
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 12),
          for (final option in widget.challenge.options.where(
            (item) => !item.id.endsWith('_none'),
          )) ...[
            _clue(option.id, option.label, paper: false),
            const SizedBox(height: 10),
          ],
        ],
        if (_noneOption case final option?
            when !widget.evaluated ||
                widget.selected.contains(option.id) ||
                widget.challenge.correctOptionIds.contains(option.id)) ...[
          _clue(option.id, option.label, paper: false),
          const SizedBox(height: 10),
        ],
        if (!widget.evaluated)
          Semantics(
            liveRegion: true,
            child: Text(
              '${widget.selected.length} ${widget.selected.length == 1 ? 'detail marked' : 'details marked'}.',
              key: const Key('spot-selection-status'),
            ),
          ),
      ],
      if (plan.setting != SpotSetting.poster && !widget.evaluated)
        AnimatedBuilder(
          animation: _motion,
          builder: (context, _) => Wrap(
            spacing: 10,
            children: [
              TextButton.icon(
                key: const Key('spot-motion-toggle'),
                onPressed: reduced
                    ? null
                    : () => setState(() {
                        if (_motion.isAnimating) {
                          _motion.stop();
                        } else if (_motion.isCompleted) {
                          _motion.forward(from: 0);
                        } else {
                          _motion.forward();
                        }
                      }),
                icon: Icon(_motion.isAnimating ? Icons.pause : Icons.replay),
                label: Text(
                  reduced
                      ? 'Still scene · reduced motion'
                      : _motion.isAnimating
                      ? 'Pause motion'
                      : 'Replay motion',
                ),
              ),
            ],
          ),
        ),
    ],
  );

  LearningGameOption? get _noneOption {
    for (final item in widget.challenge.options) {
      if (item.id.endsWith('_none')) return item;
    }
    return null;
  }

  Widget _settingFrame() {
    final phone = plan.setting == SpotSetting.phone;
    final poster = plan.setting == SpotSetting.poster;
    return Container(
      key: Key('spot-scene-${widget.challenge.id}'),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0xff536075)),
      ),
      clipBehavior: Clip.antiAlias,
      child: CustomPaint(
        painter: _SurroundingsPainter(setting: plan.setting),
        child: Padding(
          padding: EdgeInsets.all(phone || poster ? 20 : 14),
          child: Align(
            alignment: Alignment.topCenter,
            child: ConstrainedBox(
              constraints: BoxConstraints(maxWidth: phone ? 440 : 840),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (plan.referenceLabel != null) ...[
                    Container(
                      key: Key('spot-reference-${widget.challenge.id}'),
                      margin: const EdgeInsets.only(bottom: 14),
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: const Color(0xfffff8e5),
                        border: Border.all(color: const Color(0xffb4a37e)),
                        borderRadius: BorderRadius.circular(6),
                      ),
                      child: Text(
                        '${plan.referenceLabel}\n${plan.referenceText}',
                        style: const TextStyle(color: _ink, height: 1.5),
                      ),
                    ),
                  ],
                  poster ? _posterFrame() : _deviceFrame(phone),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _deviceFrame(bool phone) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      Container(
        padding: EdgeInsets.all(phone ? 7 : 8),
        decoration: BoxDecoration(
          gradient: const LinearGradient(
            colors: [Color(0xff718096), Color(0xff121820), Color(0xff475160)],
          ),
          borderRadius: BorderRadius.circular(phone ? 32 : 15),
          boxShadow: const [
            BoxShadow(
              color: Color(0x66000000),
              blurRadius: 18,
              offset: Offset(0, 12),
            ),
          ],
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(phone ? 26 : 9),
          child: ColoredBox(
            color: _paper,
            child: DefaultTextStyle(
              style: const TextStyle(color: _ink, fontSize: 16, height: 1.5),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  phone ? _phoneStatus() : _desktopTabs(),
                  if (_opened)
                    AnimatedBuilder(
                      animation: _motion,
                      child: _sceneContent(),
                      builder: (context, child) {
                        final progress = reduced
                            ? 1.0
                            : Curves.easeOutCubic.transform(_motion.value);
                        return Transform.translate(
                          offset: phone
                              ? Offset(18 * (1 - progress), 0)
                              : Offset(0, -10 * (1 - progress)),
                          child: Opacity(
                            opacity: 0.6 + 0.4 * progress,
                            child: child,
                          ),
                        );
                      },
                    )
                  else
                    _arrivalPreview(),
                  if (phone)
                    Padding(
                      padding: const EdgeInsets.all(14),
                      child: Center(
                        child: Container(
                          width: 90,
                          height: 5,
                          decoration: BoxDecoration(
                            color: _ink,
                            borderRadius: BorderRadius.circular(8),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ),
      ),
      if (!phone)
        const ExcludeSemantics(
          child: SizedBox(
            height: 38,
            width: double.infinity,
            child: CustomPaint(painter: _KeyboardPainter()),
          ),
        ),
    ],
  );

  Widget _phoneStatus() => Container(
    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
    color: const Color(0xffeef1f5),
    child: const Row(
      children: [
        Text(
          '9:41',
          style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
        ),
        Spacer(),
        ExcludeSemantics(
          child: Icon(Icons.signal_cellular_alt, size: 16, color: _ink),
        ),
        SizedBox(width: 5),
        ExcludeSemantics(child: Icon(Icons.wifi, size: 16, color: _ink)),
        SizedBox(width: 5),
        ExcludeSemantics(
          child: Icon(Icons.battery_full, size: 18, color: _ink),
        ),
      ],
    ),
  );

  Widget _desktopTabs() => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Container(
        color: const Color(0xffdfe5ed),
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        child: Row(
          children: [
            Icon(
              plan.setting == SpotSetting.mail
                  ? Icons.mail_outline
                  : Icons.web_asset,
              color: _muted,
              size: 17,
            ),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                plan.setting == SpotSetting.document
                    ? 'Document preview'
                    : plan.setting == SpotSetting.mail
                    ? 'Mail · Inbox'
                    : 'Saved screen · Practice',
                style: const TextStyle(fontSize: 13, color: _ink),
              ),
            ),
            const ExcludeSemantics(
              child: Icon(Icons.more_horiz, color: _muted, size: 20),
            ),
          ],
        ),
      ),
      if (plan.setting == SpotSetting.browser)
        Container(
          padding: const EdgeInsets.all(10),
          color: const Color(0xffedf0f4),
          child: Row(
            children: [
              const ExcludeSemantics(
                child: Icon(Icons.arrow_back, color: _muted, size: 18),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  'Practice picture · no live website',
                  style: const TextStyle(fontSize: 13, color: _muted),
                ),
              ),
            ],
          ),
        ),
    ],
  );

  Widget _arrivalPreview() => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 34),
    child: Column(
      children: [
        Icon(
          plan.setting == SpotSetting.mail
              ? Icons.mark_email_unread_outlined
              : plan.setting == SpotSetting.document
              ? Icons.description_outlined
              : plan.setting == SpotSetting.phone
              ? Icons.notifications_none
              : Icons.web_asset_outlined,
          color: _blue,
          size: 48,
        ),
        const SizedBox(height: 26),
        AnimatedBuilder(
          animation: _motion,
          builder: (context, child) => Transform.translate(
            offset: Offset(
              0,
              reduced ? 0 : -18 * (1 - Curves.easeOut.transform(_motion.value)),
            ),
            child: child,
          ),
          child: Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: _line),
              boxShadow: const [
                BoxShadow(
                  color: Color(0x17000000),
                  blurRadius: 14,
                  offset: Offset(0, 5),
                ),
              ],
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  plan.sender,
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 6),
                Text(plan.subject),
              ],
            ),
          ),
        ),
      ],
    ),
  );

  Widget _sceneContent() => switch (plan.setting) {
    SpotSetting.phone => _phoneMessage(),
    SpotSetting.mail => _mailMessage(),
    SpotSetting.browser => _browserPage(),
    SpotSetting.document => _document(),
    SpotSetting.poster => throw StateError('Poster uses its physical frame'),
  };

  Widget _message(int index) => InspectableMessage(
    key: Key('spot-message-${widget.challenge.id}-$index'),
    text: widget.challenge.surfaceLines[index],
    options: widget.challenge.options
        .where((item) => !item.id.endsWith('_none'))
        .toList(),
    selected: widget.selected,
    correct: widget.challenge.correctOptionIds.toSet(),
    evaluated: widget.evaluated,
    onSelect: widget.onSelect,
  );

  Widget _clue(String id, String text, {String? caption, bool paper = true}) {
    final option = widget.challenge.options.singleWhere(
      (item) => item.id == id,
    );
    return _InspectableDetail(
      option: option,
      text: text,
      caption: caption,
      selected: widget.selected.contains(id),
      evaluated: widget.evaluated,
      correct: widget.challenge.correctOptionIds.contains(id),
      reassuring: id.endsWith('_none'),
      paper: paper,
      onSelect: () => widget.onSelect(id),
    );
  }

  Widget _pad(List<Widget> children) => Padding(
    padding: const EdgeInsets.all(16),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: children,
    ),
  );

  Widget _mailMessage() => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Container(
        padding: const EdgeInsets.all(12),
        color: const Color(0xfff0f3f7),
        child: const Text(
          'INBOX  /  READING A MESSAGE',
          style: TextStyle(color: _muted, fontSize: 11, letterSpacing: 1),
        ),
      ),
      _pad([
        Text(
          plan.subject,
          style: const TextStyle(fontSize: 23, fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 16),
        const Text('FROM', style: TextStyle(color: _muted, fontSize: 11)),
        _message(0),
        const Text('To: me', style: TextStyle(color: _muted, fontSize: 13)),
        const Divider(color: _line, height: 28),
        _message(1),
        if (widget.challenge.id == 'rf_school') ...[
          const Divider(color: _line, height: 28),
          const Text(
            'YOUR SEPARATE CHECK',
            style: TextStyle(color: _muted, fontSize: 11),
          ),
          _message(2),
        ],
        const SizedBox(height: 24),
        const Text(
          'End of message',
          style: TextStyle(color: _muted, fontSize: 12),
        ),
      ]),
    ],
  );

  Widget _phoneMessage() => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Container(
        padding: const EdgeInsets.all(16),
        color: const Color(0xfff0f3f7),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                const Icon(Icons.chevron_left, color: _blue),
                Expanded(
                  child: Text(
                    widget.challenge.id == 'rf_social'
                        ? 'Saved picture'
                        : 'Messages',
                    style: const TextStyle(color: _blue, fontSize: 13),
                  ),
                ),
                const Icon(Icons.more_horiz, color: _muted),
              ],
            ),
            const SizedBox(height: 12),
            _message(0),
          ],
        ),
      ),
      Container(
        margin: const EdgeInsets.fromLTRB(12, 18, 20, 26),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: const Color(0xffe7edf5),
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(4),
            topRight: Radius.circular(18),
            bottomLeft: Radius.circular(18),
            bottomRight: Radius.circular(18),
          ),
          border: Border.all(color: const Color(0xffd2dbe8)),
        ),
        child: _message(1),
      ),
      if (widget.challenge.id == 'rf_benign_schedule') ...[
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 14),
          child: OutlinedButton.icon(
            key: const Key('spot-open-calendar'),
            style: OutlinedButton.styleFrom(
              foregroundColor: _blue,
              side: const BorderSide(color: _blue),
            ),
            onPressed: () => setState(() => _calendar = !_calendar),
            icon: const Icon(Icons.calendar_month_outlined),
            label: Text(
              _calendar
                  ? 'Hide the known team calendar'
                  : 'Compare the known team calendar',
            ),
          ),
        ),
        if (_calendar || widget.evaluated)
          Container(
            key: const Key('spot-independent-calendar'),
            margin: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              border: Border.all(color: _line),
              borderRadius: BorderRadius.circular(10),
              color: Colors.white,
            ),
            child: _pad([
              const Text(
                'FAMILY’S SAVED TEAM CALENDAR',
                style: TextStyle(fontSize: 11, color: _muted),
              ),
              const SizedBox(height: 12),
              _message(2),
              const SizedBox(height: 8),
              const Text(
                'Opened separately, not from the message.',
                style: TextStyle(color: _muted, fontSize: 12),
              ),
            ]),
          ),
      ],
    ],
  );

  Widget _browserPage() {
    if (widget.challenge.id == 'rf_support') {
      return Stack(
        children: [
          const Positioned.fill(
            child: ExcludeSemantics(
              child: CustomPaint(painter: _PageBehindWarningPainter()),
            ),
          ),
          Container(
            margin: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white,
              border: Border.all(color: const Color(0xff8c3b22), width: 2),
              borderRadius: BorderRadius.circular(8),
              boxShadow: const [
                BoxShadow(color: Color(0x44000000), blurRadius: 18),
              ],
            ),
            child: _pad([
              const Icon(
                Icons.warning_amber_rounded,
                color: Color(0xff943511),
                size: 44,
              ),
              _message(0),
              const SizedBox(height: 14),
              _message(1),
              const SizedBox(height: 16),
              const Text(
                'Practice picture, not a warning about your device.',
                style: TextStyle(fontSize: 12, color: _muted),
              ),
            ]),
          ),
        ],
      );
    }
    return _pad([
      const Text('ADDRESS BAR', style: TextStyle(color: _muted, fontSize: 11)),
      _message(0),
      const Divider(color: _line, height: 32),
      const Icon(Icons.shield_outlined, color: _blue, size: 40),
      const SizedBox(height: 12),
      _message(1),
      const SizedBox(height: 18),
      _message(2),
      const SizedBox(height: 22),
      const Text('PASSWORD', style: TextStyle(fontSize: 11, color: _muted)),
      Container(
        margin: const EdgeInsets.only(top: 6, bottom: 12),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          border: Border.all(color: _line),
          borderRadius: BorderRadius.circular(8),
        ),
        child: const Text(
          'No typing in this practice picture',
          style: TextStyle(color: _muted, fontSize: 13),
        ),
      ),
      const Text(
        'Sign in',
        textAlign: TextAlign.center,
        style: TextStyle(color: _blue, fontWeight: FontWeight.bold),
      ),
    ]);
  }

  Widget _document() => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      _pad([
        const Text('FROM', style: TextStyle(color: _muted, fontSize: 11)),
        _message(0),
        const Divider(color: _line, height: 28),
        const Text(
          'ATTACHMENT · Payroll.xlsx',
          style: TextStyle(color: _muted),
        ),
        const SizedBox(height: 8),
        const Text(
          'Protected view · Editing and macros are off',
          style: TextStyle(color: _muted, fontSize: 13),
        ),
      ]),
      Container(
        padding: const EdgeInsets.all(16),
        color: const Color(0xffffedba),
        child: _message(1),
      ),
      Container(
        height: 145,
        margin: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: Colors.white,
          border: Border.all(color: _line),
        ),
        child: const ExcludeSemantics(
          child: CustomPaint(painter: _DocumentGridPainter()),
        ),
      ),
      const Padding(
        padding: EdgeInsets.fromLTRB(16, 0, 16, 16),
        child: Text(
          'Drawing only. No document is downloaded or run.',
          style: TextStyle(color: _muted, fontSize: 12),
        ),
      ),
    ],
  );

  Widget _posterFrame() => DefaultTextStyle(
    style: const TextStyle(color: _ink, fontSize: 16, height: 1.5),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            gradient: const LinearGradient(
              colors: [Color(0xffd3d4ce), Color(0xff666e72), Color(0xffdce0df)],
            ),
            borderRadius: BorderRadius.circular(5),
            boxShadow: const [
              BoxShadow(
                color: Color(0x66000000),
                offset: Offset(4, 9),
                blurRadius: 14,
              ),
            ],
          ),
          child: Container(
            padding: const EdgeInsets.all(20),
            decoration: const BoxDecoration(color: Color(0xfffffbed)),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [_MountingBolt(), _MountingBolt()],
                ),
                const SizedBox(height: 16),
                const Icon(
                  Icons.local_parking,
                  color: Color(0xff294d48),
                  size: 44,
                ),
                const Text(
                  'PARKING PAYMENT UPDATE',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontWeight: FontWeight.w900,
                    fontSize: 24,
                    height: 1.2,
                    letterSpacing: 1,
                  ),
                ),
                const SizedBox(height: 22),
                const Text(
                  'Original printed address: park-meadow.invalid',
                  style: TextStyle(color: _muted, fontSize: 13),
                ),
                const SizedBox(height: 12),
                Stack(
                  children: [
                    const Positioned(
                      top: 0,
                      left: 0,
                      child: ExcludeSemantics(
                        child: Icon(
                          Icons.qr_code_2,
                          color: Color(0xff70736b),
                          size: 130,
                        ),
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.only(top: 24, left: 20),
                      child: Transform.rotate(
                        angle: -0.035,
                        child: Container(
                          padding: const EdgeInsets.all(14),
                          decoration: BoxDecoration(
                            color: Colors.white,
                            border: Border.all(color: const Color(0xff909489)),
                            boxShadow: const [
                              BoxShadow(
                                color: Color(0x33000000),
                                offset: Offset(3, 3),
                                blurRadius: 3,
                              ),
                            ],
                          ),
                          child: Column(
                            children: [
                              const ExcludeSemantics(
                                child: Icon(
                                  Icons.qr_code_2,
                                  color: _ink,
                                  size: 96,
                                ),
                              ),
                              if (_opened)
                                _message(1)
                              else
                                const Text(
                                  'Scan this sticker to pay the parking fee.',
                                ),
                              const Text(
                                'Practice drawing · not scannable',
                                style: TextStyle(color: _muted, fontSize: 11),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 20),
                if (_opened) ...[
                  _message(2),
                ] else
                  const Text(
                    'Complete payment within 5 minutes to avoid a penalty.',
                    textAlign: TextAlign.center,
                  ),
                const SizedBox(height: 18),
                const Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [_MountingBolt(), _MountingBolt()],
                ),
              ],
            ),
          ),
        ),
        if (_opened)
          Container(
            margin: const EdgeInsets.only(top: 20),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: _paper,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: _line, width: 3),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Row(
                  children: [
                    Icon(Icons.phone_android, color: _blue),
                    SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Pretend phone preview',
                        style: TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                _message(3),
                const SizedBox(height: 8),
                const Text(
                  'Nothing is scanned or opened.',
                  style: TextStyle(color: _muted, fontSize: 12),
                ),
              ],
            ),
          ),
      ],
    ),
  );
}

class _InspectableDetail extends StatelessWidget {
  const _InspectableDetail({
    required this.option,
    required this.text,
    required this.caption,
    required this.selected,
    required this.evaluated,
    required this.correct,
    required this.reassuring,
    required this.paper,
    required this.onSelect,
  });
  final LearningGameOption option;
  final String text;
  final String? caption;
  final bool selected;
  final bool evaluated;
  final bool correct;
  final bool reassuring;
  final bool paper;
  final VoidCallback onSelect;

  @override
  Widget build(BuildContext context) {
    final base = paper ? _ink : AppColors.textPrimary;
    final color = evaluated && correct
        ? selected
              ? paper
                    ? const Color(0xff226342)
                    : AppColors.protective
              : paper
              ? const Color(0xff9c3026)
              : AppColors.destructive
        : evaluated && selected
        ? paper
              ? const Color(0xff775200)
              : AppColors.caution
        : selected
        ? paper
              ? _blue
              : AppColors.action
        : paper
        ? _muted
        : AppColors.textSecondary;
    final status = !evaluated
        ? selected
              ? 'Marked'
              : 'Mark detail'
        : correct
        ? selected
              ? reassuring
                    ? 'Correct: no warning signs shown'
                    : 'Correctly found'
              : reassuring
              ? 'No warning signs shown: this was the answer'
              : 'Warning clue missed'
        : selected
        ? reassuring
              ? 'There are warning signs to check'
              : 'Not a warning clue on its own here'
        : 'A detail to read, not a warning clue here';
    return Semantics(
      container: true,
      button: true,
      excludeSemantics: true,
      onTap: evaluated ? null : onSelect,
      selected: selected,
      enabled: !evaluated,
      label: '${caption == null ? '' : '$caption: '}$text',
      hint: evaluated
          ? '$status. ${option.detail}'
          : 'Mark or unmark this detail; this never opens or sends anything.',
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          key: Key(
            '${evaluated && !reassuring ? 'spot-review' : 'scene-region'}-${option.id}',
          ),
          onTap: evaluated ? null : onSelect,
          borderRadius: BorderRadius.circular(7),
          child: Container(
            constraints: const BoxConstraints(minHeight: 48),
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: selected || evaluated
                  ? color.withValues(alpha: 0.08)
                  : paper
                  ? Colors.white.withValues(alpha: 0.55)
                  : AppColors.surfaceRaised,
              borderRadius: BorderRadius.circular(7),
              border: Border.all(
                color: selected || evaluated
                    ? color
                    : paper
                    ? _line
                    : AppColors.subtleBorder,
                width: selected ? 2 : 1,
              ),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                if (caption != null) ...[
                  Text(
                    caption!,
                    style: TextStyle(
                      color: paper ? _muted : AppColors.textSecondary,
                      fontSize: 11,
                      letterSpacing: 0.5,
                    ),
                  ),
                  const SizedBox(height: 4),
                ],
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: Text(
                        text,
                        style: TextStyle(
                          color: base,
                          fontSize: 16,
                          height: 1.5,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    ExcludeSemantics(
                      child: Icon(
                        evaluated && correct && selected
                            ? Icons.check_circle_outline
                            : evaluated && correct
                            ? Icons.flag_outlined
                            : evaluated && selected
                            ? Icons.help_outline
                            : selected
                            ? Icons.check_circle_outline
                            : Icons.touch_app_outlined,
                        size: 20,
                        color: color,
                      ),
                    ),
                  ],
                ),
                if (selected || evaluated) ...[
                  const SizedBox(height: 6),
                  Text(
                    status,
                    key: Key('spot-state-${option.id}'),
                    style: TextStyle(
                      color: color,
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ],
                if (evaluated) ...[
                  const SizedBox(height: 8),
                  Text(
                    option.detail,
                    style: TextStyle(color: base, height: 1.5),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _MountingBolt extends StatelessWidget {
  const _MountingBolt();
  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: Container(
      width: 10,
      height: 10,
      decoration: const BoxDecoration(
        shape: BoxShape.circle,
        gradient: LinearGradient(
          colors: [Color(0xffc0c4c1), Color(0xff626762)],
        ),
      ),
      child: const Center(
        child: SizedBox(
          width: 6,
          height: 1,
          child: ColoredBox(color: Color(0xff454b49)),
        ),
      ),
    ),
  );
}

class _SurroundingsPainter extends CustomPainter {
  const _SurroundingsPainter({required this.setting});
  final SpotSetting setting;
  @override
  void paint(Canvas canvas, Size size) {
    final poster = setting == SpotSetting.poster;
    final rect = Offset.zero & size;
    canvas.drawRect(
      rect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: poster
              ? [
                  const Color(0xff7b8986),
                  const Color(0xffa4ae9f),
                  const Color(0xff5c6962),
                ]
              : [
                  const Color(0xff9b8066),
                  const Color(0xffd0b99a),
                  const Color(0xff8d715e),
                ],
        ).createShader(rect),
    );
    final grain = Paint()
      ..color = const Color(0x20000000)
      ..strokeWidth = 1;
    if (poster) {
      for (double y = 0; y < size.height; y += 70) {
        canvas.drawLine(Offset(0, y), Offset(size.width, y), grain);
        for (
          double x = ((y / 70).round().isEven ? 0 : 90);
          x < size.width;
          x += 180
        ) {
          canvas.drawLine(Offset(x, y), Offset(x, y + 70), grain);
        }
      }
    } else {
      for (double y = 6; y < size.height; y += 13) {
        final path = Path()..moveTo(0, y);
        for (double x = 0; x < size.width; x += 24) {
          path.lineTo(x, y + math.sin(x / 84 + y) * 2);
        }
        canvas.drawPath(path, grain..style = PaintingStyle.stroke);
      }
    }
  }

  @override
  bool shouldRepaint(_SurroundingsPainter oldDelegate) =>
      setting != oldDelegate.setting;
}

class _KeyboardPainter extends CustomPainter {
  const _KeyboardPainter();
  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    canvas.drawRRect(
      RRect.fromRectAndRadius(rect, const Radius.circular(7)),
      Paint()
        ..shader = const LinearGradient(
          colors: [Color(0xffb4bcc6), Color(0xff737f8e)],
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
        ).createShader(rect),
    );
    final keyPaint = Paint()..color = const Color(0xff46515f);
    for (var row = 0; row < 3; row++) {
      for (var key = 0; key < 16; key++) {
        final w = size.width / 19;
        canvas.drawRRect(
          RRect.fromRectAndRadius(
            Rect.fromLTWH(w + key * w * 1.04, 4 + row * 8, w * 0.82, 5),
            const Radius.circular(1),
          ),
          keyPaint,
        );
      }
    }
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: Offset(size.width / 2, 32),
          width: size.width * 0.28,
          height: 4,
        ),
        const Radius.circular(1),
      ),
      keyPaint,
    );
  }

  @override
  bool shouldRepaint(_KeyboardPainter oldDelegate) => false;
}

class _PageBehindWarningPainter extends CustomPainter {
  const _PageBehindWarningPainter();
  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(
      Offset.zero & size,
      Paint()..color = const Color(0xffc6cdd4),
    );
    for (var i = 0; i < 12; i++) {
      canvas.drawRect(
        Rect.fromLTWH(
          10,
          18 + i * 36,
          size.width * (i % 3 == 0 ? 0.8 : 0.64),
          9,
        ),
        Paint()..color = const Color(0xffa3aeb9),
      );
    }
  }

  @override
  bool shouldRepaint(_PageBehindWarningPainter oldDelegate) => false;
}

class _DocumentGridPainter extends CustomPainter {
  const _DocumentGridPainter();
  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(
      Rect.fromLTWH(0, 0, size.width, 22),
      Paint()..color = const Color(0xffe2e8f0),
    );
    final pen = Paint()
      ..color = const Color(0xffc8d1db)
      ..strokeWidth = 1;
    for (var row = 1; row < 7; row++) {
      canvas.drawLine(Offset(0, row * 22), Offset(size.width, row * 22), pen);
    }
    for (var col = 1; col < 4; col++) {
      canvas.drawLine(
        Offset(size.width * col / 4, 0),
        Offset(size.width * col / 4, size.height),
        pen,
      );
    }
  }

  @override
  bool shouldRepaint(_DocumentGridPainter oldDelegate) => false;
}
