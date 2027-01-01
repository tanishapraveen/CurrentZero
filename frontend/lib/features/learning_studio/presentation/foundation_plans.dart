part of 'case_plans.dart';

// Practice only. The scored question and its option IDs belong to the catalog.
const _foundations = <String, CasePlan>{
  'risk_vs_confidence': CasePlan(
    name: 'Risk and confidence',
    skill: 'You weighed two kinds of evidence.',
    takeaway: 'A serious risk can come with very little evidence. You can pause a risky action even while you’re unsure.',
    practice: [
      CaseStep.lab(Lab.reveal, 'What do the two readings mean?',
        'A message asks you to send money. Open both cards to see why Byte checks two things.',
        'Risk describes the possible harm. Confidence describes how much evidence supports your judgment.'),
      CaseStep.lab(Lab.evidence, 'What changes when you check?',
        'A new number claims to be Sam. Call Sam’s saved number in this simulation and watch both readings.',
        'You have stronger evidence of impersonation. Sending the money was already risky before you called.'),
      CaseStep.lab(Lab.meters, 'Set both readings.',
        'A cropped screenshot asks for a bank password. You can’t see the original message or who sent it.',
        'Sharing the password could cause real harm. The screenshot gives you little evidence about who sent it.'),
    ],
    hints: {
      'safe': 'Missing details make it harder to judge the sender. Think about what you could lose.',
      'proof': 'A working code tells you it can be read. Who put it there?',
    },
    review: CaseStep(
      sender: 'Class fundraiser',
      message: 'A cropped photo asks you to pay a deposit. The organizer’s name is missing.',
      question: 'What can you conclude from the photo?',
      correct: 'risk',
      choices: [
        (id:'proof', label:'It must be fake because the name is missing.',
          feedback:'The name might be outside the crop. What can you say without guessing?'),
        (id:'risk', label:'I could lose money, and I have little evidence about the sender.',
          feedback:'Exactly. You can hold off on paying while you check with the organizer.'),
      ],
    ),
  ),
  'safe_verification': CasePlan(
    name: 'Safe verification',
    skill: 'You found a separate way to check.',
    takeaway: 'Use an app, bookmark or phone number you already trust to verify an unexpected request.',
    practice: [
      CaseStep.lab(Lab.delivery, 'Find your real delivery status.',
        'The sender controls the link in this text. Find another route on the practice phone.',
        'The order history showed no fee. You checked the claim without relying on the text.'),
      CaseStep.lab(Lab.sources, 'Match each claim to a trusted source.',
        'Select a message, then the place you would check it. These sources were saved before the messages arrived.',
        'A route you chose earlier lets you verify a claim even if the sender is lying.'),
      CaseStep(
        sender:'Riley · New number',
        message:'My phone broke. Can you cover my team dues today?',
        question:'How would you reach Riley?',
        correct:'saved',
        choices:[
          (id:'reply',label:'Ask for a photo in this chat',
            feedback:'The sender replies with a team photo. Anyone on the team could have shared it. Try a separate route.'),
          (id:'saved',label:'Call the number already in my contacts',
            feedback:'Riley answers and says the phone is fine. Now you can warn the team about the new number.'),
          (id:'new',label:'Call the new number',
            feedback:'The same person answers. A phone call only helps if you trust how you found the number.'),
        ],
      ),
    ],
    hints: {
      'message': 'The sender chose where that button leads. How do you usually open the service?',
      'reply': 'A reply sends your card details to an unverified sender. Check through a route you already use.',
    },
    review: CaseStep(
      sender:'Account notice',message:'We froze your account. Call the number below for help.',
      question:'Where can you find an independent contact?',
      correct:'app', choices:[
        (id:'app',label:'The support menu in my usual app',feedback:'That contact came from a separate source.'),
        (id:'notice',label:'The phone number in the notice',feedback:'The sender chose that number. Try a source you already used.'),
      ],
    ),
  ),
  'password_account_security': CasePlan(
    name:'Password and account security',
    skill:'You broke the chain of password reuse.',
    takeaway:'Give every account a long, random, unique password. A password manager can generate and store them.',
    practice:[
      CaseStep.lab(Lab.vault, 'How far can one leaked key reach?',
        'Three fictional accounts share one password. Test the key, then replace each copy with a different one.',
        'The old key opens none of these accounts now. A future leak of one new password would affect only its own account.'),
      CaseStep.lab(Lab.recovery, 'Put the recovery steps in order.',
        'Your game and email shared a leaked password. Email controls your game resets. Secure it first, then the game, then check recent activity.',
        'Protecting email first keeps someone else from using it to reset your other accounts.'),
      CaseStep(
        sender:'New account', message:'Your password manager offers to create a long, random password just for this account.',
        question:'Which setup limits the damage of a leak?',
        correct:'unique',choices:[
          (id:'same',label:'Use my email password with one extra digit',feedback:'A small change keeps most of a known password. Start fresh.'),
          (id:'unique',label:'Generate and save a unique password',feedback:'Good. This account gets a key of its own.'),
        ],
      ),
    ],
    hints:{
      'wait':'A leaked copy can still work on your email. Which account can reset the others?',
      'small':'The next leak could expose all of them again. Give each account a different password.',
    },
    review:CaseStep(
      sender:'Music and photos', message:'Both services used the same password. The music service reports a leak.',
      question:'How do you protect both accounts?',
      correct:'both',choices:[
        (id:'one',label:'Only change the music password',feedback:'The exposed password would still unlock your photos.'),
        (id:'both',label:'Give each service a different new password',feedback:'Exactly. Neither service accepts the old key now.'),
      ],
    ),
  ),
  'mfa_basics': CasePlan(
    name:'MFA basics',
    skill:'You kept control of your sign-in.',
    takeaway:'Approve only a sign-in you started and recognize. Keep verification codes private and check unexpected activity through your usual account settings.',
    practice:[
      CaseStep.lab(Lab.factors,'Match each sign-in factor.',
        'Multifactor authentication (MFA) combines different kinds of proof. Pick an example, then its category.',
        'A password and a physical security key combine two types of proof. Two passwords would still be just one type.'),
      CaseStep.lab(Lab.prompts,'Handle two sign-in requests.',
        'Use the practice phone. Compare each request with what you were doing before deciding.',
        'You approved the sign-in you started and denied the unexpected one. Check the account in the official app and change an exposed password.'),
      CaseStep(
        sender:'Support chat',message:'We can stop those login alerts. Just read us the code that arrived.',
        question:'What do you do with the code?',
        correct:'private',choices:[
          (id:'share',label:'Send it before it expires',feedback:'The sender may be trying to finish a login. A short expiry still leaves time to use the code.'),
          (id:'private',label:'Keep it private and open account settings myself',feedback:'Exactly. A sign-in code can authorize access to your account.'),
        ],
      ),
    ],
    hints:{
      'approve':'One approval could let an unknown person in. Did you start this login?',
      'code':'Someone behind the requests could be messaging you. Use the app you already trust.',
    },
    review:CaseStep(
      sender:'Login request',message:'You are reading a book. A prompt asks you to approve a new tablet.',
      question:'What should you do first?',
      correct:'deny',choices:[
        (id:'deny',label:'Deny the unexpected sign-in',feedback:'Right. Follow up by reviewing security in the official app.'),
        (id:'allow',label:'Approve it to dismiss the prompt',feedback:'Dismissing and approving have different effects. Approval grants access.'),
      ],
    ),
  ),
  'personal_information_safety': CasePlan(
    name:'Personal information safety',
    skill:'You shared only what was needed.',
    takeaway:'Small details can fit together. Check who is asking, why they need the information and who will see it.',
    practice:[
      CaseStep.lab(Lab.profile,'Make this public post safer.',
        'Keep the art update. Hide the two details that tell strangers exactly where and when to find Jo.',
        'A predictable time and a precise location can reveal a routine. The art update still works without them.'),
      CaseStep.lab(Lab.club,'Investigate the new club form.',
        'A group chat links to a registration form. Inspect what it asks for and verify it with the organizer before sharing anything.',
        'The organizer confirmed that the form was a copy. You reported it without sending personal details.'),
      CaseStep(
        sender:'Art club · Confirmed organizer',
        message:'We only need a display name for the gallery. You may also add your birthday and phone number.',
        question:'What belongs in the public gallery?',
        correct:'name',choices:[
          (id:'all',label:'Every optional field',feedback:'Real organizers can still ask for more than you need to publish.'),
          (id:'name',label:'Just the display name',feedback:'Perfect. Even a legitimate form can include optional details that are better kept private.'),
        ],
      ),
    ],
    hints:{
      'form':'Someone could copy a club name. Check the request through a known contact.',
      'partial':'Even part of an ID can help identify you. Verify the purpose before sharing it.',
    },
    review:CaseStep(
      sender:'Volunteer roster',message:'A shared spreadsheet asks for everyone’s home address.',
      question:'What is the safest first move?',
      correct:'ask',choices:[
        (id:'enter',label:'Add my address because others did',feedback:'Other entries tell you little about who can view the sheet.'),
        (id:'ask',label:'Ask the organizer privately why it’s needed',feedback:'Good. Check the purpose and audience before sharing.'),
      ],
    ),
  ),
};
