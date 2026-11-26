enum AnchorSceneKind {
  messageArrival,
  socialPressureDemo,
  messageClue,
  patternSequence,
  decision,
  compare,
  urlTarget,
  urlOwnershipDemo,
  urlParts,
  deceptiveUrl,
  lookalike,
  networkFlow,
  supplyImpactDemo,
  defenseLayers,
  orderSteps,
  technical,
  remember,
}

final class AnchorChoice {
  const AnchorChoice({
    required this.id,
    required this.label,
    required this.feedback,
    this.correct = false,
  });

  final String id;
  final String label;
  final String feedback;
  final bool correct;
}

final class AnchorStage {
  const AnchorStage({
    required this.id,
    required this.scene,
    required this.eyebrow,
    required this.title,
    required this.instruction,
    this.sample,
    this.choices = const [],
    this.requiredSelections = 0,
    this.expectedOrder = const [],
    this.takeaways = const [],
    this.technicalBody,
  });

  final String id;
  final AnchorSceneKind scene;
  final String eyebrow;
  final String title;
  final String instruction;
  final String? sample;
  final List<AnchorChoice> choices;
  final int requiredSelections;
  final List<String> expectedOrder;
  final List<String> takeaways;
  final String? technicalBody;

  bool get isTechnical => scene == AnchorSceneKind.technical;
  bool get isRemember => scene == AnchorSceneKind.remember;
}

final class AnchorLessonPlan {
  const AnchorLessonPlan({
    required this.lessonId,
    required this.shortTitle,
    required this.outcome,
    required this.stages,
  });

  final String lessonId;
  final String shortTitle;
  final String outcome;
  final List<AnchorStage> stages;
}

const anchorLessonPlans = <String, AnchorLessonPlan>{
  'social_engineering_basics': AnchorLessonPlan(
    lessonId: 'social_engineering_basics',
    shortTitle: 'Social Engineering',
    outcome: 'Spot pressure and choose your own safe way to check a message.',
    stages: [
      AnchorStage(
        id: 'social_arrival',
        scene: AnchorSceneKind.messageArrival,
        eyebrow: 'NEW MESSAGE',
        title: 'A message wants your attention',
        instruction: 'Read it once. Do not act yet.',
        sample:
            'School Support\nYour account will close in 10 minutes.\nConfirm your password now.',
      ),
      AnchorStage(
        id: 'social_pressure_demo',
        scene: AnchorSceneKind.socialPressureDemo,
        eyebrow: 'WATCH THE TRICK',
        title: 'Pressure tries to shrink your choices',
        instruction:
            'Watch the message pull you toward its button. Then see how a pause gives the choice back.',
      ),
      AnchorStage(
        id: 'social_pressure',
        scene: AnchorSceneKind.messageClue,
        eyebrow: 'SPOT THE CLUE',
        title: 'What creates pressure?',
        instruction: 'Tap the part that tries to rush you.',
        sample:
            'School Support\nYour account will close in 10 minutes.\nConfirm your password now.',
        choices: [
          AnchorChoice(
            id: 'identity',
            label: 'School Support',
            feedback:
                'That is the identity claim. A name can look familiar without proving who sent the message.',
          ),
          AnchorChoice(
            id: 'deadline',
            label: 'close in 10 minutes',
            feedback:
                'Nice catch. The short deadline pushes you to act before you think.',
            correct: true,
          ),
          AnchorChoice(
            id: 'request',
            label: 'Confirm your password',
            feedback:
                'That is the requested action. It is risky, but the deadline is the pressure clue.',
          ),
        ],
      ),
      AnchorStage(
        id: 'social_pattern',
        scene: AnchorSceneKind.patternSequence,
        eyebrow: 'BUILD THE PATTERN',
        title: 'See how the pieces work together',
        instruction: 'Open each step. The last step puts you back in control.',
        requiredSelections: 5,
        choices: [
          AnchorChoice(
            id: 'hook',
            label: 'Hook',
            feedback:
                '“School Support” borrows a familiar role to get attention.',
          ),
          AnchorChoice(
            id: 'pressure',
            label: 'Pressure',
            feedback: '“10 minutes” leaves little time to stop and check.',
          ),
          AnchorChoice(
            id: 'action',
            label: 'Request',
            feedback:
                'The message asks for a password—a secret that protects the account.',
          ),
          AnchorChoice(
            id: 'goal',
            label: 'Possible goal',
            feedback:
                'If this is a scam, the sender may be trying to take over the account.',
          ),
          AnchorChoice(
            id: 'defense',
            label: 'Your defense',
            feedback:
                'Leave the message. Open the saved school portal or call a known help desk number.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'social_decision',
        scene: AnchorSceneKind.decision,
        eyebrow: 'MAKE THE CALL',
        title: 'What would you do?',
        instruction: 'Choose one action. Watch what changes.',
        choices: [
          AnchorChoice(
            id: 'reply',
            label: 'Reply and ask if it is real',
            feedback:
                'You are still asking the same sender. Try a number or app you already know instead.',
          ),
          AnchorChoice(
            id: 'link',
            label: 'Use the sign-in button',
            feedback:
                'That could send your password to a page chosen by the sender.',
          ),
          AnchorChoice(
            id: 'independent',
            label: 'Open the saved school portal',
            feedback:
                'Good move. You chose the route, so the message no longer controls the check.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'social_transfer',
        scene: AnchorSceneKind.compare,
        eyebrow: 'NEW SITUATION',
        title: 'Which message needs more caution?',
        instruction: 'This time, the story is different. Use the same skill.',
        choices: [
          AnchorChoice(
            id: 'calendar',
            label: 'Library: Your book is ready. Pick it up this week.',
            feedback:
                'This message gives time and does not ask for a secret. You can still verify if unsure.',
          ),
          AnchorChoice(
            id: 'bank',
            label: 'Bank alert: Pay now or your account locks in 5 minutes.',
            feedback:
                'Correct. A threat plus a very short deadline is a reason to slow down and verify another way.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'social_technical',
        scene: AnchorSceneKind.technical,
        eyebrow: 'OPTIONAL',
        title: 'Want to see how detectors read this?',
        instruction: 'You do not need this part to finish the lesson.',
        technicalBody:
            'A detector can mark language clues and requested actions as evidence. Those clues do not prove what a sender intended. Confidence should be lower when sender details or message headers are missing.',
      ),
      AnchorStage(
        id: 'social_remember',
        scene: AnchorSceneKind.remember,
        eyebrow: 'REMEMBER',
        title: 'Urgency is a reason to slow down',
        instruction: 'You practiced a skill you can use in any message.',
        takeaways: [
          'Spot the words that rush or threaten you.',
          'Notice what the message wants you to do.',
          'Use a route you already trust to check the claim.',
        ],
      ),
    ],
  ),
  'suspicious_urls': AnchorLessonPlan(
    lessonId: 'suspicious_urls',
    shortTitle: 'Suspicious URLs',
    outcome: 'Find the real website name before trusting familiar words.',
    stages: [
      AnchorStage(
        id: 'url_target',
        scene: AnchorSceneKind.urlTarget,
        eyebrow: 'URL DETECTIVE',
        title: 'Tap the real website name',
        instruction: 'Look at the whole address before you choose.',
        sample: 'https://accounts.example.invalid/security/login',
        choices: [
          AnchorChoice(
            id: 'scheme',
            label: 'https://',
            feedback:
                'This tells the browser how to connect. It does not tell you who owns the site.',
          ),
          AnchorChoice(
            id: 'subdomain',
            label: 'accounts',
            feedback:
                'This is placed before the real website name. A site owner can choose this part.',
          ),
          AnchorChoice(
            id: 'registered',
            label: 'example.invalid',
            feedback: 'That is it. This part is the main ownership clue.',
            correct: true,
          ),
          AnchorChoice(
            id: 'path',
            label: '/security/login',
            feedback:
                'This points to a page inside the site. Familiar words here do not prove ownership.',
          ),
        ],
      ),
      AnchorStage(
        id: 'url_ownership_demo',
        scene: AnchorSceneKind.urlOwnershipDemo,
        eyebrow: 'LEARN IT',
        title: 'A familiar name can point to the wrong door',
        instruction:
            'Watch what could happen when your eyes stop too soon—and how checking the owner prevents it.',
        sample: 'https://accounts.example.invalid/security/login',
      ),
      AnchorStage(
        id: 'url_parts',
        scene: AnchorSceneKind.urlParts,
        eyebrow: 'TRY IT WITH GUIDANCE',
        title: 'Touch each part to reinforce the idea',
        instruction:
            'You just saw the ownership clue. Now open each label and read its job.',
        sample: 'https://accounts.example.invalid/security/login',
        requiredSelections: 4,
        choices: [
          AnchorChoice(
            id: 'scheme',
            label: 'Scheme',
            feedback: 'https:// tells the browser how to connect.',
          ),
          AnchorChoice(
            id: 'subdomain',
            label: 'Subdomain',
            feedback:
                'accounts comes before the real website name. It can be made to look reassuring.',
          ),
          AnchorChoice(
            id: 'registered',
            label: 'Registered domain',
            feedback: 'example.invalid is the main ownership clue.',
            correct: true,
          ),
          AnchorChoice(
            id: 'path',
            label: 'Path',
            feedback:
                '/security/login names a page. It does not identify the site owner.',
          ),
        ],
      ),
      AnchorStage(
        id: 'url_deception',
        scene: AnchorSceneKind.deceptiveUrl,
        eyebrow: 'SPOT THE TRICK',
        title: 'Who actually owns this address?',
        instruction: 'Familiar words may be placed in the wrong part.',
        sample: 'support.example.com.security-check.invalid/account',
        choices: [
          AnchorChoice(
            id: 'familiar',
            label: 'support.example.com',
            feedback:
                'Those familiar words are only before the real domain. They are a distraction.',
          ),
          AnchorChoice(
            id: 'actual',
            label: 'security-check.invalid',
            feedback:
                'Correct. This is the main website name; the familiar words before it belong to this website too.',
            correct: true,
          ),
          AnchorChoice(
            id: 'account',
            label: 'account',
            feedback:
                'That is only the page path. It does not prove the site belongs to an account provider.',
          ),
        ],
      ),
      AnchorStage(
        id: 'url_compare',
        scene: AnchorSceneKind.compare,
        eyebrow: 'COMPARE',
        title: 'Which address deserves more caution?',
        instruction: 'Choose the one that hides its real destination.',
        choices: [
          AnchorChoice(
            id: 'clear',
            label: 'https://portal.example.invalid/account',
            feedback:
                'The page name comes after example.invalid. The ownership clue is easy to see.',
          ),
          AnchorChoice(
            id: 'hidden',
            label: 'https://example.invalid.sign-in-check.invalid',
            feedback:
                'Correct. example.invalid is being used as a subdomain. The real domain is sign-in-check.invalid.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'url_lookalike',
        scene: AnchorSceneKind.lookalike,
        eyebrow: 'LOOK CLOSELY',
        title: 'Find the lookalike character',
        instruction: 'One character is a number pretending to be a letter.',
        sample: 'micros0ft.example.invalid',
        choices: [
          AnchorChoice(
            id: 'i',
            label: 'i',
            feedback: 'That is a normal lowercase i.',
          ),
          AnchorChoice(
            id: 'zero',
            label: '0',
            feedback:
                'You found it. The number 0 is standing in for the letter o.',
            correct: true,
          ),
          AnchorChoice(
            id: 'x',
            label: 'x',
            feedback: 'That x is ordinary. Keep looking for a number.',
          ),
        ],
      ),
      AnchorStage(
        id: 'url_technical',
        scene: AnchorSceneKind.technical,
        eyebrow: 'OPTIONAL',
        title: 'How does the app find the registered domain?',
        instruction: 'You do not need this part to finish the lesson.',
        technicalBody:
            'The app uses a public-suffix-aware parser. This matters because website endings are not always one simple word. The parser finds the registered domain more reliably than always taking the last two labels.',
      ),
      AnchorStage(
        id: 'url_remember',
        scene: AnchorSceneKind.remember,
        eyebrow: 'REMEMBER',
        title: 'Find the owner before trusting the words',
        instruction: 'You can inspect an address without opening it.',
        takeaways: [
          'Find the registered domain first.',
          'Words before or after it can be distractions.',
          'Never open a suspicious link just to inspect it.',
        ],
      ),
    ],
  ),
  'supply_chain_risk': AnchorLessonPlan(
    lessonId: 'supply_chain_risk',
    shortTitle: 'Supply-Chain Risk',
    outcome: 'See how trust travels and how layers of defense limit the harm.',
    stages: [
      AnchorStage(
        id: 'supply_flow',
        scene: AnchorSceneKind.networkFlow,
        eyebrow: 'FOLLOW THE TRUST',
        title: 'One update can reach many places',
        instruction: 'Tap each step to move the update through the network.',
        requiredSelections: 5,
        choices: [
          AnchorChoice(
            id: 'vendor',
            label: 'Software vendor',
            feedback:
                'The vendor creates an update that customers already expect to trust.',
          ),
          AnchorChoice(
            id: 'update',
            label: 'Update',
            feedback:
                'The update carries the vendor’s trusted identity into customer systems.',
          ),
          AnchorChoice(
            id: 'org_a',
            label: 'Organization A',
            feedback: 'One customer receives the update.',
          ),
          AnchorChoice(
            id: 'org_b',
            label: 'Organization B',
            feedback: 'A second customer may trust the same source.',
          ),
          AnchorChoice(
            id: 'org_c',
            label: 'Organization C',
            feedback:
                'A shared supplier can connect the risk to many customers.',
          ),
        ],
      ),
      AnchorStage(
        id: 'supply_impact_demo',
        scene: AnchorSceneKind.supplyImpactDemo,
        eyebrow: 'SEE THE IMPACT',
        title: 'A trusted update can carry a problem inside',
        instruction:
            'Watch the update enter a computer, then notice the everyday harm it can cause.',
      ),
      AnchorStage(
        id: 'supply_access',
        scene: AnchorSceneKind.decision,
        eyebrow: 'MAKE THE CALL',
        title: 'How much access should a vendor get?',
        instruction: 'Choose a rule for a trusted support account.',
        choices: [
          AnchorChoice(
            id: 'broad',
            label: 'Access to every internal system',
            feedback:
                'If the account is taken over, one problem can reach almost everything.',
          ),
          AnchorChoice(
            id: 'limited',
            label: 'Only the systems needed for the job',
            feedback:
                'Good defense. Limited access shrinks what one compromised account can reach.',
            correct: true,
          ),
          AnchorChoice(
            id: 'trusted',
            label: 'Unlimited access because the vendor is trusted',
            feedback:
                'Trust is not a safety control. Trusted accounts can still be misused.',
          ),
        ],
      ),
      AnchorStage(
        id: 'supply_layers',
        scene: AnchorSceneKind.defenseLayers,
        eyebrow: 'BUILD THE DEFENSE',
        title: 'Turn on three safety layers',
        instruction: 'Each layer blocks a different kind of problem.',
        requiredSelections: 3,
        choices: [
          AnchorChoice(
            id: 'verify',
            label: 'Verify the update',
            feedback:
                'Integrity checks help detect an update that changed unexpectedly.',
            correct: true,
          ),
          AnchorChoice(
            id: 'limit',
            label: 'Limit access',
            feedback:
                'Least privilege keeps one account from reaching every system.',
            correct: true,
          ),
          AnchorChoice(
            id: 'monitor',
            label: 'Watch unusual behavior',
            feedback:
                'Monitoring can reveal when a trusted tool acts differently.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'supply_order',
        scene: AnchorSceneKind.orderSteps,
        eyebrow: 'PUT IT IN ORDER',
        title: 'What should happen around an update?',
        instruction: 'Tap the steps in the safest order.',
        expectedOrder: ['verify', 'limit', 'monitor'],
        choices: [
          AnchorChoice(
            id: 'monitor',
            label: 'Watch what it does',
            feedback: 'Keep watching after the update runs.',
          ),
          AnchorChoice(
            id: 'verify',
            label: 'Check the update',
            feedback:
                'Start by checking that the update is the one you expected.',
            correct: true,
          ),
          AnchorChoice(
            id: 'limit',
            label: 'Limit what it can reach',
            feedback: 'Next, keep its access as small as possible.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'supply_transfer',
        scene: AnchorSceneKind.compare,
        eyebrow: 'NEW SITUATION',
        title: 'Which request needs more caution?',
        instruction: 'A familiar vendor is not automatically a safe request.',
        choices: [
          AnchorChoice(
            id: 'calendar',
            label: 'A calendar tool asks only for calendar access.',
            feedback:
                'The request matches the job. It still deserves normal review.',
          ),
          AnchorChoice(
            id: 'payroll',
            label: 'A payroll tool asks for full network access.',
            feedback:
                'Correct. The access is much broader than the job appears to need.',
            correct: true,
          ),
        ],
      ),
      AnchorStage(
        id: 'supply_technical',
        scene: AnchorSceneKind.technical,
        eyebrow: 'OPTIONAL',
        title: 'What works under the hood?',
        instruction: 'You do not need this part to finish the lesson.',
        technicalBody:
            'Signed builds, restricted service accounts, separated networks, and behavior monitoring protect different parts of the chain. A valid signature checks integrity against a signing process. It does not prove that every earlier step was safe.',
      ),
      AnchorStage(
        id: 'supply_remember',
        scene: AnchorSceneKind.remember,
        eyebrow: 'REMEMBER',
        title: 'Trusted connections still need limits',
        instruction:
            'One layer can fail. Several layers make the system harder to misuse.',
        takeaways: [
          'Shared suppliers can connect risk to many customers.',
          'Limit what each vendor or tool can reach.',
          'Verify, limit, and monitor trusted updates.',
        ],
      ),
    ],
  ),
};
