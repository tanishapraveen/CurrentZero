import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';

/// Extra practice after a missed check. It never replaces the recorded answer,
/// earns points, blocks completion, or sends another progress event.
typedef LessonFollowUp = ({
  String question,
  List<String> options,
  int correct,
  String explanation,
});

const lessonFollowUps = <String, LessonFollowUp>{
  'phishing_basics': (
    question:
        'A music-service text says your payment failed. Where would you check?',
    options: [
      'The app you normally use',
      'The support number in the text',
      'A reply to the sender',
    ],
    correct: 0,
    explanation:
        'Your usual app lets you check the account without trusting the text. Its reply address and support number may both reach the same sender.',
  ),
  'social_engineering_basics': (
    question:
        'A caller claims to be your manager and says a payment must stay secret. What would help you check?',
    options: [
      'Ask the caller to repeat their job title',
      'Call your manager on their saved number',
      'Ask the caller to send the request in writing',
    ],
    correct: 1,
    explanation:
        'Use contact details you already had. A claimed title or a second message from the same person does not verify them.',
  ),
  'risk_vs_confidence': (
    question:
        'A blurry picture seems to ask for a password, but much of it cannot be read. Which description fits?',
    options: [
      'Low risk because little is readable',
      'High confidence because passwords matter',
      'Possible serious harm, with limited evidence',
    ],
    correct: 2,
    explanation:
        'Sharing a password could cause harm. The blur limits what can be concluded; it does not make the request harmless or certain.',
  ),
  'safe_verification': (
    question:
        'An unexpected bank email includes a phone number. Which call gives you a separate check?',
    options: [
      'The number in the email',
      'The number on your bank card',
      'A number sent after you reply',
    ],
    correct: 1,
    explanation:
        'The card number comes from a source you already have. Both numbers supplied through the email could lead back to its sender.',
  ),
  'password_account_security': (
    question:
        'Your shop password was leaked. You used it for email too. Which plan avoids repeating that problem?',
    options: [
      'Choose a different password for each account',
      'Use one longer password for both',
      'Change only the shop password',
    ],
    correct: 0,
    explanation:
        'Different passwords stop one leak from supplying the key to another account. A longer shared password still creates that connection.',
  ),
  'mfa_basics': (
    question:
        'A caller asks you to approve a sign-in to cancel a suspicious payment. You did not start a sign-in. What now?',
    options: [
      'Approve because it is a cancellation',
      'Ask the caller which approval to choose',
      'Deny it and contact the bank yourself',
    ],
    correct: 2,
    explanation:
        'The approval can let someone sign in, whatever the caller calls it. Deny it and use the bank app or a known number to check.',
  ),
  'personal_information_safety': (
    question:
        'A giveaway form asks for a photo of your ID. What should happen before you share it?',
    options: [
      'Check that the form has a familiar logo',
      'Check with the organizer why it needs the ID',
      'Send a lower-quality photo first',
    ],
    correct: 1,
    explanation:
        'Check through contact details you already trust and ask why the ID is needed. A copied logo or blurry photo does not protect the information you send.',
  ),
  'suspicious_urls': (
    question:
        'Your library uses example.org. Does library.example.org.notice.invalid belong to that same website?',
    options: [
      'Yes, because example.org appears in it',
      'Yes, because library comes first',
      'No, the main website name is notice.invalid',
    ],
    correct: 2,
    explanation:
        'The familiar words sit before notice.invalid. That is a different main website name from example.org.',
  ),
  'lookalike_domains': (
    question:
        'You normally use example.org. Which address puts that familiar name inside a different website name?',
    options: [
      'example.org.notice.invalid',
      'accounts.example.org',
      'help.example.org',
    ],
    correct: 0,
    explanation:
        'The first address belongs to notice.invalid. The other two have example.org as their main website name. That comparison does not guarantee the contents of a page.',
  ),
  'urgency_and_pressure': (
    question:
        'A refund message gives you ten minutes to enter your card details. What does the timer establish?',
    options: [
      'The refund is about to disappear',
      'The wording pushes you to rush',
      'The sender has control of your card',
    ],
    correct: 1,
    explanation:
        'The timer is a pressure tactic, not proof of a real deadline or the sender’s access. Check the refund through the service you already use.',
  ),
  'credential_requests': (
    question:
        'Someone claiming to be support asks for only one temporary sign-in code. Does that make sharing it okay?',
    options: [
      'Yes, if they do not ask for the password',
      'Yes, if it will expire soon',
      'No, it may let them sign in before it expires',
    ],
    correct: 2,
    explanation:
        'A temporary code can be enough to unlock an account. Neither its short life nor the absence of a password request makes it okay to share.',
  ),
  'payment_scams': (
    question:
        'An invoice has the usual logo but a new bank account. Which check is strongest?',
    options: [
      'Call the supplier using your existing records',
      'Reply to the invoice email',
      'Compare the logo with an old invoice',
    ],
    correct: 0,
    explanation:
        'A known contact can confirm a payment change separately. A copied invoice or a reply from a compromised email account cannot do that.',
  ),
  'delivery_scams': (
    question:
        'You are expecting a parcel when a text asks for a small fee. What should you compare the request with?',
    options: [
      'The delivery logo in the text',
      'Your original order in the carrier’s known app',
      'The tracking number repeated in a reply',
    ],
    correct: 1,
    explanation:
        'Expecting a parcel does not prove who sent a text. Check the order through the app you know; logos and numbers can be copied.',
  ),
  'qr_phishing': (
    question:
        'A parking QR code opens an HTTPS page asking for card details. What still needs checking?',
    options: [
      'Whether the page belongs to the parking operator',
      'Whether the page has the parking operator’s logo',
      'Whether the request mentions the correct parking area',
    ],
    correct: 0,
    explanation:
        'A logo and a parking-area name can be copied. Compare with the operator’s known app or original meter instructions; HTTPS does not identify the operator.',
  ),
  'message_impersonation': (
    question:
        'A friend’s new account asks for money and uses their usual photo. What would you do first?',
    options: [
      'Ask the new account to send the photo again',
      'Ask the new account for the name of a mutual friend',
      'Contact your friend using the number you already had',
    ],
    correct: 2,
    explanation:
        'A saved contact lets you check away from the new account. Photos and friends’ names may be visible to someone else too.',
  ),
  'screenshot_scams': (
    question:
        'A buyer sends a picture saying “payment complete.” Where can you check whether you received the money?',
    options: [
      'The date printed in the picture',
      'Your own payment account',
      'A second picture from the buyer',
    ],
    correct: 1,
    explanation:
        'Your own account shows whether the money arrived. A date or another picture could still show an edited, old or unrelated payment.',
  ),
  'domain_structure': (
    question: 'In news.accounts.example.net, which is the main website name?',
    options: ['example.net', 'news.accounts', 'net'],
    correct: 0,
    explanation:
        'example.net is the main website name here. news.accounts names sections before it; net alone is only the ending.',
  ),
  'url_encoding': (
    question:
        'A link has summer%20photos in its path. What does that part mean?',
    options: [
      'The words summer and photos with 20 between them',
      'An instruction to hide the word photos',
      'The words summer photos, with a coded space',
    ],
    correct: 2,
    explanation:
        '%20 stands for a space. That explains this part of the link, but you still need to check the website name and the request.',
  ),
  'homoglyphs_idn': (
    question:
        'A website name looks right, but you are unsure about one letter. What avoids guessing?',
    options: [
      'Rely on how the logo looks',
      'Use the address or app you already know',
      'Ask the message sender to confirm the spelling',
    ],
    correct: 1,
    explanation:
        'Use the name you already trust. A logo can be copied, while legitimate websites can use many writing systems.',
  ),
  'redirect_concepts': (
    question:
        'A familiar short-link service appears in a message. What can you tell from that name alone?',
    options: [
      'The final website has been approved',
      'The final website belongs to the sender',
      'The final website is still hidden',
    ],
    correct: 2,
    explanation:
        'The short-link name does not show the final website or who controls it. The same service can be used for ordinary links and scams.',
  ),
  'supply_chain_risk': (
    question:
        'A company has checked an update’s source. Why try it on a few devices before all devices?',
    options: [
      'To limit disruption if a problem appears',
      'To confirm who sent the download link',
      'To check whether staff recognize the update’s logo',
    ],
    correct: 0,
    explanation:
        'A small trial limits how many devices are affected at first. It adds protection; it does not replace checking the source or guarantee every later result.',
  ),
  'malware_vs_phishing': (
    question:
        'A fake support message persuades someone to install a harmful program. How do the two parts fit?',
    options: [
      'The whole event is malware, with no phishing involved',
      'The message tricks the person; the program harms the device',
      'The message is malware; the installed program is phishing',
    ],
    correct: 1,
    explanation:
        'The deceptive message is the phishing part. The harmful program is the malware part. They can work together but are not the same thing.',
  ),
  'network_security': (
    question:
        'Visitors need Wi-Fi. Which plan best limits their access to devices holding work records?',
    options: [
      'Give everyone a stronger password for the same network',
      'Update the router but keep visitors on the same network',
      'Use a separate guest network without access to work devices',
    ],
    correct: 2,
    explanation:
        'Separation limits access and possible spread. Strong passwords and router updates help too, but do not separate visitors from work devices.',
  ),
  'incident_response_basics': (
    question:
        'You typed a password into a page you now distrust, but did not download a file. What addresses that mistake?',
    options: [
      'Change the password through the real service and sign out other sessions',
      'Delete the browser history and wait',
      'Return to the suspicious page to remove the password',
    ],
    correct: 0,
    explanation:
        'Use the real service to replace the exposed password and end other sessions. Browser history cannot undo sharing it, and returning to the suspicious page adds no protection.',
  ),
};

class LessonFollowUpPractice extends StatefulWidget {
  const LessonFollowUpPractice({required this.lessonId, super.key});
  final String lessonId;

  @override
  State<LessonFollowUpPractice> createState() => _LessonFollowUpPracticeState();
}

class _LessonFollowUpPracticeState extends State<LessonFollowUpPractice> {
  bool _open = false;
  int? _answer;

  @override
  Widget build(BuildContext context) {
    final practice = lessonFollowUps[widget.lessonId];
    if (practice == null) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const SizedBox(height: 12),
        OutlinedButton.icon(
          key: const Key('lesson-follow-up-open'),
          onPressed: () => setState(() => _open = !_open),
          icon: const Icon(Icons.psychology_outlined),
          label: Text(
            _open ? 'Hide extra practice' : 'Try a different example',
          ),
        ),
        if (_open) ...[
          const SizedBox(height: 12),
          Text(practice.question, style: const TextStyle(fontSize: 18)),
          const SizedBox(height: 8),
          for (var i = 0; i < practice.options.length; i++)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: OutlinedButton(
                key: Key('lesson-follow-up-choice-$i'),
                onPressed: _answer != null
                    ? null
                    : () => setState(() => _answer = i),
                child: Text(practice.options[i]),
              ),
            ),
          if (_answer != null)
            Semantics(
              liveRegion: true,
              child: Text(
                '${_answer == practice.correct ? 'That’s it.' : 'Here’s the difference.'} ${practice.explanation}',
                key: const Key('lesson-follow-up-feedback'),
                style: const TextStyle(
                  color: AppColors.textPrimary,
                  height: 1.5,
                ),
              ),
            ),
        ],
      ],
    );
  }
}
