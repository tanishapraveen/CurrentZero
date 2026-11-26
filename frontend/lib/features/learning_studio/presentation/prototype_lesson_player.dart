import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/learning_studio_models.dart';
import 'learning_motion.dart';
import 'lesson_follow_up.dart';
import 'lesson_heading.dart';
import 'professional_character.dart';

const prototypeLessonIds = <String>{
  'social_engineering_basics',
  'url_encoding',
  'mfa_basics',
  'qr_phishing',
  'malware_vs_phishing',
};

const prototypeEstimatedMinutes = <String, int>{
  'social_engineering_basics': 7,
  'url_encoding': 6,
  'mfa_basics': 6,
  'qr_phishing': 6,
  'malware_vs_phishing': 6,
};

@immutable
class PrototypeExperienceProfile {
  const PrototypeExperienceProfile({
    required this.lessonId,
    required this.primaryMechanic,
    required this.secondaryMechanic,
    required this.visualScene,
    required this.animationConcept,
    required this.questionTypes,
    required this.finalAnswerSet,
  });

  final String lessonId;
  final String primaryMechanic;
  final String secondaryMechanic;
  final String visualScene;
  final String animationConcept;
  final List<String> questionTypes;
  final List<String> finalAnswerSet;
}

const prototypeExperienceProfiles = <PrototypeExperienceProfile>[
  PrototypeExperienceProfile(
    lessonId: 'social_engineering_basics',
    primaryMechanic: 'message clue selection',
    secondaryMechanic: 'contrast between pressure and an ordinary reminder',
    visualScene: 'SMS followed by a new email',
    animationConcept: 'message clues reveal hook, pressure, action, and goal',
    questionTypes: [
      'define persuasion',
      'tap pressure',
      'tap action',
      'contrast a reminder',
      'choose a safer route',
    ],
    finalAnswerSet: ['message button', 'official app', 'reply to sender'],
  ),
  PrototypeExperienceProfile(
    lessonId: 'url_encoding',
    primaryMechanic: 'website-name inspection and URL decoding',
    secondaryMechanic: 'lookalike-host comparison',
    visualScene: 'browser address workbench',
    animationConcept: 'a percent code transforms into a readable space',
    questionTypes: [
      'define a URL and its host',
      'inspect website name',
      'decode percent encoding in context',
      'compare a city-service lookalike',
    ],
    finalAnswerSet: ['city-service host', 'city-service lookalike host'],
  ),
  PrototypeExperienceProfile(
    lessonId: 'mfa_basics',
    primaryMechanic: 'animated login sequence',
    secondaryMechanic: 'security-layer construction',
    visualScene: 'account, password, second-check path',
    animationConcept: 'a second barrier blocks the unauthorized route',
    questionTypes: [
      'define two separate checks',
      'add another check',
      'see the blocked path',
      'respond to an unexpected code',
    ],
    finalAnswerSet: ['deny and check', 'share code', 'approve request'],
  ),
  PrototypeExperienceProfile(
    lessonId: 'qr_phishing',
    primaryMechanic: 'real-world context inspection',
    secondaryMechanic: 'plain-text destination reveal',
    visualScene: 'campus parking poster with an overlaid sticker',
    animationConcept: 'poster clues reveal the hidden destination',
    questionTypes: [
      'define hidden destination',
      'tap poster details',
      'compare independent routes',
      'choose an independent route',
    ],
    finalAnswerSet: [
      'official parking page',
      'trust polished poster',
      'ask through QR page',
    ],
  ),
  PrototypeExperienceProfile(
    lessonId: 'malware_vs_phishing',
    primaryMechanic: 'visual behavior comparison',
    secondaryMechanic: 'cause-and-effect mapping',
    visualScene: 'message trick beside harmful device behavior',
    animationConcept: 'trick, user action, and possible exposure connect',
    questionTypes: [
      'define phishing and malware',
      'classify two scenes',
      'judge a partly known situation',
      'judge an unproven outcome',
    ],
    finalAnswerSet: [
      'phishing not malware proof',
      'malware definitely ran',
      'safe because quiet',
    ],
  ),
];

class PrototypeLessonPlayer extends StatelessWidget {
  const PrototypeLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onBack,
    super.key,
  });

  final LearningLesson lesson;
  final LearningStudioController controller;
  final VoidCallback onBack;

  static bool supports(String lessonId) =>
      prototypeLessonIds.contains(lessonId);

  @override
  Widget build(BuildContext context) {
    final completed = controller.completedLessonIds.contains(lesson.lessonId);
    return ListView(
      key: Key('prototype-lesson-${lesson.lessonId}'),
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.lg,
        AppSpacing.section,
      ),
      children: [
        LessonHeading(
          title: lesson.title,
          onBack: onBack,
          progress: Text(
            '${prototypeEstimatedMinutes[lesson.lessonId] ?? lesson.estimatedMinutes} min',
          ),
        ),
        const SizedBox(height: AppSpacing.lg),
        _experience(
          onFinished: completed ? null : () => controller.complete(lesson),
          completed: completed,
        ),
        if (controller.progressMessage case final message?) ...[
          const SizedBox(height: AppSpacing.md),
          Semantics(
            liveRegion: true,
            child: Text(
              message,
              style: const TextStyle(color: AppColors.textMuted),
            ),
          ),
        ],
      ],
    );
  }

  Widget _experience({
    required VoidCallback? onFinished,
    required bool completed,
  }) => switch (lesson.lessonId) {
    'social_engineering_basics' => SocialEngineeringPrototype(
      onFinished: onFinished,
      completed: completed,
    ),
    'url_encoding' => UrlSafetyPrototype(
      onFinished: onFinished,
      completed: completed,
    ),
    'mfa_basics' => MfaPrototype(onFinished: onFinished, completed: completed),
    'qr_phishing' => QrPhishingPrototype(
      onFinished: onFinished,
      completed: completed,
    ),
    'malware_vs_phishing' => MalwarePhishingPrototype(
      onFinished: onFinished,
      completed: completed,
    ),
    _ => const SizedBox.shrink(),
  };
}

class SocialEngineeringPrototype extends StatefulWidget {
  const SocialEngineeringPrototype({
    required this.onFinished,
    required this.completed,
    super.key,
  });

  final VoidCallback? onFinished;
  final bool completed;

  @override
  State<SocialEngineeringPrototype> createState() =>
      _SocialEngineeringPrototypeState();
}

class _SocialEngineeringPrototypeState
    extends State<SocialEngineeringPrototype> {
  var _started = false;
  final _found = <String>{};
  String? _contrast;
  String? _transfer;

  @override
  Widget build(BuildContext context) {
    final pressureFound = _found.contains('pressure');
    final actionFound = _found.contains('action');
    final anatomyVisible = pressureFound && actionFound;
    return _LessonCanvas(
      key: const Key('prototype-social-engineering'),
      icon: Icons.sms_outlined,
      accent: AppColors.learning,
      title: 'Read the message—not just the sender name',
      intro: 'Tap the words doing the persuasion.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (!_started)
            _LessonPrimer(
              id: 'social',
              title: 'First, what is happening?',
              definition:
                  'Social engineering is when someone uses trust, fear, or urgency to push you toward an action. The goal is to control your next step.',
              visual: const _StableLearnerMoment(
                label: 'A message can feel urgent before it earns your trust.',
                state: LearnerMomentState.noticing,
              ),
              actionLabel: 'Show me in a message',
              onStart: () => setState(() => _started = true),
            )
          else ...[
            const _LessonSection(
              number: '1',
              title: 'Find the pressure and the action',
              explanation:
                  'Tap the deadline and what the sender wants you to do, in either order.',
            ),
            _PhoneMessage(
              sender: 'Account Desk',
              children: [
                const Text('Your account will '),
                _InlineClue(
                  key: const Key('social-pressure-clue'),
                  label: 'close today',
                  selected: pressureFound,
                  onTap: () => setState(() => _found.add('pressure')),
                ),
                const Text('. '),
                _InlineClue(
                  key: const Key('social-action-clue'),
                  label: 'Verify now',
                  selected: actionFound,
                  onTap: () => setState(() => _found.add('action')),
                ),
                const Text(' to keep access.'),
              ],
            ),
            const SizedBox(height: AppSpacing.md),
            _PromptLine(
              icon: pressureFound
                  ? Icons.check_circle
                  : Icons.touch_app_outlined,
              color: pressureFound ? AppColors.protective : AppColors.caution,
              text: pressureFound
                  ? 'That deadline is creating pressure.'
                  : actionFound
                  ? 'Now find the words that rush you.'
                  : 'What is trying to rush you?',
            ),
            if (pressureFound || actionFound) ...[
              const SizedBox(height: AppSpacing.sm),
              _PromptLine(
                icon: actionFound
                    ? Icons.check_circle
                    : Icons.ads_click_outlined,
                color: actionFound ? AppColors.protective : AppColors.action,
                text: actionFound
                    ? 'The sender wants you to verify through the message.'
                    : 'Now tap what the sender wants you to do.',
              ),
            ],
            LearningReveal(
              visible: anatomyVisible,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _AnatomyStrip(),
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '2',
                    title: 'Separate the pattern from a normal reminder',
                    explanation:
                        'A real reminder can mention time. The difference is whether it asks you to act through its own route.',
                  ),
                  const _EmailPanel(
                    sender: 'River Dental <reminders@riverdental.example>',
                    subject: 'Appointment tomorrow at 3:00 PM',
                    body:
                        'This is a reminder. To make a change, use the phone number saved in your contacts.',
                    action: 'No action requested',
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  _ChoiceWrap(
                    selected: _contrast,
                    choices: const {
                      'independent':
                          'It gives me a way to check without using a message link',
                      'deadline': 'It is unsafe because it mentions a time',
                      'sender':
                          'It is safe only because the sender name looks familiar',
                    },
                    onSelected: (value) => setState(() => _contrast = value),
                  ),
                  if (_contrast != null) ...[
                    const SizedBox(height: AppSpacing.sm),
                    _ConsequenceBanner(
                      safe: _contrast == 'independent',
                      safeText:
                          'Exactly. Time alone is not proof. A safer message lets you use a route you already know.',
                      riskText:
                          'Not quite. A deadline or familiar-looking sender can be normal. Look for whether the message is steering your next step.',
                    ),
                  ],
                ],
              ),
            ),
            LearningReveal(
              visible: _contrast != null,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '3',
                    title: 'Use the idea on a new message',
                    explanation:
                        'Now choose the next step that keeps the message from deciding where you go.',
                  ),
                  Text(
                    'A storage notice appears',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  const _EmailPanel(
                    sender: 'Storage Notice <notice@storage-help.invalid>',
                    subject: 'Files removed in 15 minutes',
                    body:
                        'Your storage is full. Use the button below now to keep your photos.',
                    action: 'Keep my files',
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  const Text(
                    'What would you do?',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  _ChoiceWrap(
                    selected: _transfer,
                    choices: const {
                      'message': 'Use the message button',
                      'official': 'Open the storage app yourself',
                      'reply': 'Reply and ask if it is real',
                    },
                    onSelected: (value) => setState(() => _transfer = value),
                  ),
                  if (_transfer != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    _ConsequenceBanner(
                      safe: _transfer == 'official',
                      safeText:
                          'The message moves aside. You check the account through a route you already trust.',
                      riskText:
                          'The message still controls the route. A sender can answer a reply or make a button look official.',
                    ),
                  ],
                ],
              ),
            ),
            if (_transfer != null)
              _FinishLesson(
                completed: widget.completed,
                takeaway: 'Pressure is a reason to slow down.',
                practiceLessonId: _transfer == 'official'
                    ? null
                    : 'social_engineering_basics',
                onPressed: widget.onFinished,
              ),
          ],
        ],
      ),
    );
  }
}

class UrlSafetyPrototype extends StatefulWidget {
  const UrlSafetyPrototype({
    required this.onFinished,
    required this.completed,
    super.key,
  });

  final VoidCallback? onFinished;
  final bool completed;

  @override
  State<UrlSafetyPrototype> createState() => _UrlSafetyPrototypeState();
}

class _UrlSafetyPrototypeState extends State<UrlSafetyPrototype> {
  var _started = false;
  var _hostChecked = false;
  var _decoded = false;
  String? _comparison;

  @override
  Widget build(BuildContext context) => _LessonCanvas(
    key: const Key('prototype-url-safety'),
    icon: Icons.travel_explore_outlined,
    accent: AppColors.action,
    title: 'Find where a web address actually goes',
    intro: 'First find the website name. Then read any coded characters.',
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (!_started)
          _LessonPrimer(
            id: 'url',
            title: 'First, what is a web address?',
            definition:
                'A web address, also called a URL, tells a browser where to go. The host is the text after https:// and before the next /. It is the part the browser uses to connect to a website. Text after that / names a page on that website.',
            visual: const _AddressPartsPreview(),
            actionLabel: 'Read a sample address',
            onStart: () => setState(() => _started = true),
          )
        else ...[
          const _LessonSection(
            number: '1',
            title: 'Find the website name before the page',
            explanation:
                'A familiar word can appear anywhere in an address. Read the host before the first / to see where the browser would connect.',
          ),
          _UrlHostInspector(
            checked: _hostChecked,
            onCheck: () => setState(() => _hostChecked = true),
          ),
          if (_hostChecked) ...[
            const SizedBox(height: AppSpacing.md),
            const _PromptLine(
              icon: Icons.account_tree_outlined,
              color: AppColors.action,
              text:
                  'A familiar word on the left does not change the website name at the end of this fictional host.',
            ),
            const SizedBox(height: AppSpacing.lg),
            const _LessonSection(
              number: '2',
              title: 'Read a coded character in context',
              explanation:
                  'URL encoding writes some characters as short codes. It can be ordinary, especially in the page part after the /.',
            ),
            _UrlWorkbench(
              decoded: _decoded,
              onDecode: () => setState(() => _decoded = true),
            ),
          ],
          if (_decoded) ...[
            const SizedBox(height: AppSpacing.lg),
            const _LessonSection(
              number: '3',
              title: 'Use the check on a new address',
              explanation:
                  'A coded space is not proof that an address is dangerous. A familiar word in the wrong part of a host is a different reason to pause.',
            ),
            Text(
              'Which one deserves a closer look?',
              style: Theme.of(
                context,
              ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
            ),
            const SizedBox(height: AppSpacing.sm),
            _UrlComparison(
              selected: _comparison,
              onSelected: (value) => setState(() => _comparison = value),
            ),
            if (_comparison != null) ...[
              const SizedBox(height: AppSpacing.md),
              _ConsequenceBanner(
                safe: _comparison == 'lookalike',
                safeText:
                    'Correct: city.example-parking.invalid needs a closer look. Its website name is example-parking.invalid; the word “city” before it does not make it a city site.',
                riskText:
                    'A coded character can be normal in a page path. The other address needs a closer look because its website name imitates a city service.',
              ),
            ],
          ],
          if (_comparison != null)
            _FinishLesson(
              completed: widget.completed,
              takeaway:
                  'Before you sign in or share information, find the website name, then read any coded text in context.',
              onPressed: widget.onFinished,
              technical:
                  'Codes beginning with % are called percent encoding. They can represent ordinary characters in a URL path or query; they do not prove safety or danger by themselves.',
              practiceLessonId: _comparison == 'lookalike'
                  ? null
                  : 'url_encoding',
            ),
        ],
      ],
    ),
  );
}

class MfaPrototype extends StatefulWidget {
  const MfaPrototype({
    required this.onFinished,
    required this.completed,
    super.key,
  });

  final VoidCallback? onFinished;
  final bool completed;

  @override
  State<MfaPrototype> createState() => _MfaPrototypeState();
}

class _MfaPrototypeState extends State<MfaPrototype> {
  var _started = false;
  var _passwordKnown = false;
  String? _layer;
  String? _unexpectedCode;

  @override
  Widget build(BuildContext context) {
    final protected = _layer == 'approval';
    return _LessonCanvas(
      key: const Key('prototype-mfa'),
      icon: Icons.security_outlined,
      accent: AppColors.protective,
      title: 'Build a login with another layer',
      intro: 'Watch what changes when a password is no longer secret.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (!_started)
            _LessonPrimer(
              id: 'mfa',
              title: 'First, what does MFA mean?',
              definition:
                  'Multi-factor authentication, or MFA, asks for two different kinds of proof. A password is one proof. A prompt or code in your trusted app can be another.',
              visual: const _StableLearnerMoment(
                label: 'One person uses a password and a trusted device.',
                state: LearnerMomentState.signingIn,
              ),
              actionLabel: 'Watch the login path',
              onStart: () => setState(() => _started = true),
            )
          else ...[
            const _LessonSection(
              number: '1',
              title: 'See why a password is not enough by itself',
              explanation:
                  'If someone learns a password, they can try to use it. MFA gives the account another chance to stop them.',
            ),
            _LoginSequence(passwordKnown: _passwordKnown, protected: protected),
            const SizedBox(height: AppSpacing.md),
            if (!_passwordKnown)
              FilledButton.icon(
                key: const Key('mfa-reveal-password'),
                onPressed: () => setState(() => _passwordKnown = true),
                icon: const Icon(Icons.visibility_outlined),
                label: const Text('Show what happens if someone knows it'),
              )
            else ...[
              const _PromptLine(
                icon: Icons.warning_amber_rounded,
                color: AppColors.destructive,
                text: 'The password alone can now open the account.',
              ),
              const SizedBox(height: AppSpacing.md),
              const Text(
                'What could add another check?',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900),
              ),
              const SizedBox(height: AppSpacing.sm),
              _ChoiceWrap(
                selected: _layer,
                choices: const {
                  'approval': 'An approval in your trusted app',
                  'longer': 'A longer version of the same password',
                  'username': 'Your username again',
                },
                onSelected: (value) => setState(() => _layer = value),
              ),
              if (_layer != null && !protected) ...[
                const SizedBox(height: AppSpacing.sm),
                const Text(
                  'That does not create a separate check. Try the trusted-app approval.',
                  style: TextStyle(
                    color: AppColors.caution,
                    fontWeight: FontWeight.w700,
                  ),
                ),
              ],
            ],
            if (protected) ...[
              const SizedBox(height: AppSpacing.lg),
              const _PromptLine(
                icon: Icons.gpp_good_outlined,
                color: AppColors.protective,
                text:
                    'The password works, but the extra check blocks the other person.',
              ),
              const SizedBox(height: AppSpacing.lg),
              const _StableLearnerMoment(
                label:
                    'The same account owner sees an unexpected approval request.',
                state: LearnerMomentState.checking,
              ),
              const SizedBox(height: AppSpacing.lg),
              const _LessonSection(
                number: '2',
                title: 'Handle an unexpected approval safely',
                explanation:
                    'A code or approval can be the last step into an account. Treat one you did not request as a warning, not a chore to clear.',
              ),
              Text(
                'A code appears when you did not sign in',
                style: Theme.of(
                  context,
                ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w900),
              ),
              const SizedBox(height: AppSpacing.sm),
              _ChoiceWrap(
                selected: _unexpectedCode,
                choices: const {
                  'deny': 'Deny it and check your account',
                  'share': 'Share the code with support',
                  'approve': 'Approve it so the alert stops',
                },
                onSelected: (value) => setState(() => _unexpectedCode = value),
              ),
              if (_unexpectedCode != null) ...[
                const SizedBox(height: AppSpacing.md),
                _ConsequenceBanner(
                  safe: _unexpectedCode == 'deny',
                  safeText:
                      'You block the request and check the account through your usual app.',
                  riskText:
                      'A code or approval can be the final key. Do not share or approve one you did not request.',
                ),
              ],
            ],
            if (_unexpectedCode != null)
              _FinishLesson(
                completed: widget.completed,
                takeaway: 'MFA adds a check beyond the password.',
                practiceLessonId: _unexpectedCode == 'deny'
                    ? null
                    : 'mfa_basics',
                onPressed: widget.onFinished,
              ),
          ],
        ],
      ),
    );
  }
}

class QrPhishingPrototype extends StatefulWidget {
  const QrPhishingPrototype({
    required this.onFinished,
    required this.completed,
    super.key,
  });

  final VoidCallback? onFinished;
  final bool completed;

  @override
  State<QrPhishingPrototype> createState() => _QrPhishingPrototypeState();
}

class _QrPhishingPrototypeState extends State<QrPhishingPrototype> {
  var _started = false;
  final _inspected = <String>{};
  String? _contrast;
  String? _nextAction;

  @override
  Widget build(BuildContext context) {
    final destinationVisible = _inspected.length >= 2;
    return _LessonCanvas(
      key: const Key('prototype-qr-phishing'),
      icon: Icons.qr_code_scanner,
      accent: AppColors.caution,
      title: 'Inspect the place around the QR code',
      intro: 'Look at the whole poster before you decide whether to scan.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (!_started)
            _LessonPrimer(
              id: 'qr',
              title: 'First, why does a QR code need a second look?',
              definition:
                  'A QR code is a picture that can open an address. You cannot read that address from the squares alone, so both the place around it and the address it reveals matter.',
              visual: const _QrCodeExplainer(),
              actionLabel: 'Inspect a real-world example',
              onStart: () => setState(() => _started = true),
            )
          else ...[
            const _LessonSection(
              number: '1',
              title: 'Check the situation before scanning',
              explanation:
                  'Look for who posted it, what it asks you to do, signs that it was changed, and a trusted alternative.',
            ),
            _QrPosterScene(
              inspected: _inspected,
              onInspect: (value) => setState(() => _inspected.add(value)),
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              _inspected.isEmpty
                  ? 'Tap anything you would check first.'
                  : '${_inspected.length} ${_inspected.length == 1 ? 'detail' : 'details'} checked. Each one adds context.',
              style: const TextStyle(
                color: AppColors.textSecondary,
                fontWeight: FontWeight.w700,
              ),
            ),
            LearningReveal(
              visible: destinationVisible,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _DestinationReveal(),
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '2',
                    title: 'Compare how you could verify it',
                    explanation:
                        'A QR code is not automatically dangerous. The safer move is to use information you can check without depending on the hidden route.',
                  ),
                  _ChoiceWrap(
                    selected: _contrast,
                    choices: const {
                      'independent':
                          'Use the campus parking page or office listed outside the code',
                      'same_route':
                          'Use the QR page to ask who posted the code',
                      'polished':
                          'Trust it because the poster looks professional',
                    },
                    onSelected: (value) => setState(() => _contrast = value),
                  ),
                  if (_contrast != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    _ConsequenceBanner(
                      safe: _contrast == 'independent',
                      safeText:
                          'Right. You can check the same claim without letting the hidden route choose the destination for you.',
                      riskText:
                          'That still depends on the QR route. A polished sign can help people trust something without proving who controls it.',
                    ),
                  ],
                ],
              ),
            ),
            LearningReveal(
              visible: _contrast != null,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '3',
                    title: 'Choose the next step',
                    explanation:
                        'Use the situation and revealed address together. Then pick a route you control.',
                  ),
                  const Text(
                    'What would you do next?',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  _ChoiceWrap(
                    selected: _nextAction,
                    choices: const {
                      'official': 'Open the campus parking page yourself',
                      'continue': 'Continue because the poster looks polished',
                      'ask_link': 'Use the QR page to ask who posted it',
                    },
                    onSelected: (value) => setState(() => _nextAction = value),
                  ),
                  if (_nextAction != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    _ConsequenceBanner(
                      safe: _nextAction == 'official',
                      safeText:
                          'You leave the hidden route and verify the offer on the official campus page.',
                      riskText:
                          'The poster and QR page still control the route. A polished design does not prove who posted it.',
                    ),
                  ],
                ],
              ),
            ),
            if (_nextAction != null)
              _FinishLesson(
                completed: widget.completed,
                takeaway:
                    'QR codes hide the destination. Check the context and the address.',
                practiceLessonId: _nextAction == 'official'
                    ? null
                    : 'qr_phishing',
                onPressed: widget.onFinished,
              ),
          ],
        ],
      ),
    );
  }
}

class MalwarePhishingPrototype extends StatefulWidget {
  const MalwarePhishingPrototype({
    required this.onFinished,
    required this.completed,
    super.key,
  });

  final VoidCallback? onFinished;
  final bool completed;

  @override
  State<MalwarePhishingPrototype> createState() =>
      _MalwarePhishingPrototypeState();
}

class _MalwarePhishingPrototypeState extends State<MalwarePhishingPrototype> {
  var _started = false;
  String? _left;
  String? _right;
  String? _middleCase;
  String? _transfer;

  @override
  Widget build(BuildContext context) {
    final comparisonComplete = _left == 'phishing' && _right == 'malware';
    return _LessonCanvas(
      key: const Key('prototype-malware-phishing'),
      icon: Icons.compare_arrows,
      accent: AppColors.learning,
      title: 'Compare a trick with harmful software',
      intro: 'Label what each picture actually shows.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (!_started)
            _LessonPrimer(
              id: 'malware',
              title: 'First, these are different things',
              definition:
                  'Phishing tries to trick a person into doing something. Malware is harmful software that runs on a device. They can be connected, but one does not automatically prove the other happened.',
              visual: const _ThreatDifferencePreview(),
              actionLabel: 'Compare two examples',
              onStart: () => setState(() => _started = true),
            )
          else ...[
            const _LessonSection(
              number: '1',
              title: 'Name what each picture shows',
              explanation:
                  'Focus on the behavior: is someone being tricked, or is software already harming a device?',
            ),
            LayoutBuilder(
              builder: (context, constraints) {
                final cards = [
                  _ComparisonCase(
                    key: const Key('malware-compare-phishing'),
                    icon: Icons.mark_email_unread_outlined,
                    title: 'A message asks for a password',
                    detail:
                        'The message tries to make a person open a fake sign-in page.',
                    selected: _left,
                    onSelected: (value) => setState(() => _left = value),
                  ),
                  _ComparisonCase(
                    key: const Key('malware-compare-malware'),
                    icon: Icons.computer_outlined,
                    title: 'Unknown software changes files',
                    detail:
                        'A device shows harmful software behavior after a program runs.',
                    selected: _right,
                    onSelected: (value) => setState(() => _right = value),
                  ),
                ];
                if (constraints.maxWidth < 650) {
                  return Column(
                    children: [
                      cards.first,
                      const SizedBox(height: AppSpacing.md),
                      cards.last,
                    ],
                  );
                }
                return Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(child: cards.first),
                    const SizedBox(width: AppSpacing.md),
                    Expanded(child: cards.last),
                  ],
                );
              },
            ),
            if ((_left != null || _right != null) && !comparisonComplete) ...[
              const SizedBox(height: AppSpacing.sm),
              const Text(
                'Look at what is happening: a trick aimed at a person, or software acting on a device?',
                style: TextStyle(
                  color: AppColors.caution,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
            LearningReveal(
              visible: comparisonComplete,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _CauseEffectChain(),
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '2',
                    title: 'Say what the evidence does and does not show',
                    explanation:
                        'A downloaded file may create risk. It does not show that harmful software ran unless there is evidence of what happened next.',
                  ),
                  const _EmailPanel(
                    sender: 'Event Team <flyer@event-help.invalid>',
                    subject: 'Open the event schedule',
                    body:
                        'A file downloads, but no one opens it and the device shows no unusual behavior.',
                    action: 'Open schedule',
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  _ChoiceWrap(
                    selected: _middleCase,
                    choices: const {
                      'risk_not_proof':
                          'It could be a risky lure, but malware has not been shown to run',
                      'malware_proven':
                          'Malware definitely ran when the file downloaded',
                      'safe_download':
                          'A downloaded file is always safe if it is not opened',
                    },
                    onSelected: (value) => setState(() => _middleCase = value),
                  ),
                  if (_middleCase != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    _ConsequenceBanner(
                      safe: _middleCase == 'risk_not_proof',
                      safeText:
                          'Good distinction. Treat the file carefully, but do not claim harmful software ran without evidence.',
                      riskText:
                          'That goes farther than the facts. A download can be a risk without proving what happened on the device.',
                    ),
                  ],
                ],
              ),
            ),
            LearningReveal(
              visible: _middleCase != null,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const SizedBox(height: AppSpacing.lg),
                  const _LessonSection(
                    number: '3',
                    title: 'Apply the difference to a new situation',
                    explanation:
                        'Use the evidence you have. Avoid calling a destination safe or claiming malware ran without proof.',
                  ),
                  Text(
                    'Now apply the difference',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  const _EmailPanel(
                    sender: 'Billing <invoice@billing-help.invalid>',
                    subject: 'Invoice attached',
                    body:
                        'Open the attached file today. No device behavior has been observed.',
                    action: 'Open invoice',
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  _ChoiceWrap(
                    selected: _transfer,
                    choices: const {
                      'not_proven':
                          'It may be phishing. Malware has not been proven.',
                      'malware_ran': 'Malware definitely ran.',
                      'safe': 'It is safe because nothing happened yet.',
                    },
                    onSelected: (value) => setState(() => _transfer = value),
                  ),
                  if (_transfer != null) ...[
                    const SizedBox(height: AppSpacing.md),
                    _ConsequenceBanner(
                      safe: _transfer == 'not_proven',
                      safeText:
                          'Right. The message is a trick. The attachment could expose the device, but evidence is needed before saying malware ran.',
                      riskText:
                          'The message is suspicious, but it does not prove harmful software ran—or prove the file is safe.',
                    ),
                  ],
                ],
              ),
            ),
            if (_transfer != null)
              _FinishLesson(
                completed: widget.completed,
                takeaway:
                    'Phishing is a trick. Malware is harmful software. One can lead to the other.',
                practiceLessonId: _transfer == 'not_proven'
                    ? null
                    : 'malware_vs_phishing',
                onPressed: widget.onFinished,
              ),
          ],
        ],
      ),
    );
  }
}

class _LessonCanvas extends StatelessWidget {
  const _LessonCanvas({
    required this.icon,
    required this.accent,
    required this.title,
    required this.intro,
    required this.child,
    super.key,
  });

  final IconData icon;
  final Color accent;
  final String title;
  final String intro;
  final Widget child;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.lg),
    decoration: BoxDecoration(
      gradient: LinearGradient(
        colors: [accent.withValues(alpha: 0.15), AppColors.surfaceRaised],
      ),
      borderRadius: BorderRadius.circular(AppRadii.hero),
      border: Border.all(color: accent.withValues(alpha: 0.7)),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Icon(icon, color: accent, size: 42),
        const SizedBox(height: AppSpacing.sm),
        Text(
          title,
          style: Theme.of(
            context,
          ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(
          intro,
          style: const TextStyle(color: AppColors.textSecondary, fontSize: 17),
        ),
        const SizedBox(height: AppSpacing.lg),
        child,
      ],
    ),
  );
}

class _LessonPrimer extends StatelessWidget {
  const _LessonPrimer({
    required this.id,
    required this.title,
    required this.definition,
    required this.visual,
    required this.actionLabel,
    required this.onStart,
  });

  final String id;
  final String title;
  final String definition;
  final Widget visual;
  final String actionLabel;
  final VoidCallback onStart;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      Container(
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: AppColors.paper,
          borderRadius: BorderRadius.circular(AppRadii.card),
          border: Border.all(color: AppColors.action),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'THE IDEA',
              style: TextStyle(
                color: AppColors.surfaceRaised,
                fontWeight: FontWeight.w900,
                letterSpacing: 1,
              ),
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(
              title,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.w900,
                color: AppColors.canvas,
              ),
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              definition,
              style: const TextStyle(
                color: AppColors.surfaceRaised,
                fontSize: 19,
                height: 1.55,
              ),
            ),
          ],
        ),
      ),
      const SizedBox(height: AppSpacing.md),
      visual,
      const SizedBox(height: AppSpacing.lg),
      FilledButton.icon(
        key: Key('primer-start-$id'),
        onPressed: onStart,
        icon: const Icon(Icons.play_arrow),
        label: Text(actionLabel),
      ),
    ],
  );
}

class _LessonSection extends StatelessWidget {
  const _LessonSection({
    required this.number,
    required this.title,
    required this.explanation,
  });

  final String number;
  final String title;
  final String explanation;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceRaised.withValues(alpha: 0.82),
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.subtleBorder),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 34,
          height: 34,
          alignment: Alignment.center,
          decoration: const BoxDecoration(
            color: AppColors.action,
            shape: BoxShape.circle,
          ),
          child: Text(
            number,
            style: const TextStyle(
              fontWeight: FontWeight.w900,
              color: AppColors.canvas,
            ),
          ),
        ),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: const TextStyle(fontWeight: FontWeight.w900)),
              const SizedBox(height: 4),
              Text(
                explanation,
                style: const TextStyle(color: AppColors.textSecondary),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

enum LearnerMomentState { noticing, signingIn, checking }

/// One fixed visual identity for every learner shown in these five lessons.
/// Changing a pose or expression never changes their skin, hair, or clothing.
const stableLearnerCharacterVariant = 1;

class _StableLearnerMoment extends StatelessWidget {
  const _StableLearnerMoment({required this.label, required this.state});

  final String label;
  final LearnerMomentState state;

  @override
  Widget build(BuildContext context) => Semantics(
    label: label,
    image: true,
    child: Container(
      constraints: const BoxConstraints(minHeight: 124),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: AppColors.surfaceInset,
        borderRadius: BorderRadius.circular(AppRadii.card),
        border: Border.all(color: AppColors.strongBorder),
      ),
      child: Row(
        children: [
          SizedBox(
            width: 104,
            height: 104,
            child: CustomPaint(painter: _StableLearnerPainter(state: state)),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Text(
              label,
              style: const TextStyle(
                color: AppColors.textSecondary,
                fontSize: 16,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ],
      ),
    ),
  );
}

class _StableLearnerPainter extends CustomPainter {
  const _StableLearnerPainter({required this.state});

  final LearnerMomentState state;

  @override
  void paint(Canvas canvas, Size size) {
    final (emotion, pose) = switch (state) {
      LearnerMomentState.noticing => (
        CharacterEmotion.concerned,
        CharacterPose.phone,
      ),
      LearnerMomentState.signingIn => (
        CharacterEmotion.focused,
        CharacterPose.phone,
      ),
      LearnerMomentState.checking => (
        CharacterEmotion.concerned,
        CharacterPose.stop,
      ),
    };
    paintProfessionalCharacter(
      canvas,
      Offset(size.width * 0.48, size.height - 1),
      scale: 0.57,
      variant: stableLearnerCharacterVariant,
      emotion: emotion,
      pose: pose,
    );
  }

  @override
  bool shouldRepaint(covariant _StableLearnerPainter oldDelegate) =>
      oldDelegate.state != state;
}

class _AddressPartsPreview extends StatelessWidget {
  const _AddressPartsPreview();

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.action.withValues(alpha: 0.11),
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.action),
    ),
    child: const Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'https://museum.example/tickets',
          style: TextStyle(
            fontFamily: 'monospace',
            fontWeight: FontWeight.w900,
          ),
        ),
        SizedBox(height: AppSpacing.sm),
        _AddressPartLabel(
          label: 'https://',
          detail: 'how the browser connects',
          color: AppColors.textMuted,
        ),
        _AddressPartLabel(
          label: 'museum.example',
          detail: 'the website name to check first',
          color: AppColors.protective,
        ),
        _AddressPartLabel(
          label: '/tickets',
          detail: 'a page inside that website',
          color: AppColors.action,
        ),
      ],
    ),
  );
}

class _AddressPartLabel extends StatelessWidget {
  const _AddressPartLabel({
    required this.label,
    required this.detail,
    required this.color,
  });

  final String label;
  final String detail;
  final Color color;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 4),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          margin: const EdgeInsets.only(top: 4),
          width: 8,
          height: 8,
          decoration: BoxDecoration(color: color, shape: BoxShape.circle),
        ),
        const SizedBox(width: AppSpacing.sm),
        Expanded(
          child: Text.rich(
            TextSpan(
              children: [
                TextSpan(
                  text: '$label — ',
                  style: TextStyle(
                    color: color,
                    fontFamily: 'monospace',
                    fontWeight: FontWeight.w900,
                  ),
                ),
                TextSpan(
                  text: detail,
                  style: const TextStyle(color: AppColors.textSecondary),
                ),
              ],
            ),
          ),
        ),
      ],
    ),
  );
}

class _UrlHostInspector extends StatelessWidget {
  const _UrlHostInspector({required this.checked, required this.onCheck});

  final bool checked;
  final VoidCallback onCheck;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: checked,
    label: 'Inspect the website name example-login.invalid',
    child: InkWell(
      key: const Key('url-website-name'),
      onTap: checked ? null : onCheck,
      borderRadius: BorderRadius.circular(AppRadii.control),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 260),
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: (checked ? AppColors.protective : AppColors.caution)
              .withValues(alpha: 0.13),
          borderRadius: BorderRadius.circular(AppRadii.control),
          border: Border.all(
            color: checked ? AppColors.protective : AppColors.caution,
            width: 2,
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Tap the highlighted website name'),
            const SizedBox(height: AppSpacing.xs),
            const FittedBox(
              fit: BoxFit.scaleDown,
              alignment: Alignment.centerLeft,
              child: Text.rich(
                TextSpan(
                  children: [
                    TextSpan(
                      text: 'https://school.',
                      style: TextStyle(
                        color: AppColors.textMuted,
                        fontFamily: 'monospace',
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    TextSpan(
                      text: 'example-login.invalid',
                      style: TextStyle(
                        color: AppColors.caution,
                        fontFamily: 'monospace',
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    TextSpan(
                      text: '/reset',
                      style: TextStyle(
                        color: AppColors.textMuted,
                        fontFamily: 'monospace',
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: AppSpacing.xs),
            Text(
              checked
                  ? 'The website name in this fictional address is example-login.invalid. “school” is only a word before it; it does not make this a school website.'
                  : '“school” looks familiar, but first find the highlighted website name before the /.',
              style: const TextStyle(color: AppColors.textSecondary),
            ),
            if (checked) ...[
              const SizedBox(height: AppSpacing.sm),
              const _PromptLine(
                icon: Icons.keyboard_arrow_right_rounded,
                color: AppColors.protective,
                text:
                    'If it claims to be from your school, open the school website you already know instead of using this link.',
              ),
            ],
          ],
        ),
      ),
    ),
  );
}

class _QrCodeExplainer extends StatelessWidget {
  const _QrCodeExplainer();

  @override
  Widget build(BuildContext context) => const _StaticTeachingCard(
    icon: Icons.qr_code_2,
    title: 'QR picture → typed address',
    detail:
        'The squares are not readable like a normal web address. Check where the code is posted, then read the address before continuing.',
    accent: AppColors.caution,
  );
}

class _ThreatDifferencePreview extends StatelessWidget {
  const _ThreatDifferencePreview();

  @override
  Widget build(BuildContext context) => const _StaticTeachingCard(
    icon: Icons.compare_arrows,
    title: 'Person trick ≠ harmful software',
    detail:
        'Phishing targets a person’s decision. Malware runs as software on a device. A trick can lead to malware, but they are not the same claim.',
    accent: AppColors.learning,
  );
}

class _StaticTeachingCard extends StatelessWidget {
  const _StaticTeachingCard({
    required this.icon,
    required this.title,
    required this.detail,
    required this.accent,
  });

  final IconData icon;
  final String title;
  final String detail;
  final Color accent;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: accent.withValues(alpha: 0.11),
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: accent),
    ),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, size: 42, color: accent),
        const SizedBox(width: AppSpacing.md),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(title, style: const TextStyle(fontWeight: FontWeight.w900)),
              const SizedBox(height: 4),
              Text(
                detail,
                style: const TextStyle(color: AppColors.textSecondary),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _PhoneMessage extends StatelessWidget {
  const _PhoneMessage({required this.sender, required this.children});

  final String sender;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.lg),
    decoration: BoxDecoration(
      color: const Color(0xff111827),
      borderRadius: BorderRadius.circular(28),
      border: Border.all(color: AppColors.strongBorder, width: 3),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            const CircleAvatar(
              backgroundColor: AppColors.action,
              child: Icon(Icons.person_outline, color: Colors.white),
            ),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Text(
                sender,
                style: const TextStyle(fontWeight: FontWeight.w900),
              ),
            ),
            const Text('now', style: TextStyle(color: AppColors.textMuted)),
          ],
        ),
        const SizedBox(height: AppSpacing.md),
        Container(
          padding: const EdgeInsets.all(AppSpacing.md),
          decoration: BoxDecoration(
            color: AppColors.surfaceRaised,
            borderRadius: BorderRadius.circular(AppRadii.card),
          ),
          child: DefaultTextStyle(
            style: const TextStyle(
              color: AppColors.textPrimary,
              fontSize: 18,
              height: 1.6,
            ),
            child: Wrap(
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: 4,
              runSpacing: 4,
              children: children,
            ),
          ),
        ),
      ],
    ),
  );
}

class _InlineClue extends StatelessWidget {
  const _InlineClue({
    required this._label,
    required this._selected,
    required this._onTap,
    super.key,
  });

  final String _label;
  final bool _selected;
  final VoidCallback? _onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: _selected,
    label: _label,
    child: InkWell(
      onTap: _onTap,
      borderRadius: BorderRadius.circular(6),
      child: Container(
        constraints: const BoxConstraints(minHeight: 48),
        alignment: Alignment.center,
        padding: const EdgeInsets.symmetric(horizontal: 6),
        decoration: BoxDecoration(
          color: _selected
              ? AppColors.destructive.withValues(alpha: 0.18)
              : AppColors.caution.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(6),
          border: Border.all(
            color: _selected ? AppColors.destructive : AppColors.caution,
          ),
        ),
        child: Text(
          _label,
          style: TextStyle(
            color: _selected ? AppColors.destructive : AppColors.textPrimary,
            fontWeight: FontWeight.w900,
          ),
        ),
      ),
    ),
  );
}

class _AnatomyStrip extends StatelessWidget {
  const _AnatomyStrip();

  @override
  Widget build(BuildContext context) => Wrap(
    spacing: AppSpacing.sm,
    runSpacing: AppSpacing.sm,
    children: const [
      _AnatomyPart(label: 'HOOK', value: 'Account notice'),
      _AnatomyPart(label: 'PRESSURE', value: 'Closes today'),
      _AnatomyPart(label: 'ACTION', value: 'Verify now'),
      _AnatomyPart(label: 'GOAL', value: 'Control your next step'),
    ],
  );
}

class _AnatomyPart extends StatelessWidget {
  const _AnatomyPart({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Container(
    width: 150,
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.subtleBorder),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(
            color: AppColors.learning,
            fontWeight: FontWeight.w900,
            letterSpacing: 1,
          ),
        ),
        const SizedBox(height: 4),
        Text(value),
      ],
    ),
  );
}

class _EmailPanel extends StatelessWidget {
  const _EmailPanel({
    required this.sender,
    required this.subject,
    required this.body,
    required this.action,
  });

  final String sender;
  final String subject;
  final String body;
  final String action;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.strongBorder),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(sender, style: const TextStyle(fontWeight: FontWeight.w800)),
        const Divider(),
        Text(subject, style: const TextStyle(fontWeight: FontWeight.w900)),
        const SizedBox(height: AppSpacing.sm),
        Text(body),
        const SizedBox(height: AppSpacing.md),
        IgnorePointer(
          child: FilledButton(onPressed: () {}, child: Text(action)),
        ),
        const SizedBox(height: AppSpacing.xs),
        const Text(
          'Synthetic example · button disabled',
          style: TextStyle(color: AppColors.textMuted, fontSize: 12),
        ),
      ],
    ),
  );
}

class _UrlWorkbench extends StatelessWidget {
  const _UrlWorkbench({required this.decoded, required this.onDecode});

  final bool decoded;
  final VoidCallback onDecode;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: const Color(0xff101725),
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.action),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Row(
          children: [
            Icon(Icons.lock_outline, size: 18, color: AppColors.protective),
            SizedBox(width: AppSpacing.xs),
            Expanded(
              child: Text(
                'Synthetic address',
                style: TextStyle(color: AppColors.textMuted),
              ),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.sm),
        FittedBox(
          fit: BoxFit.scaleDown,
          alignment: Alignment.centerLeft,
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text(
                'https://',
                style: TextStyle(
                  color: AppColors.textMuted,
                  fontFamily: 'monospace',
                  fontWeight: FontWeight.w800,
                ),
              ),
              const Text(
                'library.example',
                style: TextStyle(
                  color: AppColors.protective,
                  fontFamily: 'monospace',
                  fontWeight: FontWeight.w800,
                ),
              ),
              const Text(
                '/files/annual',
                style: TextStyle(
                  color: AppColors.textMuted,
                  fontFamily: 'monospace',
                  fontWeight: FontWeight.w800,
                ),
              ),
              Semantics(
                button: true,
                label: decoded
                    ? 'Decoded URL section: space'
                    : 'Encoded URL section: percent 20',
                child: InkWell(
                  key: const Key('url-encoded-section'),
                  onTap: decoded ? null : onDecode,
                  borderRadius: BorderRadius.circular(8),
                  child: AnimatedContainer(
                    duration: const Duration(milliseconds: 320),
                    constraints: const BoxConstraints(minHeight: 40),
                    alignment: Alignment.center,
                    padding: const EdgeInsets.symmetric(horizontal: 8),
                    decoration: BoxDecoration(
                      color:
                          (decoded ? AppColors.protective : AppColors.caution)
                              .withValues(alpha: 0.16),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: decoded
                            ? AppColors.protective
                            : AppColors.caution,
                      ),
                    ),
                    child: Text(
                      decoded ? ' space ' : '%20',
                      style: const TextStyle(
                        fontFamily: 'monospace',
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: AppSpacing.sm),
        Text(
          decoded
              ? 'The browser reads %20 as a space: annual report.'
              : 'What does this highlighted code mean? Tap it to find out.',
          style: TextStyle(
            color: decoded ? AppColors.protective : AppColors.caution,
            fontWeight: FontWeight.w800,
          ),
        ),
      ],
    ),
  );
}

class _UrlComparison extends StatelessWidget {
  const _UrlComparison({required this.selected, required this.onSelected});

  final String? selected;
  final ValueChanged<String> onSelected;

  @override
  Widget build(BuildContext context) => Column(
    children: [
      _UrlCandidate(
        id: 'encoded-normal',
        label: 'city.example/parking',
        note: 'The website name is city.example.',
        selected: selected == 'encoded-normal',
        onTap: () => onSelected('encoded-normal'),
      ),
      const SizedBox(height: AppSpacing.sm),
      _UrlCandidate(
        id: 'lookalike',
        label: 'city.example-parking.invalid/confirm',
        note: 'The website name is example-parking.invalid.',
        selected: selected == 'lookalike',
        onTap: () => onSelected('lookalike'),
      ),
    ],
  );
}

class _UrlCandidate extends StatelessWidget {
  const _UrlCandidate({
    required this.id,
    required this.label,
    required this.note,
    required this.selected,
    required this.onTap,
  });

  final String id;
  final String label;
  final String note;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: selected,
    child: InkWell(
      key: Key('url-candidate-$id'),
      onTap: onTap,
      borderRadius: BorderRadius.circular(AppRadii.control),
      child: Container(
        width: double.infinity,
        constraints: const BoxConstraints(minHeight: 64),
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: selected
              ? AppColors.action.withValues(alpha: 0.15)
              : AppColors.surfaceInset,
          borderRadius: BorderRadius.circular(AppRadii.control),
          border: Border.all(
            color: selected ? AppColors.action : AppColors.subtleBorder,
            width: selected ? 2 : 1,
          ),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              label,
              style: const TextStyle(
                fontFamily: 'monospace',
                fontWeight: FontWeight.w900,
              ),
            ),
            const SizedBox(height: 4),
            Text(note, style: const TextStyle(color: AppColors.textSecondary)),
          ],
        ),
      ),
    ),
  );
}

class _LoginSequence extends StatelessWidget {
  const _LoginSequence({required this.passwordKnown, required this.protected});

  final bool passwordKnown;
  final bool protected;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.subtleBorder),
    ),
    child: Column(
      children: [
        Wrap(
          alignment: WrapAlignment.center,
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: AppSpacing.sm,
          runSpacing: AppSpacing.sm,
          children: [
            const _LoginNode(icon: Icons.person_outline, label: 'Account'),
            const Icon(Icons.arrow_forward, color: AppColors.textMuted),
            _LoginNode(
              icon: passwordKnown
                  ? Icons.visibility_outlined
                  : Icons.password_outlined,
              label: passwordKnown ? 'Password known' : 'Password',
              color: passwordKnown ? AppColors.destructive : AppColors.action,
            ),
            const Icon(Icons.arrow_forward, color: AppColors.textMuted),
            if (protected) ...[
              const _LoginNode(
                icon: Icons.phonelink_lock_outlined,
                label: 'Second check',
                color: AppColors.protective,
              ),
              const Icon(Icons.block, color: AppColors.destructive),
              const _LoginNode(
                icon: Icons.lock_outline,
                label: 'Blocked',
                color: AppColors.protective,
              ),
            ] else
              _LoginNode(
                icon: passwordKnown
                    ? Icons.lock_open_outlined
                    : Icons.lock_outline,
                label: passwordKnown ? 'Access opens' : 'Access',
                color: passwordKnown
                    ? AppColors.destructive
                    : AppColors.protective,
              ),
          ],
        ),
      ],
    ),
  );
}

class _LoginNode extends StatelessWidget {
  const _LoginNode({
    required this.icon,
    required this.label,
    this.color = AppColors.action,
  });

  final IconData icon;
  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) => AnimatedContainer(
    duration: const Duration(milliseconds: 260),
    width: 112,
    constraints: const BoxConstraints(minHeight: 72),
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: color.withValues(alpha: 0.14),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: color),
    ),
    child: Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, color: color),
        const SizedBox(height: 4),
        Text(
          label,
          textAlign: TextAlign.center,
          style: const TextStyle(fontWeight: FontWeight.w800),
        ),
      ],
    ),
  );
}

class _QrPosterScene extends StatelessWidget {
  const _QrPosterScene({required this.inspected, required this.onInspect});

  final Set<String> inspected;
  final ValueChanged<String> onInspect;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(
      horizontal: AppSpacing.md,
      vertical: AppSpacing.lg,
    ),
    decoration: BoxDecoration(
      gradient: const LinearGradient(
        colors: [Color(0xff253154), Color(0xff151b2c)],
      ),
      borderRadius: BorderRadius.circular(AppRadii.hero),
      border: Border.all(color: AppColors.caution),
    ),
    clipBehavior: Clip.antiAlias,
    child: Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 430),
        child: Container(
          padding: const EdgeInsets.all(AppSpacing.md),
          decoration: BoxDecoration(
            color: const Color(0xfffff4d2),
            borderRadius: BorderRadius.circular(8),
            boxShadow: const [BoxShadow(color: Colors.black38, blurRadius: 14)],
          ),
          child: Column(
            children: [
              _PosterRegion(
                id: 'source',
                label: 'Campus Events Office',
                selected: inspected.contains('source'),
                onTap: () => onInspect('source'),
              ),
              const SizedBox(height: AppSpacing.sm),
              const Text(
                'FREE EVENT PARKING',
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: Color(0xff17203a),
                  fontSize: 22,
                  fontWeight: FontWeight.w900,
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
              _PosterRegion(
                id: 'action',
                label: 'Scan and sign in before noon',
                selected: inspected.contains('action'),
                onTap: () => onInspect('action'),
              ),
              const SizedBox(height: AppSpacing.lg),
              Stack(
                alignment: Alignment.center,
                children: [
                  const SizedBox(
                    width: 120,
                    height: 120,
                    child: CustomPaint(painter: _QrPatternPainter()),
                  ),
                  Positioned(
                    right: 0,
                    top: 0,
                    child: _PosterRegion(
                      id: 'sticker',
                      label: 'Sticker edge',
                      selected: inspected.contains('sticker'),
                      onTap: () => onInspect('sticker'),
                      compact: true,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: AppSpacing.lg),
              _PosterRegion(
                id: 'alternative',
                label: 'Parking office · Building A',
                selected: inspected.contains('alternative'),
                onTap: () => onInspect('alternative'),
              ),
            ],
          ),
        ),
      ),
    ),
  );
}

class _PosterRegion extends StatelessWidget {
  const _PosterRegion({
    required this.id,
    required this.label,
    required this.selected,
    required this.onTap,
    this.compact = false,
  });

  final String id;
  final String label;
  final bool selected;
  final VoidCallback onTap;
  final bool compact;

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    selected: selected,
    label: label,
    child: InkWell(
      key: Key('qr-context-$id'),
      onTap: onTap,
      child: Container(
        constraints: const BoxConstraints(minHeight: 48),
        padding: EdgeInsets.symmetric(
          horizontal: compact ? 6 : 10,
          vertical: 7,
        ),
        decoration: BoxDecoration(
          color: selected
              ? AppColors.caution.withValues(alpha: 0.3)
              : Colors.white.withValues(alpha: 0.62),
          border: Border.all(
            color: selected ? AppColors.caution : const Color(0xff526079),
            width: selected ? 3 : 1,
          ),
          borderRadius: BorderRadius.circular(6),
        ),
        child: Text(
          selected ? '✓ $label' : label,
          textAlign: TextAlign.center,
          style: const TextStyle(
            color: Color(0xff17203a),
            fontWeight: FontWeight.w900,
          ),
        ),
      ),
    ),
  );
}

class _QrPatternPainter extends CustomPainter {
  const _QrPatternPainter();

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = Colors.white);
    final cell = size.width / 15;
    final dark = Paint()..color = const Color(0xff111827);
    for (var row = 0; row < 15; row++) {
      for (var col = 0; col < 15; col++) {
        final finder =
            (row < 5 && col < 5) ||
            (row < 5 && col > 9) ||
            (row > 9 && col < 5);
        final bit = finder || ((row * 7 + col * 11 + row * col) % 5 < 2);
        if (bit) {
          canvas.drawRect(
            Rect.fromLTWH(col * cell, row * cell, cell, cell),
            dark,
          );
        }
      }
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class _DestinationReveal extends StatelessWidget {
  const _DestinationReveal();

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.caution.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.caution),
    ),
    child: const Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'DESTINATION REVEALED',
          style: TextStyle(
            color: AppColors.caution,
            fontWeight: FontWeight.w900,
            letterSpacing: 1,
          ),
        ),
        SizedBox(height: AppSpacing.xs),
        SelectableText(
          'parking-help.invalid/claim',
          style: TextStyle(fontFamily: 'monospace', fontSize: 17),
        ),
        SizedBox(height: AppSpacing.xs),
      ],
    ),
  );
}

class _ComparisonCase extends StatelessWidget {
  const _ComparisonCase({
    required this.icon,
    required this.title,
    required this.detail,
    required this.selected,
    required this.onSelected,
    super.key,
  });

  final IconData icon;
  final String title;
  final String detail;
  final String? selected;
  final ValueChanged<String> onSelected;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.subtleBorder),
    ),
    child: Column(
      children: [
        Icon(icon, size: 58, color: AppColors.learning),
        const SizedBox(height: AppSpacing.sm),
        Text(
          title,
          textAlign: TextAlign.center,
          style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w900),
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(
          detail,
          textAlign: TextAlign.center,
          style: const TextStyle(color: AppColors.textSecondary),
        ),
        const SizedBox(height: AppSpacing.md),
        Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            for (final choice in const {
              'phishing': 'Phishing',
              'malware': 'Malware',
            }.entries)
              Padding(
                padding: const EdgeInsets.only(bottom: 6),
                child: OutlinedButton.icon(
                  onPressed: () => onSelected(choice.key),
                  icon: Icon(
                    selected == choice.key
                        ? Icons.radio_button_checked
                        : Icons.radio_button_unchecked,
                  ),
                  label: Text(choice.value),
                ),
              ),
          ],
        ),
      ],
    ),
  );
}

class _CauseEffectChain extends StatelessWidget {
  const _CauseEffectChain();

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(AppSpacing.md),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(AppRadii.card),
      border: Border.all(color: AppColors.caution),
    ),
    child: const Wrap(
      alignment: WrapAlignment.center,
      crossAxisAlignment: WrapCrossAlignment.center,
      spacing: AppSpacing.sm,
      runSpacing: AppSpacing.sm,
      children: [
        _ChainNode(icon: Icons.psychology_alt_outlined, label: 'TRICK'),
        Icon(Icons.arrow_forward, color: AppColors.caution),
        _ChainNode(icon: Icons.touch_app_outlined, label: 'USER ACTION'),
        Icon(Icons.arrow_forward, color: AppColors.caution),
        _ChainNode(
          icon: Icons.warning_amber_rounded,
          label: 'POSSIBLE\nMALWARE EXPOSURE',
        ),
      ],
    ),
  );
}

class _ChainNode extends StatelessWidget {
  const _ChainNode({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) => Container(
    width: 142,
    constraints: const BoxConstraints(minHeight: 86),
    padding: const EdgeInsets.all(AppSpacing.sm),
    decoration: BoxDecoration(
      color: AppColors.caution.withValues(alpha: 0.12),
      borderRadius: BorderRadius.circular(AppRadii.control),
      border: Border.all(color: AppColors.caution),
    ),
    child: Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, color: AppColors.caution),
        const SizedBox(height: 4),
        Text(
          label,
          textAlign: TextAlign.center,
          style: const TextStyle(fontWeight: FontWeight.w900),
        ),
      ],
    ),
  );
}

class _ChoiceWrap extends StatelessWidget {
  const _ChoiceWrap({
    required this.selected,
    required this.choices,
    required this.onSelected,
  });

  final String? selected;
  final Map<String, String> choices;
  final ValueChanged<String> onSelected;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (final choice in choices.entries) ...[
        OutlinedButton.icon(
          key: Key('choice-${choice.key}'),
          onPressed: () => onSelected(choice.key),
          style: OutlinedButton.styleFrom(
            minimumSize: const Size(48, 52),
            alignment: Alignment.centerLeft,
            side: BorderSide(
              color: selected == choice.key
                  ? AppColors.action
                  : AppColors.strongBorder,
              width: selected == choice.key ? 2 : 1,
            ),
          ),
          icon: Icon(
            selected == choice.key
                ? Icons.radio_button_checked
                : Icons.radio_button_unchecked,
          ),
          label: Text(choice.value),
        ),
        const SizedBox(height: AppSpacing.xs),
      ],
    ],
  );
}

class _PromptLine extends StatelessWidget {
  const _PromptLine({
    required this.icon,
    required this.color,
    required this.text,
  });

  final IconData icon;
  final Color color;
  final String text;

  @override
  Widget build(BuildContext context) => Row(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Icon(icon, color: color),
      const SizedBox(width: AppSpacing.sm),
      Expanded(
        child: Text(
          text,
          style: TextStyle(color: color, fontWeight: FontWeight.w800),
        ),
      ),
    ],
  );
}

class _ConsequenceBanner extends StatelessWidget {
  const _ConsequenceBanner({
    required this.safe,
    required this.safeText,
    required this.riskText,
  });

  final bool safe;
  final String safeText;
  final String riskText;

  @override
  Widget build(BuildContext context) {
    final color = safe ? AppColors.protective : AppColors.destructive;
    return Semantics(
      liveRegion: true,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 260),
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.13),
          borderRadius: BorderRadius.circular(AppRadii.card),
          border: Border.all(color: color, width: 2),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(
              safe ? Icons.verified_user_outlined : Icons.warning_amber_rounded,
              color: color,
            ),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: Text(
                safe ? safeText : riskText,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FinishLesson extends StatelessWidget {
  const _FinishLesson({
    required this.completed,
    required this.takeaway,
    required this.onPressed,
    this.technical,
    this.practiceLessonId,
  });

  final bool completed;
  final String takeaway;
  final VoidCallback? onPressed;
  final String? technical;
  final String? practiceLessonId;

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      const SizedBox(height: AppSpacing.lg),
      if (practiceLessonId != null)
        LessonFollowUpPractice(lessonId: practiceLessonId!),
      Container(
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          color: AppColors.learning.withValues(alpha: 0.13),
          borderRadius: BorderRadius.circular(AppRadii.card),
          border: Border.all(color: AppColors.learning),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'REMEMBER',
              style: TextStyle(
                color: AppColors.learning,
                fontWeight: FontWeight.w900,
                letterSpacing: 1,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              takeaway,
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900),
            ),
            if (technical != null) ...[
              const SizedBox(height: AppSpacing.sm),
              Material(
                type: MaterialType.transparency,
                child: ExpansionTile(
                  tilePadding: EdgeInsets.zero,
                  title: const Text('Optional technical detail'),
                  children: [Text(technical!)],
                ),
              ),
            ],
          ],
        ),
      ),
      const SizedBox(height: AppSpacing.md),
      FilledButton.icon(
        key: const Key('prototype-complete'),
        onPressed: completed ? null : onPressed,
        icon: const Icon(Icons.check),
        label: Text(completed ? 'Lesson completed' : 'Complete lesson'),
      ),
    ],
  );
}
