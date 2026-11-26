import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../domain/learning_game_models.dart';
import '../motion_study/walk_phone_motion.dart';
import '../motion_study/walk_phone_painter.dart';

/// Presentation for ONE governed story. It never performs the pictured calls,
/// sends codes, opens a banking service, or changes the outcome/score.
class BankStoryScene extends StatelessWidget {
  const BankStoryScene({
    required this.progress,
    required this.branch,
    required this.outcome,
    required this.narrative,
    required this.reducedMotion,
    super.key,
  });

  final double progress;
  final LearningGameDecisionBranch? branch;
  final LearningGameDecisionOutcome? outcome;
  final String narrative;
  final bool reducedMotion;

  @override
  Widget build(BuildContext context) {
    final opening = branch == null;
    final beat = BankPhoneBeat.at(branch?.choiceId, outcome?.id, progress);
    final frame = WalkPhoneFrame.at(
      opening ? progress * motionReadingReadyTime : motionStudyDuration,
    );
    final reaction = outcome == null
        ? WalkPhoneReaction.neutral
        : outcome!.success
        ? WalkPhoneReaction.relieved
        : WalkPhoneReaction.concerned;
    final reveal = opening ? progress >= .68 : true;
    return Column(
      key: const Key('bank-story-scene'),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        LayoutBuilder(
          builder: (context, constraints) {
            final wide = constraints.maxWidth >= 820;
            final sceneWidth = wide
                ? (constraints.maxWidth - 20) * .62
                : constraints.maxWidth;
            final scene = ClipRRect(
              borderRadius: BorderRadius.circular(18),
              child: SizedBox(
                height: sceneWidth * 470 / 760,
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    Semantics(
                      label: opening
                          ? frame.description
                          : 'The same person holds the phone while ${beat.sceneLabel.toLowerCase()}.',
                      image: true,
                      child: CustomPaint(
                        key: const Key('bank-approved-character'),
                        painter: WalkPhonePainter(
                          frame,
                          reaction: reaction,
                          reactionProgress: Curves.easeInOut.transform(
                            progress,
                          ),
                        ),
                      ),
                    ),
                    Positioned(
                      left: 12,
                      top: 12,
                      right: 12,
                      child: Align(
                        alignment: Alignment.topLeft,
                        child: DecoratedBox(
                          decoration: BoxDecoration(
                            color: const Color(0xee172839),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Padding(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 12,
                              vertical: 8,
                            ),
                            child: Text(
                              beat.sceneLabel,
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 14,
                              ),
                            ),
                          ),
                        ),
                      ),
                    ),
                    if (outcome?.success == true && !reducedMotion)
                      IgnorePointer(
                        child: ExcludeSemantics(
                          child: CustomPaint(
                            key: const Key('bank-success-confetti'),
                            painter: _BankConfetti(progress),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            );
            final phone = _PhoneCloseUp(
              beat: beat,
              reveal: reveal,
              progress: progress,
              reducedMotion: reducedMotion,
            );
            return wide
                ? Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(flex: 62, child: scene),
                      const SizedBox(width: 20),
                      Expanded(flex: 38, child: phone),
                    ],
                  )
                : Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [scene, const SizedBox(height: 14), phone],
                  );
          },
        ),
        if (!opening) ...[
          const SizedBox(height: 12),
          Semantics(
            liveRegion: true,
            child: Text(
              narrative,
              key: const Key('decision-story-message'),
              style: const TextStyle(fontSize: 17, height: 1.5),
            ),
          ),
        ],
      ],
    );
  }
}

/// Exact IDs bind each pictured event to the existing three branches/six ends.
/// No risk judgment is inferred from colors or an option's position.
@immutable
class BankPhoneBeat {
  const BankPhoneBeat(
    this.sceneLabel,
    this.title,
    this.body, {
    this.call = false,
    this.card = false,
    this.noticeTitle,
    this.noticeBody,
    this.sent = false,
    this.icon = Icons.phone_in_talk_outlined,
  });
  final String sceneLabel, title, body;
  final bool call, card, sent;
  final String? noticeTitle, noticeBody;
  final IconData icon;

  static BankPhoneBeat at(String? choice, String? ending, double t) {
    if (choice == null) {
      if (t < .68) {
        return const BankPhoneBeat(
          'An unexpected call',
          'Bank security',
          'Incoming call',
          call: true,
        );
      }
      return BankPhoneBeat(
        'The caller asks for a code',
        'Bank security',
        '“Hi, Alex. A transfer is waiting on your account. Read me the sign-in code we just sent so I can stop it.”',
        call: true,
        noticeTitle: t >= .84 ? 'Bank message · Sign-in code' : null,
        noticeBody: '••• •••\nUse this code to sign in. Do not share it.',
      );
    }
    if (ending != null) {
      switch (ending) {
        case 'wwyd_bank_code_lock':
          return t < .45
              ? _independentCall(t / .45)
              : const BankPhoneBeat(
                  'The bank locks the account',
                  'Account locked',
                  'Bank support is reviewing the new sign-in.',
                  icon: Icons.lock_outline,
                  noticeTitle: 'The code was already shared',
                  noticeBody:
                      'Locking the account can limit harm. It does not undo the disclosure.',
                );
        case 'wwyd_bank_call_report':
          return BankPhoneBeat(
            'You report the call',
            'Bank support',
            t < .45
                ? '“Someone called me and asked for a sign-in code.”'
                : '“We have recorded your report. Let’s review your account activity together.”',
            call: true,
            noticeTitle: t >= .45 ? 'Account activity reviewed' : null,
            noticeBody: 'No transfer is pending in this story.',
          );
        case 'wwyd_bank_wait_end':
          return _independentCall(t);
        case 'wwyd_bank_call_callback':
          return BankPhoneBeat(
            'You call the original number again',
            t < .4 ? 'Calling the original number…' : 'Original caller',
            t < .4
                ? 'The bank-support call has ended.'
                : '“You called back. Now follow my instructions.”',
            call: true,
          );
        case 'wwyd_bank_code_more':
          return BankPhoneBeat(
            'The caller asks for another approval',
            'Original caller',
            '“There is one more step. Approve the message that just appeared.”',
            call: true,
            noticeTitle: t >= .4 ? 'Another approval request' : null,
            noticeBody: 'The caller is still setting the pace.',
          );
        case 'wwyd_bank_wait_believe':
          return BankPhoneBeat(
            'You approve the request',
            'Banking app',
            t < .45 ? 'Sending approval…' : 'Approval sent',
            sent: t < .45,
            icon: Icons.account_balance_outlined,
            noticeTitle: t >= .45 ? 'Transfer warning' : null,
            noticeBody: 'A new transfer warning appears after the approval.',
          );
        default:
          throw StateError('Unsupported bank ending');
      }
    }
    switch (choice) {
      case 'wwyd_bank_code':
        return BankPhoneBeat(
          'You read the code aloud',
          'Original caller',
          t < .45
              ? 'Your sign-in code → caller'
              : '“I heard the code. Stay on the line.”',
          call: true,
          sent: t < .45,
          noticeTitle: t >= .45 ? 'Banking app · New sign-in attempt' : null,
          noticeBody: 'A device you do not recognize is trying to sign in.',
        );
      case 'wwyd_bank_call':
        return _independentCall(t);
      case 'wwyd_bank_wait':
        return BankPhoneBeat(
          'You open the banking app',
          'Banking app',
          'Pending transfers: 0',
          icon: Icons.account_balance_outlined,
          noticeTitle: t >= .35 ? 'Original caller · Still on speaker' : null,
          noticeBody: '“The app is delayed. Read me another code.”',
        );
      default:
        throw StateError('Unsupported bank choice');
    }
  }

  static BankPhoneBeat _independentCall(double t) {
    if (t < .28) {
      return const BankPhoneBeat(
        'You end the original call',
        'Call ended',
        'The original caller is disconnected.',
        icon: Icons.call_end_outlined,
      );
    }
    if (t < .62) {
      return const BankPhoneBeat(
        'You use the number printed on your card',
        'Calling bank support…',
        'Dialing the number from the card, not from the caller.',
        card: true,
        icon: Icons.credit_card,
      );
    }
    return const BankPhoneBeat(
      'Bank support answers',
      'Bank support',
      '“No transfer is pending. We did not ask you to read a sign-in code.”',
      call: true,
      card: true,
    );
  }
}

class _PhoneCloseUp extends StatelessWidget {
  const _PhoneCloseUp({
    required this.beat,
    required this.reveal,
    required this.progress,
    required this.reducedMotion,
  });
  final BankPhoneBeat beat;
  final bool reveal, reducedMotion;
  final double progress;

  @override
  Widget build(BuildContext context) => Semantics(
    container: true,
    label: 'Phone close-up',
    child: Container(
      key: const Key('bank-phone-close-up'),
      padding: const EdgeInsets.all(8),
      decoration: BoxDecoration(
        color: const Color(0xff17212d),
        borderRadius: BorderRadius.circular(28),
        border: Border.all(color: const Color(0xff788b9a), width: 2),
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(20),
        child: ColoredBox(
          color: const Color(0xfff4f6fa),
          child: DefaultTextStyle(
            style: const TextStyle(
              color: Color(0xff1c2938),
              fontSize: 16,
              height: 1.45,
            ),
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Row(
                    children: [
                      Text(
                        '9:41',
                        style: TextStyle(fontWeight: FontWeight.w700),
                      ),
                      Spacer(),
                      Icon(
                        Icons.signal_cellular_alt,
                        size: 16,
                        color: Color(0xff263c50),
                      ),
                      SizedBox(width: 6),
                      Icon(
                        Icons.battery_full,
                        size: 16,
                        color: Color(0xff263c50),
                      ),
                    ],
                  ),
                  const SizedBox(height: 22),
                  Center(
                    child: CircleAvatar(
                      radius: 28,
                      backgroundColor: const Color(0xffdfe9f4),
                      child: Icon(
                        beat.icon,
                        size: 28,
                        color: const Color(0xff234c70),
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    beat.title,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  if (beat.call)
                    Padding(
                      padding: const EdgeInsets.only(top: 4),
                      child: Text(
                        reveal ? 'Speaker on · Call captions' : 'Incoming call',
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontSize: 13,
                          color: Color(0xff485b6a),
                        ),
                      ),
                    ),
                  const SizedBox(height: 18),
                  if (reveal)
                    _paper(beat.body)
                  else
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 28),
                      child: Icon(
                        Icons.phone_in_talk,
                        size: 42,
                        color: Color(0xff356483),
                      ),
                    ),
                  if (beat.card) ...[
                    const SizedBox(height: 12),
                    Container(
                      key: const Key('bank-card-route'),
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: const Color(0xff203e61),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: const Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Icon(Icons.credit_card, color: Color(0xffeac777)),
                          SizedBox(height: 12),
                          Text(
                            'BANK CARD · SUPPORT',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          SizedBox(height: 5),
                          Text(
                            'Number printed on your card',
                            style: TextStyle(color: Colors.white),
                          ),
                          Text(
                            '••••  ••••  ••••',
                            style: TextStyle(color: Color(0xffc4d7ed)),
                          ),
                        ],
                      ),
                    ),
                  ],
                  if (beat.sent)
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      child: SizedBox(
                        height: 28,
                        child: ExcludeSemantics(
                          child: CustomPaint(
                            key: const Key('bank-code-transfer'),
                            painter: _TransferDots(progress, reducedMotion),
                          ),
                        ),
                      ),
                    ),
                  if (beat.noticeTitle != null) ...[
                    const SizedBox(height: 14),
                    _paper(beat.noticeBody!, title: beat.noticeTitle),
                  ],
                  const SizedBox(height: 20),
                  Center(
                    child: Container(
                      width: 78,
                      height: 4,
                      decoration: BoxDecoration(
                        color: const Color(0xff24384b),
                        borderRadius: BorderRadius.circular(3),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    ),
  );

  Widget _paper(String text, {String? title}) => Container(
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(12),
      border: Border.all(color: const Color(0xffccd5df)),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (title != null) ...[
          Text(
            title,
            style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
        ],
        Text(text),
      ],
    ),
  );
}

class _TransferDots extends CustomPainter {
  const _TransferDots(this.progress, this.reduced);
  final double progress;
  final bool reduced;
  @override
  void paint(Canvas canvas, Size size) {
    for (var i = 0; i < 6; i++) {
      final p = reduced
          ? .5
          : ((progress / .45 - i * .06) / .7).clamp(0.0, 1.0);
      canvas.drawCircle(
        Offset(8 + (size.width - 16) * Curves.easeInOut.transform(p), 14),
        3,
        Paint()..color = const Color(0xff355b80),
      );
    }
  }

  @override
  bool shouldRepaint(_TransferDots old) =>
      old.progress != progress || old.reduced != reduced;
}

class _BankConfetti extends CustomPainter {
  const _BankConfetti(this.progress);
  final double progress;
  @override
  void paint(Canvas canvas, Size size) {
    if (progress < .62 || progress >= 1) return;
    final t = (progress - .62) / .38;
    const colors = [
      Color(0xff4573ba),
      Color(0xffeac96b),
      Color(0xff5b9879),
      Color(0xffbd7393),
    ];
    for (var i = 0; i < 22; i++) {
      final x = size.width / 2 + math.sin(i * 2.4) * size.width * .45 * t;
      final y = size.height * (.1 + t * t * .8) + (i % 5) * 5;
      canvas.save();
      canvas.translate(x, y);
      canvas.rotate(i + t * 4);
      canvas.drawRect(
        const Rect.fromLTWH(-3, -2, 6, 4),
        Paint()..color = colors[i % colors.length].withValues(alpha: 1 - t),
      );
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_BankConfetti old) => old.progress != progress;
}
