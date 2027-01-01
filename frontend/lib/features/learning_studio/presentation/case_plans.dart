// Only practice copy lives here. The scored question, option IDs, answer
// and explanation always come from the current learning catalog.
import '../domain/learning_studio_models.dart';

part 'foundation_plans.dart';

enum Lab { reveal, evidence, meters, delivery, sources, vault, recovery, factors, prompts, profile, club }

typedef CaseChoice = ({String id, String label, String feedback});

class CaseStep {
  const CaseStep({
    required this.sender,
    required this.question,
    required this.choices,
    required this.correct,
    this.message,
    this.compare = false,
    this.teach,
  }) : lab = null, success = null;

  const CaseStep.lab(this.lab, this.question, this.teach, this.success)
      : sender = '', message = null, compare = false, choices = const [], correct = 'done';

  final Lab? lab;
  final String? teach;
  final String? success;

  final String sender;
  final String? message;
  final String question;
  final List<CaseChoice> choices;
  final String correct;
  final bool compare;

  bool get findClue => message == null;
}

class CasePlan {
  const CasePlan({
    required this.name,
    required this.takeaway,
    required this.skill,
    required this.practice,
    required this.hints,
    required this.review,
  });

  final String name;
  final String takeaway;
  final String skill;
  final List<CaseStep> practice;
  final Map<String, String> hints;
  final CaseStep review;

  CaseStep check(LearningComponent component) {
    final options = component.objects('options');
    final correct = component.correctAnswerId!;
    return CaseStep(
      sender: 'Final check',
      message: component.string('question'),
      question: 'Try it on your own.',
      choices: [
        for (final option in options)
          (
            id: option['answer_id']! as String,
            label: option['text']! as String,
            feedback: option['answer_id'] == correct
                ? component.string('explanation')
                : hints[option['answer_id']] ?? 'Try another way to verify it.',
          ),
      ],
      correct: correct,
    );
  }
}

const casePlans = <String, CasePlan>{
  ..._foundations,
  'phishing_basics': CasePlan(
    name: 'Maya’s prize',
    skill: 'You spotted a password trap.',
    takeaway:
        'A real reward can wait. Open the game yourself to check what’s '
        'yours.',
    practice: [
      CaseStep(
        sender: 'Pixel Park Rewards',
        question: 'Tap the line that puts Maya’s account at risk.',
        teach: 'Phishing uses a believable story to trick you into sharing something valuable.',
        correct: 'c',
        choices: [
          (
            id: 'a',
            label: 'Hi, Maya!',
            feedback:
                'A name makes it personal. Which line asks for something that '
                'could let another person sign in?',
          ),
          (
            id: 'b',
            label: 'You won 1,000 coins!',
            feedback:
                'The coins are the bait. What does the sender want in return?',
          ),
          (
            id: 'c',
            label: 'Enter your game password to collect them.',
            feedback:
                'You caught it. Using a prize to trick someone into giving up '
                'a password is phishing.',
          ),
        ],
      ),
      CaseStep(
        sender: 'Maya',
        message:
            'I actually entered a contest yesterday. What if I really won?',
        question: 'How can Maya check the prize?',
        correct: 'b',
        choices: [
          (
            id: 'a',
            label: 'Ask for proof in the chat',
            feedback:
                'The sender can make up an answer, too. Try a way to check '
                'without them.',
          ),
          (
            id: 'b',
            label: 'Open Pixel Park and check Rewards',
            feedback:
                'Exactly. Maya can find a real prize without giving the '
                'sender control over where she signs in.',
          ),
          (
            id: 'c',
            label: 'Use the link with the game logo',
            feedback:
                'A copied logo can look real. Which option avoids the '
                'sender’s link?',
          ),
        ],
      ),
      CaseStep(
        sender: 'Pixel Park Rewards',
        message:
            'Both messages have the same logo. Look at what each one asks '
            'Maya to do.',
        question: 'Which one lets Maya stay in control?',
        compare: true,
        correct: 'a',
        choices: [
          (
            id: 'a',
            label:
                '“Open Pixel Park from your home screen and check Rewards.”',
            feedback:
                'Yes. Maya chooses how to open the game. She can still check '
                'the claim, even if she doubts the sender.',
          ),
          (
            id: 'b',
            label: '“Use our secure sign-in button to see your reward.”',
            feedback:
                'The word “secure” is a promise. The sender still chooses '
                'where that button goes. Try the other message.',
          ),
        ],
      ),
    ],
    hints: {
      'button':
          'Designs can be copied. Choose a route the sender cannot control.',
      'reply':
          'Someone who sent a fake button could tell you it’s real. Check '
          'through a separate route.',
    },
    review: CaseStep(
      sender: 'Ticket desk',
      message:
          'Your concert seats changed. Use this link to sign in and confirm.',
      question: 'Where would you check your seats?',
      correct: 'c',
      choices: [
        (
          id: 'a',
          label: 'The link in this notice',
          feedback:
              'The sender chose that destination. How else can you reach your '
              'tickets?',
        ),
        (
          id: 'b',
          label: 'A new link from the same sender',
          feedback:
              'The sender controls that link too. Which route do you already '
              'have?',
        ),
        (
          id: 'c',
          label: 'My original ticket app',
          feedback:
              'Exactly. The app you already use gives you a separate way to '
              'check the change.',
        ),
      ],
    ),
  ),
  'social_engineering_basics': CasePlan(
    name: 'Under pressure',
    skill: 'You separated urgency from evidence.',
    takeaway:
        'A deadline can be real. Pause and verify the request with someone '
        'you can reach independently.',
    practice: [
      CaseStep(
        sender: 'School support',
        question: 'Tap the words that try to rush you.',
        teach: 'Social engineering uses emotions like fear or excitement to influence what you do.',
        correct: 'b',
        choices: [
          (
            id: 'a',
            label: 'Your school account closes',
            feedback: 'That’s the threat. Which words put you on a clock?',
          ),
          (
            id: 'b',
            label: 'in 10 minutes.',
            feedback:
                'You found the pressure. A short deadline can make you feel '
                'there’s no time to check.',
          ),
          (
            id: 'c',
            label: 'Reply with your password to keep it open.',
            feedback:
                'That’s the risky request. Which words tell you how little '
                'time you have?',
          ),
        ],
      ),
      CaseStep(
        sender: 'School support',
        message:
            'Your school account needs an update. Reply with your password to '
            'keep it open.',
        question: 'Is it safe to reply now that the deadline is gone?',
        correct: 'a',
        choices: [
          (
            id: 'a',
            label: 'No. It still asks for your password.',
            feedback:
                'Exactly. The sender could still use your password to sign '
                'in. Check with your school through a contact you trust.',
          ),
          (
            id: 'b',
            label: 'Yes. There’s no pressure to act quickly.',
            feedback:
                'You have more time now. What would you be sharing if you '
                'followed the instructions?',
          ),
          (
            id: 'c',
            label: 'Yes. It says it’s from school support.',
            feedback:
                'Anyone can use that display name. Look at what the sender '
                'wants you to send back.',
          ),
        ],
      ),
      CaseStep(
        sender: 'Library reminders',
        message:
            'Your book is due tomorrow. Check your loans in the library app.',
        question: 'Does the deadline prove it’s a scam?',
        compare: true,
        correct: 'b',
        choices: [
          (
            id: 'a',
            label: 'Yes. Any deadline means trouble.',
            feedback:
                'A real book can be due tomorrow. How could you check the '
                'claim?',
          ),
          (
            id: 'b',
            label: 'No. I can check my library app myself.',
            feedback:
                'Exactly. A deadline is a reason to pause. A separate check '
                'helps you decide.',
          ),
        ],
      ),
    ],
    hints: {
      'buy':
          'The deadline is pushing you to act. How can you first check who '
          'sent it?',
      'reply':
          'A reply goes to the same sender. Who could you reach '
          'independently?',
    },
    review: CaseStep(
      sender: 'Team captain',
      message:
          'I lost my phone. Send money to this new number before practice '
          'starts.',
      question: 'How can you verify the request?',
      correct: 'a',
      choices: [
        (
          id: 'a',
          label: 'Call a teammate using a saved number',
          feedback:
              'That gives you a separate way to reach the captain and check '
              'the story.',
        ),
        (
          id: 'b',
          label: 'Ask this new number if it’s really the captain',
          feedback:
              'Anyone using that number can say yes. Find a contact you '
              'already know.',
        ),
      ],
    ),
  ),
};
