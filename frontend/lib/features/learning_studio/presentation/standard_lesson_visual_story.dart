import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../domain/learning_studio_models.dart';
import 'professional_character.dart';

enum _StoryWorld {
  message,
  balance,
  verification,
  account,
  identity,
  pressure,
  payment,
  delivery,
  qr,
  screenshot,
  domain,
  encoding,
  lookalike,
  redirect,
  malware,
  network,
  incident,
}

final class _StoryPlan {
  const _StoryPlan({
    required this.world,
    required this.arrival,
    required this.effect,
    required this.response,
    required this.teaching,
  });

  final _StoryWorld world;
  final String arrival;
  final String effect;
  final String response;
  final String teaching;
}

const _plans = <String, _StoryPlan>{
  'phishing_basics': _StoryPlan(
    world: _StoryWorld.message,
    arrival: 'A believable story arrives with a button or request.',
    effect: 'Trust in the story pulls the person toward an unsafe action.',
    response: 'Pause. Check with the person or company another way.',
    teaching: 'Phishing is the whole interaction: story, request, and action.',
  ),
  'risk_vs_confidence': _StoryPlan(
    world: _StoryWorld.balance,
    arrival: 'A message supplies several warning signs, but not every fact.',
    effect: 'Risk can rise while confidence stays limited by missing evidence.',
    response: 'Treat danger and certainty as two separate questions.',
    teaching:
        'A message can have serious warning signs even when some details are missing.',
  ),
  'safe_verification': _StoryPlan(
    world: _StoryWorld.verification,
    arrival: 'A message offers its own link, number, or reply route.',
    effect:
        'Following it lets the sender control both the claim and the check.',
    response:
        'Leave the message and open a known app, site, or contact yourself.',
    teaching:
        'Use an app or phone number you already know, not one the sender gave you.',
  ),
  'password_account_security': _StoryPlan(
    world: _StoryWorld.account,
    arrival: 'One reused password reaches an imitation sign-in form.',
    effect: 'The same secret can unlock more than one account.',
    response:
        'Use unique passwords and recover the account from trusted settings.',
    teaching: 'Unique passwords contain the damage when one secret is exposed.',
  ),
  'mfa_basics': _StoryPlan(
    world: _StoryWorld.account,
    arrival: 'A password is entered and a real approval code appears.',
    effect:
        'Sharing or approving the code opens the second lock for someone else.',
    response: 'Keep codes private and deny prompts you did not start.',
    teaching: 'MFA helps only when the second factor stays under your control.',
  ),
  'personal_information_safety': _StoryPlan(
    world: _StoryWorld.identity,
    arrival: 'Small facts collect from profiles, forms, and conversations.',
    effect: 'Together, those details could help someone pretend to be you.',
    response:
        'Check who needs your personal details and why before sharing them.',
    teaching:
        'Ordinary details become powerful when an attacker combines them.',
  ),
  'lookalike_domains': _StoryPlan(
    world: _StoryWorld.lookalike,
    arrival: 'A nearly familiar domain appears beside a trusted brand name.',
    effect: 'Visual similarity can make a different owner feel familiar.',
    response:
        'Slow down and compare the registered domain character by character.',
    teaching:
        'A name can look familiar without belonging to the expected owner.',
  ),
  'urgency_and_pressure': _StoryPlan(
    world: _StoryWorld.pressure,
    arrival: 'A countdown, threat, or deadline suddenly appears.',
    effect: 'The rush makes acting now feel easier than stopping to check.',
    response: 'Pause and check whether the problem is real before you act.',
    teaching: 'Urgency is a decision tactic, not proof that the claim is real.',
  ),
  'credential_requests': _StoryPlan(
    world: _StoryWorld.account,
    arrival: 'An unexpected prompt asks for a password, code, or sign-in.',
    effect: 'The requested secret would give another person account access.',
    response: 'Close the prompt and open account settings yourself.',
    teaching:
        'The requested action matters more than a polished security theme.',
  ),
  'payment_scams': _StoryPlan(
    world: _StoryWorld.payment,
    arrival: 'A fee, reward, or loss threat turns into a payment request.',
    effect:
        'A small first payment can expose card details or begin larger demands.',
    response:
        'Stop before paying. Check your order or bill in the app you normally use.',
    teaching: 'Look past the amount to who chose the payment route.',
  ),
  'delivery_scams': _StoryPlan(
    world: _StoryWorld.delivery,
    arrival: 'A package notice appears while someone is expecting a delivery.',
    effect: 'Good timing makes a surprise fee or login request feel routine.',
    response: 'Open the store or carrier app without using the message link.',
    teaching:
        'Expected context can make a false delivery problem more convincing.',
  ),
  'qr_phishing': _StoryPlan(
    world: _StoryWorld.qr,
    arrival: 'A sticker hides a destination behind a square code.',
    effect:
        'Scanning moves the person toward a page they could not inspect first.',
    response: 'Preview the decoded content and verify the poster owner.',
    teaching: 'A QR code is concealed content, not proof of who placed it.',
  ),
  'message_impersonation': _StoryPlan(
    world: _StoryWorld.identity,
    arrival: 'A familiar name, logo, or writing style appears in a message.',
    effect: 'The borrowed identity makes an unusual request feel trustworthy.',
    response: 'Contact the person using a number you already had.',
    teaching: 'A familiar name does not prove who sent the message.',
  ),
  'screenshot_scams': _StoryPlan(
    world: _StoryWorld.screenshot,
    arrival: 'An image captures alarming words, branding, and a visible link.',
    effect:
        'The picture shows what was on screen, not who sent it or what happens next.',
    response:
        'Check the request in the real app or website, not just the picture.',
    teaching: 'A screenshot can show warning signs, but it can also be edited.',
  ),
  'domain_structure': _StoryPlan(
    world: _StoryWorld.domain,
    arrival:
        'A long URL mixes a subdomain, registered domain, suffix, and path.',
    effect:
        'Brand words on the left distract from the part that names the owner.',
    response:
        'Find the registered domain before trusting the rest of the address.',
    teaching:
        'The registered domain is the ownership clue—not every word before it.',
  ),
  'url_encoding': _StoryPlan(
    world: _StoryWorld.encoding,
    arrival: 'Percent signs and coded characters appear inside a path.',
    effect: 'Encoding can hide readable words and make inspection harder.',
    response: 'Decode safely and keep the domain separate from the path.',
    teaching:
        'Encoding can be normal, but it is a reason to inspect more carefully.',
  ),
  'homoglyphs_idn': _StoryPlan(
    world: _StoryWorld.lookalike,
    arrival: 'A Unicode character looks almost identical to a familiar letter.',
    effect:
        'The eye reads a trusted name while the computer sees another domain.',
    response:
        'Use normalized domain details and a known route to compare ownership.',
    teaching: 'Visual similarity is not technical identity.',
  ),
  'redirect_concepts': _StoryPlan(
    world: _StoryWorld.redirect,
    arrival: 'One link points to a service that forwards somewhere else.',
    effect:
        'The first address disappears while a new destination takes control.',
    response: 'Check the final domain and stop if the route is unexpected.',
    teaching:
        'A redirect is a handoff; the final destination needs its own check.',
  ),
  'malware_vs_phishing': _StoryPlan(
    world: _StoryWorld.malware,
    arrival: 'A persuasive message convinces someone to open a harmful file.',
    effect:
        'Phishing delivers the decision; malware changes or controls the device.',
    response:
        'Block the lure, isolate the device if needed, and report the event.',
    teaching:
        'Persuasion and harmful software are different parts of one incident.',
  ),
  'network_security': _StoryPlan(
    world: _StoryWorld.network,
    arrival: 'One device on a shared network becomes exposed.',
    effect: 'Without boundaries, the problem can travel toward other systems.',
    response:
        'Segmentation, least privilege, and monitoring interrupt the spread.',
    teaching: 'Layers limit how far one failure can reach.',
  ),
  'incident_response_basics': _StoryPlan(
    world: _StoryWorld.incident,
    arrival: 'A person notices a suspicious sign-in or device warning.',
    effect: 'Panic or continued use can make evidence and recovery harder.',
    response: 'Contain, report through a trusted route, recover, and document.',
    teaching:
        'Calm order matters: contain first, then recover with evidence intact.',
  ),
};

class StandardLessonVisualStory extends StatefulWidget {
  const StandardLessonVisualStory({
    required this.lesson,
    required this.onCompleted,
    super.key,
  });

  final LearningLesson lesson;
  final VoidCallback onCompleted;

  static bool supports(String lessonId) => _plans.containsKey(lessonId);

  @override
  State<StandardLessonVisualStory> createState() =>
      _StandardLessonVisualStoryState();
}

class _StandardLessonVisualStoryState extends State<StandardLessonVisualStory>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 10800),
  );
  final Set<int> _opened = {};
  var _started = false;
  var _completionSent = false;

  _StoryPlan get _plan => _plans[widget.lesson.lessonId]!;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
    } else if (!_started) {
      _started = true;
      _controller.forward();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _open(int index) {
    setState(() => _opened.add(index));
    if (_opened.length == 3 && !_completionSent) {
      _completionSent = true;
      widget.onCompleted();
    }
  }

  void _replay() {
    if (!MediaQuery.disableAnimationsOf(context)) {
      _controller.forward(from: 0);
    }
  }

  @override
  Widget build(BuildContext context) {
    final details = [_plan.arrival, _plan.effect, _plan.response];
    const titles = ['1 · What arrives', '2 · What changes', '3 · Take control'];
    final accent = _accent(_plan.world);
    return Semantics(
      container: true,
      label:
          '${widget.lesson.title} visual story. ${_plan.arrival} ${_plan.effect} ${_plan.response}',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.fromLTRB(
              AppSpacing.md,
              AppSpacing.lg,
              AppSpacing.md,
              AppSpacing.md,
            ),
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [
                  accent.withValues(alpha: 0.2),
                  AppColors.surfaceRaised,
                ],
              ),
              borderRadius: BorderRadius.circular(AppRadii.hero),
              border: Border.all(color: accent.withValues(alpha: 0.7)),
            ),
            child: Column(
              children: [
                SizedBox(
                  key: Key('lesson-visual-${widget.lesson.lessonId}'),
                  height: 330,
                  child: ExcludeSemantics(
                    child: AnimatedBuilder(
                      animation: _controller,
                      builder: (context, _) => CustomPaint(
                        painter: _HumanStoryPainter(
                          world: _plan.world,
                          progress: _controller.value,
                          accent: accent,
                        ),
                        child: const SizedBox.expand(),
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: AppSpacing.sm),
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        _plan.teaching,
                        style: const TextStyle(
                          color: AppColors.textSecondary,
                          fontWeight: FontWeight.w700,
                          height: 1.4,
                        ),
                      ),
                    ),
                    IconButton(
                      key: const Key('lesson-visual-replay'),
                      tooltip: 'Replay visual story',
                      onPressed: _replay,
                      icon: const Icon(Icons.replay),
                    ),
                  ],
                ),
              ],
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          const Text(
            'Open all three moments to connect the visual story.',
            style: TextStyle(
              color: AppColors.textSecondary,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          for (var index = 0; index < details.length; index++) ...[
            _StoryBeatButton(
              key: Key('lesson-visual-beat-$index'),
              title: titles[index],
              detail: details[index],
              opened: _opened.contains(index),
              color: index == 2 ? AppColors.protective : accent,
              onPressed: () => _open(index),
            ),
            if (index != details.length - 1)
              const SizedBox(height: AppSpacing.sm),
          ],
        ],
      ),
    );
  }
}

class _StoryBeatButton extends StatelessWidget {
  const _StoryBeatButton({
    required this.title,
    required this.detail,
    required this.opened,
    required this.color,
    required this.onPressed,
    super.key,
  });

  final String title;
  final String detail;
  final bool opened;
  final Color color;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    expanded: opened,
    child: AnimatedContainer(
      duration: const Duration(milliseconds: 180),
      decoration: BoxDecoration(
        color: opened ? color.withValues(alpha: 0.13) : AppColors.surfaceInset,
        borderRadius: BorderRadius.circular(AppRadii.control),
        border: Border.all(color: opened ? color : AppColors.subtleBorder),
      ),
      child: InkWell(
        onTap: onPressed,
        borderRadius: BorderRadius.circular(AppRadii.control),
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(
                opened ? Icons.visibility : Icons.touch_app_outlined,
                color: color,
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      style: TextStyle(
                        color: color,
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    if (opened) ...[
                      const SizedBox(height: AppSpacing.xs),
                      Text(detail, style: const TextStyle(height: 1.4)),
                    ],
                  ],
                ),
              ),
              Icon(
                opened ? Icons.check_circle : Icons.expand_more,
                color: color,
              ),
            ],
          ),
        ),
      ),
    ),
  );
}

class _HumanStoryPainter extends CustomPainter {
  const _HumanStoryPainter({
    required this.world,
    required this.progress,
    required this.accent,
  });

  final _StoryWorld world;
  final double progress;
  final Color accent;

  @override
  void paint(Canvas canvas, Size size) {
    final enter = Curves.easeOutCubic.transform(_slice(progress, 0, 0.2));
    final event = Curves.easeOutBack
        .transform(_slice(progress, 0.18, 0.43))
        .clamp(0.0, 1.0);
    final consequence = Curves.easeInOut.transform(_slice(progress, 0.4, 0.7));
    final recover = Curves.easeOutCubic.transform(_slice(progress, 0.68, 1));
    final floor = Paint()
      ..color = AppColors.subtleBorder
      ..strokeWidth = 2;
    canvas.drawLine(
      Offset(size.width * 0.04, size.height * 0.82),
      Offset(size.width * 0.96, size.height * 0.82),
      floor,
    );

    final personX = _mix(-40, size.width * 0.22, enter);
    _drawPerson(
      canvas,
      Offset(personX, size.height * 0.52),
      concern: consequence * (1 - recover),
      protected: recover,
    );
    _drawEnvironment(canvas, size, event, consequence, recover);
    _drawProgress(canvas, size);
  }

  void _drawPerson(
    Canvas canvas,
    Offset center, {
    required double concern,
    required double protected,
  }) {
    final usesPhone =
        world == _StoryWorld.message ||
        world == _StoryWorld.delivery ||
        world == _StoryWorld.pressure ||
        world == _StoryWorld.identity;
    paintProfessionalCharacter(
      canvas,
      center.translate(0, 65),
      scale: 0.76,
      variant: world.index,
      accent: Color.lerp(AppColors.action, AppColors.protective, protected),
      emotion: protected > 0.55
          ? CharacterEmotion.relieved
          : concern > 0.48
          ? CharacterEmotion.concerned
          : CharacterEmotion.focused,
      pose: protected > 0.58
          ? CharacterPose.stop
          : usesPhone
          ? CharacterPose.phone
          : CharacterPose.point,
    );
  }

  void _drawEnvironment(
    Canvas canvas,
    Size size,
    double event,
    double consequence,
    double recover,
  ) {
    final x = size.width * 0.67;
    final y = size.height * 0.47;
    final panel = RRect.fromRectAndRadius(
      Rect.fromCenter(
        center: Offset(x, y),
        width: size.width * 0.42,
        height: 175,
      ),
      const Radius.circular(22),
    );
    canvas.drawRRect(panel, Paint()..color = AppColors.surfaceInset);
    canvas.drawRRect(
      panel,
      Paint()
        ..color = accent.withValues(alpha: 0.85)
        ..strokeWidth = 3
        ..style = PaintingStyle.stroke,
    );
    final icon = _worldIcon(world);
    _paintIcon(
      canvas,
      icon,
      Offset(x, y - 24),
      54,
      accent.withValues(alpha: event),
    );

    final dangerOpacity = consequence * (1 - recover);
    if (dangerOpacity > 0) {
      final danger = Paint()
        ..color = AppColors.destructive.withValues(alpha: dangerOpacity);
      canvas.drawCircle(Offset(x + 72, y - 70), 23, danger);
      _paintIcon(
        canvas,
        Icons.warning_rounded,
        Offset(x + 72, y - 70),
        27,
        Colors.white,
      );
      final path = Paint()
        ..color = AppColors.destructive.withValues(alpha: dangerOpacity)
        ..strokeWidth = 7
        ..strokeCap = StrokeCap.round;
      canvas.drawLine(Offset(size.width * 0.34, y), Offset(x - 105, y), path);
    }
    if (recover > 0) {
      final safe = Paint()
        ..color = AppColors.protective.withValues(alpha: recover)
        ..strokeWidth = 8
        ..strokeCap = StrokeCap.round;
      final route = Path()
        ..moveTo(size.width * 0.34, y + 15)
        ..quadraticBezierTo(size.width * 0.48, y + 105, x - 5, y + 75);
      canvas.drawPath(route, safe);
      canvas.drawCircle(
        Offset(x + 65, y + 68),
        28,
        Paint()..color = AppColors.protective.withValues(alpha: recover),
      );
      _paintIcon(
        canvas,
        Icons.shield_outlined,
        Offset(x + 65, y + 68),
        32,
        Colors.white,
      );
    }
  }

  void _drawProgress(Canvas canvas, Size size) {
    const labels = ['ARRIVES', 'AFFECTS', 'PAUSE', 'RESPOND'];
    final textStyle = const TextStyle(
      color: AppColors.textMuted,
      fontSize: 10,
      fontWeight: FontWeight.w800,
    );
    for (var index = 0; index < labels.length; index++) {
      final point = (index + 1) / labels.length;
      final x = size.width * (0.12 + index * 0.25);
      final active = progress >= point - 0.2;
      canvas.drawCircle(
        Offset(x, size.height * 0.93),
        5,
        Paint()..color = active ? accent : AppColors.strongBorder,
      );
      final painter = TextPainter(
        text: TextSpan(text: labels[index], style: textStyle),
        textDirection: TextDirection.ltr,
      )..layout();
      painter.paint(canvas, Offset(x - painter.width / 2, size.height * 0.96));
    }
  }

  void _paintIcon(
    Canvas canvas,
    IconData icon,
    Offset center,
    double size,
    Color color,
  ) {
    final painter = TextPainter(
      text: TextSpan(
        text: String.fromCharCode(icon.codePoint),
        style: TextStyle(
          fontSize: size,
          fontFamily: icon.fontFamily,
          color: color,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(
      canvas,
      center - Offset(painter.width / 2, painter.height / 2),
    );
  }

  @override
  bool shouldRepaint(covariant _HumanStoryPainter oldDelegate) =>
      oldDelegate.progress != progress || oldDelegate.world != world;
}

IconData _worldIcon(_StoryWorld world) => switch (world) {
  _StoryWorld.message => Icons.mark_email_unread_outlined,
  _StoryWorld.balance => Icons.balance_outlined,
  _StoryWorld.verification => Icons.alt_route,
  _StoryWorld.account => Icons.lock_outline,
  _StoryWorld.identity => Icons.badge_outlined,
  _StoryWorld.pressure => Icons.timer_outlined,
  _StoryWorld.payment => Icons.credit_card,
  _StoryWorld.delivery => Icons.local_shipping_outlined,
  _StoryWorld.qr => Icons.qr_code_2,
  _StoryWorld.screenshot => Icons.photo_size_select_large_outlined,
  _StoryWorld.domain => Icons.language,
  _StoryWorld.encoding => Icons.code,
  _StoryWorld.lookalike => Icons.content_copy,
  _StoryWorld.redirect => Icons.signpost_outlined,
  _StoryWorld.malware => Icons.bug_report_outlined,
  _StoryWorld.network => Icons.hub_outlined,
  _StoryWorld.incident => Icons.crisis_alert_outlined,
};

Color _accent(_StoryWorld world) => switch (world) {
  _StoryWorld.payment ||
  _StoryWorld.pressure ||
  _StoryWorld.incident => AppColors.caution,
  _StoryWorld.account ||
  _StoryWorld.identity ||
  _StoryWorld.malware => AppColors.destructive,
  _StoryWorld.network || _StoryWorld.verification => AppColors.protective,
  _ => AppColors.learning,
};

double _slice(double value, double start, double end) =>
    ((value - start) / (end - start)).clamp(0.0, 1.0);

double _mix(double start, double end, double amount) =>
    start + (end - start) * amount;
