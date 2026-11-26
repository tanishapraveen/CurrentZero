import 'package:flutter/material.dart';

import '../../../core/config/product_identity.dart';
import '../../../core/design_system/app_mark.dart';
import '../../../core/navigation/app_route.dart';
import 'home_preview_scene.dart';

const _ink = Color(0xff101625);
const _paper = Color(0xfff3f1e9);
const _blue = Color(0xffa8cbff);
const _yellow = Color(0xffffd56a);
const _muted = Color(0xffb9c4d7);

/// The approved homepage, using the real application's destinations.
/// No detector decisions, progress, or account state are simulated here.
class HomePreviewPage extends StatelessWidget {
  const HomePreviewPage({
    required this.onNavigate,
    required this.onOpenPath,
    this.signedIn = false,
    this.accountsEnabled = true,
    this.learningEnabled = true,
    this.screenshotEnabled = false,
    this.resumeLessonId,
    this.resumeLessonTitle,
    super.key,
  });

  final ValueChanged<AppRoute> onNavigate;
  final ValueChanged<String> onOpenPath;
  final bool signedIn;
  final bool accountsEnabled;
  final bool learningEnabled;
  final bool screenshotEnabled;
  final String? resumeLessonId;
  final String? resumeLessonTitle;

  void _learn() => onNavigate(AppRoute.learn);

  @override
  Widget build(BuildContext context) {
    final scaled = MediaQuery.textScalerOf(context).scale(16) > 22;
    return Theme(
      data: Theme.of(context).copyWith(
        textTheme: Theme.of(context).textTheme.apply(fontFamily: 'Roboto'),
      ),
      child: ColoredBox(
        color: _ink,
        child: SingleChildScrollView(
          key: const Key('home-preview-scroll'),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              _PageWidth(
                child: _Navigation(
                  onNavigate: onNavigate,
                  onOpenPath: onOpenPath,
                  signedIn: signedIn,
                  accountsEnabled: accountsEnabled,
                  learningEnabled: learningEnabled,
                ),
              ),
              _PageWidth(
                child: Padding(
                  padding: const EdgeInsets.only(top: 48, bottom: 58),
                  child: LayoutBuilder(
                    builder: (context, constraints) {
                      final horizontal = constraints.maxWidth > 850 && !scaled;
                      final introduction = Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Semantics(
                            header: true,
                            child: Text.rich(
                              const TextSpan(
                                children: [
                                  TextSpan(text: 'Spot the scam.\n'),
                                  TextSpan(
                                    text: 'Learn the signs.',
                                    style: TextStyle(color: _blue),
                                  ),
                                ],
                              ),
                              style: TextStyle(
                                fontSize: horizontal ? 72 : 48,
                                height: 1.06,
                                letterSpacing: -2.3,
                                fontWeight: FontWeight.w700,
                                color: Colors.white,
                              ),
                            ),
                          ),
                          const SizedBox(height: 28),
                          const Text(
                            'A strange message? A link that feels off?\n'
                            'Look closer, understand the clues, and build '
                            'the skills to make your next move.',
                            style: TextStyle(
                              fontSize: 21,
                              height: 1.5,
                              color: _muted,
                            ),
                          ),
                          const SizedBox(height: 32),
                          Wrap(
                            spacing: 16,
                            runSpacing: 12,
                            children: [
                              _Action(
                                label: 'Detect something',
                                onPressed: () => onNavigate(AppRoute.analyze),
                              ),
                              _Action(
                                label: 'Explore & play',
                                onPressed: _learn,
                                secondary: true,
                              ),
                            ],
                          ),
                        ],
                      );
                      if (!horizontal) {
                        return Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            introduction,
                            const SizedBox(height: 40),
                            const Center(child: HomePreviewScene()),
                          ],
                        );
                      }
                      return Row(
                        crossAxisAlignment: CrossAxisAlignment.center,
                        children: [
                          Expanded(flex: 6, child: introduction),
                          const SizedBox(width: 24),
                          const Expanded(flex: 5, child: HomePreviewScene()),
                        ],
                      );
                    },
                  ),
                ),
              ),
              _PageWidth(
                child: Padding(
                  padding: const EdgeInsets.only(bottom: 64),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'What are you checking?',
                        style: TextStyle(fontSize: 20, color: Colors.white),
                      ),
                      const SizedBox(height: 18),
                      Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: [
                          _Shortcut(
                            'Link',
                            Icons.link,
                            AppRoute.analyzeLink,
                            onNavigate,
                          ),
                          _Shortcut(
                            'QR code',
                            Icons.qr_code_2,
                            AppRoute.analyzeQr,
                            onNavigate,
                          ),
                          _Shortcut(
                            'Email',
                            Icons.mail_outline,
                            AppRoute.analyzeEmail,
                            onNavigate,
                          ),
                          _Shortcut(
                            'Text message',
                            Icons.chat_bubble_outline,
                            AppRoute.analyzeSms,
                            onNavigate,
                          ),
                          if (screenshotEnabled)
                            _Shortcut(
                              'Screenshot',
                              Icons.image_outlined,
                              AppRoute.analyzeScreenshot,
                              onNavigate,
                            ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const _QuickChallenge(),
              _PageWidth(
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 76),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const _Eyebrow('MAKE YOUR NEXT CLICK A SMARTER ONE'),
                      const SizedBox(height: 18),
                      const _Heading('Small lessons.\nReal-world instincts.'),
                      const SizedBox(height: 20),
                      const Text(
                        'See how a trick works. Try it yourself.\n'
                        'Take that “aha!” moment into your everyday life.',
                        style: TextStyle(
                          fontSize: 21,
                          height: 1.5,
                          color: _muted,
                        ),
                      ),
                      const SizedBox(height: 36),
                      if (resumeLessonId != null && resumeLessonTitle != null)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 24),
                          child: _FeatureLink(
                            number: '↗',
                            title: 'Continue learning',
                            description: resumeLessonTitle!,
                            onPressed: () =>
                                onOpenPath('/learn/lesson/$resumeLessonId'),
                          ),
                        ),
                      _FeatureLink(
                        number: '01',
                        title: 'Why a scam feels convincing',
                        description:
                            'Explore the tricks that make us trust, worry, or rush.',
                        onPressed: learningEnabled
                            ? () => onOpenPath(
                                '/learn/lesson/social_engineering_basics',
                              )
                            : _learn,
                      ),
                      _FeatureLink(
                        number: '02',
                        title: 'Look past a familiar name',
                        description:
                            'Learn to read a web address and spot a disguise.',
                        onPressed: learningEnabled
                            ? () => onOpenPath('/learn/lesson/suspicious_urls')
                            : _learn,
                      ),
                      const SizedBox(height: 24),
                      TextButton.icon(
                        onPressed: _learn,
                        label: const Text(
                          'Find your next lesson',
                          style: TextStyle(fontSize: 18),
                        ),
                        icon: const Icon(Icons.arrow_forward),
                        iconAlignment: IconAlignment.end,
                      ),
                    ],
                  ),
                ),
              ),
              if (learningEnabled) _GameInvitation(onOpenPath: onOpenPath),
              _PageWidth(
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 64),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const _Heading('Curiosity is a good defense.'),
                      const SizedBox(height: 24),
                      Wrap(
                        spacing: 20,
                        runSpacing: 12,
                        children: [
                          _Action(
                            label: 'Detect something',
                            onPressed: () => onNavigate(AppRoute.analyze),
                          ),
                          TextButton(
                            onPressed: () => onNavigate(AppRoute.preferences),
                            child: const Text(
                              'Display & motion settings',
                              style: TextStyle(fontSize: 17),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _Navigation extends StatelessWidget {
  const _Navigation({
    required this.onNavigate,
    required this.onOpenPath,
    required this.signedIn,
    required this.accountsEnabled,
    required this.learningEnabled,
  });
  final ValueChanged<AppRoute> onNavigate;
  final ValueChanged<String> onOpenPath;
  final bool signedIn;
  final bool accountsEnabled;
  final bool learningEnabled;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 22),
    child: LayoutBuilder(
      builder: (context, constraints) {
        final brand = Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const AppMark(size: 38),
            const SizedBox(width: 12),
            Flexible(
              child: Text(
                ProductIdentity.displayName,
                style: const TextStyle(
                  fontSize: 21,
                  fontWeight: FontWeight.w700,
                  color: Colors.white,
                ),
              ),
            ),
          ],
        );
        final links = Wrap(
          spacing: 8,
          runSpacing: 4,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            _NavLink('Check', () => onNavigate(AppRoute.analyze)),
            _NavLink('Learn', () => onNavigate(AppRoute.learn)),
            if (learningEnabled)
              _NavLink('Play', () => onOpenPath('/learn/games')),
            if (signedIn)
              _NavLink('Progress', () => onNavigate(AppRoute.progress)),
            if (accountsEnabled)
              _NavLink(
                signedIn ? 'Your account' : 'Sign in',
                () => onNavigate(AppRoute.account),
                accented: true,
              ),
          ],
        );
        if (constraints.maxWidth < 830 ||
            MediaQuery.textScalerOf(context).scale(16) > 22) {
          return Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [brand, const SizedBox(height: 16), links],
          );
        }
        return Row(
          children: [
            Expanded(child: brand),
            links,
          ],
        );
      },
    ),
  );
}

class _NavLink extends StatelessWidget {
  const _NavLink(this.label, this.onPressed, {this.accented = false});
  final String label;
  final VoidCallback onPressed;
  final bool accented;
  @override
  Widget build(BuildContext context) => TextButton(
    onPressed: onPressed,
    style: TextButton.styleFrom(
      foregroundColor: accented ? _yellow : Colors.white,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 18),
    ),
    child: Text(
      label,
      style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w500),
    ),
  );
}

class _PageWidth extends StatelessWidget {
  const _PageWidth({required this.child});
  final Widget child;
  @override
  Widget build(BuildContext context) => Center(
    child: ConstrainedBox(
      constraints: const BoxConstraints(maxWidth: 1240),
      child: Padding(
        padding: EdgeInsets.symmetric(
          horizontal: MediaQuery.sizeOf(context).width < 600 ? 24 : 48,
        ),
        child: child,
      ),
    ),
  );
}

class _Eyebrow extends StatelessWidget {
  const _Eyebrow(this.text);
  final String text;
  @override
  Widget build(BuildContext context) => Text(
    text,
    style: const TextStyle(
      color: _blue,
      fontSize: 16,
      fontWeight: FontWeight.w600,
      letterSpacing: 1.6,
      height: 1.5,
    ),
  );
}

class _Heading extends StatelessWidget {
  const _Heading(this.text, {this.dark = false});
  final String text;
  final bool dark;
  @override
  Widget build(BuildContext context) => Semantics(
    header: true,
    child: Text(
      text,
      style: TextStyle(
        fontSize: MediaQuery.sizeOf(context).width < 600 ? 34 : 46,
        fontWeight: FontWeight.w700,
        letterSpacing: -1.3,
        height: 1.12,
        color: dark ? _ink : Colors.white,
      ),
    ),
  );
}

class _Action extends StatelessWidget {
  const _Action({
    required this.label,
    required this.onPressed,
    this.secondary = false,
  });
  final String label;
  final VoidCallback onPressed;
  final bool secondary;
  @override
  Widget build(BuildContext context) => FilledButton(
    onPressed: onPressed,
    style: FilledButton.styleFrom(
      backgroundColor: secondary ? const Color(0xff24314a) : _yellow,
      foregroundColor: secondary ? Colors.white : _ink,
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 22),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
    ),
    child: Wrap(
      spacing: 12,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        Text(
          label,
          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
        ),
        const Icon(Icons.arrow_forward, size: 21),
      ],
    ),
  );
}

class _Shortcut extends StatelessWidget {
  const _Shortcut(this.label, this.icon, this.route, this.onNavigate);
  final String label;
  final IconData icon;
  final AppRoute route;
  final ValueChanged<AppRoute> onNavigate;
  @override
  Widget build(BuildContext context) => OutlinedButton.icon(
    onPressed: () => onNavigate(route),
    icon: Icon(icon, size: 23, color: _blue),
    label: Text(
      label,
      style: const TextStyle(fontSize: 17, color: Colors.white),
    ),
    style: OutlinedButton.styleFrom(
      side: const BorderSide(color: Color(0xff485873)),
      padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 21),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
    ),
  );
}

class _QuickChallenge extends StatefulWidget {
  const _QuickChallenge();
  @override
  State<_QuickChallenge> createState() => _QuickChallengeState();
}

class _QuickChallengeState extends State<_QuickChallenge> {
  int? _answer;
  @override
  Widget build(BuildContext context) => ColoredBox(
    color: _paper,
    child: _PageWidth(
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 64),
        child: LayoutBuilder(
          builder: (context, constraints) {
            final prompt = Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'YOUR TURN',
                  style: TextStyle(
                    fontSize: 16,
                    letterSpacing: 2,
                    fontWeight: FontWeight.w700,
                    color: Color(0xff4a5770),
                  ),
                ),
                const SizedBox(height: 16),
                const _Heading('Can you\nspot the pressure?', dark: true),
                const SizedBox(height: 20),
                const Text(
                  'Which part of this message tries to make you act before you think?',
                  style: TextStyle(fontSize: 21, height: 1.5, color: _ink),
                ),
              ],
            );
            final exercise = Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(22),
                boxShadow: const [
                  BoxShadow(
                    color: Color(0x1023324f),
                    blurRadius: 30,
                    offset: Offset(0, 12),
                  ),
                ],
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Row(
                    children: [
                      Icon(Icons.sms_outlined, color: Color(0xff4a5770)),
                      SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          'A message arrives…',
                          style: TextStyle(
                            fontSize: 17,
                            color: Color(0xff4a5770),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  const Text(
                    '“Your school account will close in 10 minutes. Send your password to keep it open.”',
                    style: TextStyle(
                      fontSize: 22,
                      height: 1.45,
                      fontWeight: FontWeight.w500,
                      color: _ink,
                    ),
                  ),
                  const SizedBox(height: 24),
                  for (final (index, label) in [
                    '“School account”',
                    '“In 10 minutes”',
                    '“Send your password”',
                  ].indexed)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: OutlinedButton(
                        key: Key('home-challenge-$index'),
                        onPressed: () => setState(() => _answer = index),
                        style: OutlinedButton.styleFrom(
                          minimumSize: const Size(double.infinity, 54),
                          alignment: Alignment.centerLeft,
                          foregroundColor: _ink,
                          backgroundColor: _answer == index
                              ? (index == 1
                                    ? const Color(0xffd5f2e2)
                                    : const Color(0xffffecc6))
                              : Colors.white,
                          side: BorderSide(
                            color: _answer == index
                                ? (index == 1
                                      ? const Color(0xff23734a)
                                      : const Color(0xff86611a))
                                : const Color(0xffa7afba),
                          ),
                          padding: const EdgeInsets.symmetric(
                            horizontal: 16,
                            vertical: 16,
                          ),
                        ),
                        child: Text(
                          label,
                          style: const TextStyle(fontSize: 18),
                        ),
                      ),
                    ),
                  if (_answer != null)
                    Semantics(
                      liveRegion: true,
                      child: Padding(
                        padding: const EdgeInsets.only(top: 8),
                        child: Text(
                          switch (_answer) {
                            1 =>
                              'Exactly! The short deadline pushes you to rush. Pause and check with your school another way.',
                            2 =>
                              'That is a warning sign too: a message should not ask for your password. But which phrase adds a time limit?',
                            _ =>
                              'A familiar name can make a message feel trustworthy. Look for the words that create a deadline.',
                          },
                          key: const Key('home-challenge-feedback'),
                          style: const TextStyle(
                            fontSize: 18,
                            height: 1.5,
                            color: _ink,
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            );
            if (constraints.maxWidth < 850 ||
                MediaQuery.textScalerOf(context).scale(16) > 22) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [prompt, const SizedBox(height: 32), exercise],
              );
            }
            return Row(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                Expanded(child: prompt),
                const SizedBox(width: 72),
                Expanded(child: exercise),
              ],
            );
          },
        ),
      ),
    ),
  );
}

class _FeatureLink extends StatelessWidget {
  const _FeatureLink({
    required this.number,
    required this.title,
    required this.description,
    required this.onPressed,
  });
  final String number;
  final String title;
  final String description;
  final VoidCallback onPressed;
  @override
  Widget build(BuildContext context) => Container(
    decoration: const BoxDecoration(
      border: Border(bottom: BorderSide(color: Color(0xff35445b))),
    ),
    child: TextButton(
      onPressed: onPressed,
      style: TextButton.styleFrom(
        padding: const EdgeInsets.symmetric(vertical: 26, horizontal: 8),
        shape: const RoundedRectangleBorder(),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(number, style: const TextStyle(fontSize: 19, color: _blue)),
          const SizedBox(width: 24),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 25,
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                    height: 1.25,
                  ),
                ),
                const SizedBox(height: 10),
                Text(
                  description,
                  style: const TextStyle(
                    fontSize: 18,
                    height: 1.4,
                    color: _muted,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(width: 12),
          const Icon(Icons.arrow_outward, color: _yellow),
        ],
      ),
    ),
  );
}

class _GameInvitation extends StatelessWidget {
  const _GameInvitation({required this.onOpenPath});
  final ValueChanged<String> onOpenPath;
  @override
  Widget build(BuildContext context) => ColoredBox(
    color: const Color(0xffc6d9fa),
    child: _PageWidth(
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 60),
        child: LayoutBuilder(
          builder: (context, constraints) {
            final copy = Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'LESS SCROLLING. MORE SLEUTHING.',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                    color: Color(0xff33466a),
                  ),
                ),
                const SizedBox(height: 18),
                const _Heading('You call\nthe next move.', dark: true),
                const SizedBox(height: 20),
                const Text(
                  'Uncover a clue. Outsmart a trick.\nSee where your choices take you.',
                  style: TextStyle(fontSize: 21, height: 1.5, color: _ink),
                ),
                const SizedBox(height: 28),
                _Action(
                  label: 'Choose a game',
                  onPressed: () => onOpenPath('/learn/games'),
                ),
              ],
            );
            final game = Semantics(
              button: true,
              label: 'Play Spot the Red Flags',
              onTap: () => onOpenPath('/learn/games/spot_the_red_flags'),
              child: Material(
                color: _ink,
                borderRadius: BorderRadius.circular(24),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: () => onOpenPath('/learn/games/spot_the_red_flags'),
                  excludeFromSemantics: true,
                  child: Padding(
                    padding: const EdgeInsets.all(30),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Row(
                          children: [
                            Icon(
                              Icons.travel_explore,
                              size: 60,
                              color: _yellow,
                            ),
                            Spacer(),
                            Icon(Icons.north_east, color: Colors.white),
                          ],
                        ),
                        const SizedBox(height: 32),
                        const Text(
                          'A tiny detail.\nA big giveaway.',
                          style: TextStyle(
                            fontSize: 32,
                            height: 1.15,
                            fontWeight: FontWeight.w700,
                            color: Colors.white,
                          ),
                        ),
                        const SizedBox(height: 26),
                        Container(
                          padding: const EdgeInsets.all(18),
                          decoration: BoxDecoration(
                            color: const Color(0xff29374f),
                            borderRadius: BorderRadius.circular(10),
                          ),
                          child: const Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Icon(
                                Icons.flag_outlined,
                                color: Color(0xffffb4d6),
                              ),
                              SizedBox(width: 12),
                              Expanded(
                                child: Text(
                                  '“Keep this a secret.”',
                                  style: TextStyle(
                                    fontSize: 21,
                                    color: Colors.white,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 24),
                        const Text(
                          'Spot the Red Flags →',
                          style: TextStyle(
                            fontSize: 19,
                            fontWeight: FontWeight.w600,
                            color: _yellow,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            );
            if (constraints.maxWidth < 850 ||
                MediaQuery.textScalerOf(context).scale(16) > 22) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [copy, const SizedBox(height: 36), game],
              );
            }
            return Row(
              children: [
                Expanded(child: copy),
                const SizedBox(width: 80),
                Expanded(child: game),
              ],
            );
          },
        ),
      ),
    ),
  );
}
