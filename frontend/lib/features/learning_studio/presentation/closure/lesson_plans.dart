/// Authored teaching presentations. Catalog IDs and scored questions stay in
/// the governed catalog; these are local, unscored teaching interactions.
enum LessonPanel { story, idea, workshop, contrast }

class LessonChapter {
  const LessonChapter(this.kind, this.title, this.paragraphs);
  final LessonPanel kind;
  final String title;
  final List<String> paragraphs;
}

class ClosureLessonPlan {
  const ClosureLessonPlan({
    required this.id,
    required this.invitation,
    required this.chapters,
    required this.habit,
    required this.checkWords,
  });
  final String id;
  final String invitation;
  final List<LessonChapter> chapters;
  final String habit;
  final String checkWords;
}

const closureLessonPlans = <String, ClosureLessonPlan>{
  'phishing_basics': ClosureLessonPlan(
    id: 'phishing_basics',
    invitation: 'A prize arrives. But who is really asking?',
    chapters: [
      LessonChapter(LessonPanel.story, 'Maya gets a surprise', [
        'Maya is drawing on her tablet. A message says she won a game prize. It asks her to use a button and type her password.',
        'If Maya gives away her password, someone else may be able to sign in and see her drawings or change her account.',
      ]),
      LessonChapter(LessonPanel.idea, 'A trick with a believable story', [
        'Phishing means using a message or website to trick someone into giving away information, money, or access. It sounds like “fishing”: the story is the bait that catches your attention.',
        'The bait might be a prize, a problem, or a request from someone you know. A message can look neat and still be a trick. Spelling mistakes are not required.',
        'A link or button can choose which website opens. That is why “sign in here” deserves a pause. The person sending the message may be choosing a pretend sign-in page.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Unpack the prize', [
        'Tap the prize, the request, and the password clue to see how the trick works.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Not every surprise is a trick', [
        '“Your drawing is ready to print” could be an ordinary notice. A surprise alone does not prove phishing. What matters is what the message asks you to trust or give away.',
        'Even a believable warning should be checked another way. Maya can close the message and open the game app she already knows to check her account.',
      ]),
    ],
    habit:
        'Pause before a message asks you to give something away. Open the real app yourself to check the request.',
    checkWords:
        'A prize or warning can draw you in. Before signing in, open the app yourself or use a website address you saved earlier.',
  ),
  'risk_vs_confidence': ClosureLessonPlan(
    id: 'risk_vs_confidence',
    invitation: 'Two questions. Two different answers.',
    chapters: [
      LessonChapter(LessonPanel.idea, 'Could it hurt? How much do we know?', [
        'Risk asks, “How much could this put me in danger?” A request for your password could put an account at risk.',
        'Confidence asks, “How well do the clues support this result?” Clues are things we can actually see or check. A blurry picture gives us fewer clues than a clear one.',
        'High confidence does not mean safe. It means the result has stronger support. Low confidence does not mean low risk. It means there is more we do not know.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Open the curtains on the clues', [
        'This pretend poster asks someone to send money. Reveal more of it. Watch the two explanation cards: learning more about the poster does not make sending money automatically safer.',
      ]),
      LessonChapter(LessonPanel.contrast, 'The missing piece is not good news', [
        'Imagine you cannot see the bottom of the poster. That does not mean there is no payment request. It means you have not seen it.',
        'A Low Risk result means the checks found fewer warning signs. It does not promise nothing can go wrong. Some checks may be unavailable, which means they could not be done.',
        'More readable clues can raise confidence without lowering risk.',
      ]),
      LessonChapter(
        LessonPanel.story,
        'What would Maya do with an unsure result?',
        [
          'Maya does not turn “I don’t know” into “it must be okay.” She waits before paying and asks the real organizer using contact details she already knew.',
          'When there is less evidence, it is reasonable to check another way. You do not have to solve the mystery yourself.',
        ],
      ),
    ],
    habit:
        'Read both risk and confidence. Missing information means “we do not know,” not “go ahead.”',
    checkWords:
        'A QR code is a square picture a camera can read to open information or a link. A sender is the person or account a message appears to come from.',
  ),
  'safe_verification': ClosureLessonPlan(
    id: 'safe_verification',
    invitation: 'Find your own way to the real club.',
    chapters: [
      LessonChapter(LessonPanel.story, 'The art club needs a payment?', [
        'Maya gets a message: “Art club payment failed. Use this button.” She does attend art club, so the story sounds possible.',
        'Verification means checking whether something is true. Maya can open her school’s app to check the payment, instead of trusting the message’s button.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Choose who sets the route', [
        'Compare the message’s button with the school app Maya already uses. Which one lets her check without trusting the message first?',
      ]),
      LessonChapter(LessonPanel.idea, 'Why replying is not a second check', [
        'If a stranger sends a pretend message, they can also reply, “Yes, that was me!” Replying to that same message does not prove who they are.',
        'Use the contact you already saved or the app you already use. You can also ask the person in a separate conversation. Do not copy a new phone number from the suspicious message.',
      ]),
      LessonChapter(
        LessonPanel.contrast,
        'What if you do not have a saved route?',
        [
          'Look for contact details on a bill, card, or document you already know is real. If you are unsure, ask someone you trust to help find the organization’s real contact information.',
          'A search result can also be an advertisement or a lookalike. Being the first result does not prove it is the right place.',
        ],
      ),
    ],
    habit:
        'Close the message. Start from an app, saved address, or trusted person you already know.',
    checkWords:
        'To check a message, start somewhere else: a saved website address, the real app, or a phone number you already know.',
  ),
  'password_account_security': ClosureLessonPlan(
    id: 'password_account_security',
    invitation: 'One copied key. How many doors open?',
    chapters: [
      LessonChapter(LessonPanel.idea, 'Your account has a door', [
        'A password works like a key to your account. Someone with a copy may be able to sign in as you.',
        'If you use the same password for your game, email, and photo app, you have given all three doors the same key.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Try the copied key', [
        'One game password was stolen. Try it on the other accounts, then give each account a different password and try again.',
      ]),
      LessonChapter(
        LessonPanel.contrast,
        'Different is better than almost different',
        [
          'Changing “rabbit1” to “rabbit2” makes a very guessable pattern. A separate, long password for each account makes one stolen password less useful elsewhere.',
          'A password manager is an app that makes and keeps different passwords for you. It helps you avoid remembering every password. Never put a real password into a lesson or send it in a chat.',
        ],
      ),
      LessonChapter(
        LessonPanel.story,
        'A leak is a reason to act, not to panic',
        [
          'A breach means someone got access to information they should not have. If a service reports a password leak, open the real service yourself to replace that password.',
        ],
      ),
      LessonChapter(
        LessonPanel.idea,
        'Protect the account that helps other accounts',
        [
          'Protect your email especially carefully: password-reset messages for other accounts may arrive there. Replace reused passwords and turn on a second sign-in check when available.',
          'Different passwords help limit damage. They do not stop every kind of trick, so safe verification still matters.',
        ],
      ),
    ],
    habit:
        'Use a different long password for each account. A password manager can help you keep track of them.',
    checkWords:
        'A stolen password should not unlock your other accounts. Use a different long password for each one.',
  ),
  'personal_information_safety': ClosureLessonPlan(
    id: 'personal_information_safety',
    invitation: 'Pack a form with only what it needs.',
    chapters: [
      LessonChapter(LessonPanel.story, 'Joining the drawing club', [
        'Maya wants to join a school drawing club. A form asks for her first name and favorite activity. Then it asks where she lives and when she is home alone.',
        'Personal information tells someone about you: your name, home address, school, location, or account details. Some details can help a stranger find you or pretend to be you.',
      ]),
      LessonChapter(LessonPanel.idea, 'Who needs to know?', [
        'A real club might need some information, but it does not need every detail. Before sharing, ask: Who is asking? Why do they need it? Is this the real form?',
        'A familiar club name does not prove the form is real. Check with the real organizer before filling it in.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Pack the club bag', [
        'The teacher has checked who runs this form. Choose which details the drawing club actually needs.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Private does not mean never tell anyone', [
        'An emergency contact form from an organization you know may need your home address. That is different from an unexpected game message asking for it.',
        'A government ID number is an official number used to identify a person. It is much more sensitive than a favorite color. Even sharing part of it deserves a careful check.',
        'If you already shared private information, ask the real service’s support team how to protect your account. Someone you trust can help if you are unsure where to start.',
      ]),
    ],
    habit: 'Check who is asking and why. Share only what is needed.',
    checkWords:
        'Even a real organization should ask only for the details it needs. An unexpected request for private information deserves a check.',
  ),
  'lookalike_domains': ClosureLessonPlan(
    id: 'lookalike_domains',
    invitation: 'The sign says library. Does the address?',
    chapters: [
      LessonChapter(LessonPanel.idea, 'A website has a name', [
        'A browser is the app you use to view websites. A URL is the full address shown in its address bar. Part of that address names the website the browser will contact.',
        'A domain is a website name, such as example.org. The registered domain is the main name someone registered. Other words can be added before it, or after a slash. Those extra words do not change the main name.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Look behind the signboard', [
        'The library uses example.org. Tap each signboard and compare the website name underneath.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Familiar words can be a costume', [
        'In library.example.org, the main name is example.org. In library.example.org.check-now.invalid, the main name is check-now.invalid. “library.example.org” is only extra wording before it.',
        'A word after a slash can also be a costume: check-now.invalid/library still uses check-now.invalid.',
        'Do not use “always keep the last two pieces” as a rule for every address. Some endings have more than one piece, such as co.uk. Ask for help when you cannot identify the main name.',
      ]),
      LessonChapter(LessonPanel.story, 'Maya chooses a known entrance', [
        'Spotting a mismatch is a reason to pause. Even a correct-looking name does not promise a page is harmless.',
        'Maya closes the message and opens the library address her teacher already saved. She does not have to guess which unfamiliar page is real.',
      ]),
    ],
    habit:
        'Read the main website name, not just a familiar word. Use a saved route when unsure.',
    checkWords:
        'The next address is also made up. Its registered domain, or main website name, is verify-access.invalid. Words before it do not turn it into the library.',
  ),
  'urgency_and_pressure': ClosureLessonPlan(
    id: 'urgency_and_pressure',
    invitation: 'A ticking clock does not get to choose for you.',
    chapters: [
      LessonChapter(LessonPanel.story, 'Five minutes to save a game?', [
        'A message tells Maya: “Your game account will close in five minutes. Fix it now!” She worries about losing her progress.',
        'Urgency means something feels as if it must happen right away. Pressure is the push to do what someone wants. An attacker may create both so you act before checking.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Take the clock’s power away', [
        'Press “Take a breath” to stop the clock. What does Maya still need to check before she acts?',
      ]),
      LessonChapter(LessonPanel.contrast, 'Real deadlines exist too', [
        '“The school play starts at 6” is a deadline, but it does not ask for a secret or a payment through a strange link. Urgent words alone do not prove a scam.',
        'The useful question is: Does this deadline push me to give away something or skip a check? A real problem can still be checked in the app or with the organization using a number you already know.',
      ]),
      LessonChapter(LessonPanel.idea, 'Replace the rush with a small plan', [
        'Pause. Leave the message. Open the app you already use. If you are unsure, ask someone you trust to help check. You can decide after checking.',
        'The same trick can target pay from work. A payroll portal is a website for checking your pay. If a message says your pay is at risk, open your usual workplace site to check instead of using the message’s link.',
      ]),
    ],
    habit:
        'A message’s countdown is not your command. Pause and check through a known route.',
    checkWords:
        'A deposit is money put into a bank account. Bank details are private information about that account.',
  ),
  'credential_requests': ClosureLessonPlan(
    id: 'credential_requests',
    invitation: 'A little code can open a big door.',
    chapters: [
      LessonChapter(LessonPanel.idea, 'What is a credential?', [
        'A credential helps you sign in. Passwords and sign-in codes are credentials: someone who gets yours may be able to use your account.',
        'A one-time code is a short code that usually works only once or for a little while. It is still a secret. Someone can use it before it expires.',
      ]),
      LessonChapter(LessonPanel.story, '“Send me the code to help you”', [
        'Maya gets a code she did not ask for. Then someone writes, “I am support. Tell me the code.” Anyone can type that claim.',
        'The code might finish a sign-in someone else started. Giving it to them could help them enter Maya’s account.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Follow the pretend code', [
        'Compare entering a code in a sign-in Maya started with sending that code to someone in a chat. Who gets to use it?',
      ]),
      LessonChapter(
        LessonPanel.contrast,
        'Using a code is different from sharing it',
        [
          'It can be normal to enter a code in the real app during a sign-in you started. Sending the code to another person gives that person a chance to use it.',
          'If you did not start the sign-in, do not approve it or share the code. Open the real app yourself to check your account.',
          'A matching name and photo in a chat are not proof of identity. Names and pictures can be copied, and real accounts can be taken over.',
        ],
      ),
    ],
    habit:
        'Keep sign-in codes to yourself. Use them only for a sign-in you started in the real app.',
    checkWords:
        'A code can let someone sign in before it expires. Keep it to yourself, even when the request comes from a familiar name.',
  ),
  'payment_scams': ClosureLessonPlan(
    id: 'payment_scams',
    invitation: 'Where does the money go when a code is sent?',
    chapters: [
      LessonChapter(LessonPanel.story, 'A prize with a price tag', [
        'A message says Maya won headphones. To get them, it asks her to buy a gift card and send a picture of the code on the back.',
        'A payment scam is a trick to get someone’s money. A gift card holds money for spending at a shop. Its secret code can let someone spend that value.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Turn the card over', [
        'Turn the gift card over, then follow what happens when its code is shared. Who can spend the money now?',
      ]),
      LessonChapter(LessonPanel.contrast, 'A real gift is different', [
        'A family member giving you a gift card is ordinary. An unexpected person demanding its code to release a prize or fix a problem is a warning sign.',
        'A small payment can be bait for a larger loss or a request for private card details. Small does not mean harmless. Recovery may be difficult, so ask for help before paying.',
      ]),
      LessonChapter(LessonPanel.idea, 'Check a changed destination too', [
        'Another trick changes where money will be sent. A supplier is a person or business that provides things. An invoice is a bill asking to be paid.',
        'If a message changes the bank account on a bill, check with the business using contact details you already know. Replying to the same possibly fake email is not a separate check.',
      ]),
    ],
    habit:
        'Pause before sending money or gift-card codes. Check unexpected requests using contact details you already know.',
    checkWords:
        'A bank account holds money. Confirm means check that something is true. A known contact is one you trusted before the new request arrived.',
  ),
  'delivery_scams': ClosureLessonPlan(
    id: 'delivery_scams',
    invitation: 'One real parcel. One unrelated message.',
    chapters: [
      LessonChapter(LessonPanel.idea, 'What is a delivery scam?', [
        'A delivery brings something you ordered, such as a book, to you. A delivery scam uses a pretend parcel problem to ask for money or private information.',
        'A carrier is the company bringing the parcel. A scammer can put a carrier’s name in a message without working for that company.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Open Maya’s order desk', [
        'Maya really is waiting for a book. Compare the new text with the order shown in the shop app she already uses. Touch each desk item to understand what it can and cannot prove.',
      ]),
      LessonChapter(LessonPanel.story, 'Why the trick feels personal', [
        'Lots of people are waiting for something. A message sent to many people may arrive at just the right time for Maya. That coincidence can make it feel as if the sender knows her order.',
        'A small fee, missing address, or “last chance” notice can push someone to open the supplied link. That link could ask for card details or a password.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Printed does not mean checked', [
        'A door tag or poster can contain the same trick. A QR code is a square picture that can open a link when a camera reads it. Anyone can print one.',
        'Real delivery problems happen too. Check the original order in the real shop or carrier app. If someone else placed the order, check with them. Do not pay just because a text or printed tag says so.',
      ]),
    ],
    habit:
        'Check the order where it was placed. A real parcel does not prove a new message is real.',
    checkWords:
        'An unexpected fee is a payment you were not told to expect. Dispute means ask for a payment to be corrected afterward; getting money back is not guaranteed.',
  ),
  'message_impersonation': ClosureLessonPlan(
    id: 'message_impersonation',
    invitation: 'Same name. Same picture. Same person?',
    chapters: [
      LessonChapter(LessonPanel.story, 'Coach needs a favor', [
        'A new number sends Maya a message with her coach’s name and picture. It asks her to buy gift cards. A gift card contains money someone can spend at a shop.',
        'Impersonation means pretending to be someone else. The familiar name makes Maya trust a request she might question from a stranger.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Lift the name badges', [
        'These two message cards wear the same name. Open each badge to see why the name is not enough. Then use the contact Maya already saved.',
      ]),
      LessonChapter(LessonPanel.idea, 'The badge is a claim', [
        'A display name is the name a messaging app shows. A sender may choose it. A copied photo can make it feel familiar too.',
        'Even an old conversation is not perfect proof: someone might have taken over the real account. An unusual request for money or secrets deserves another check.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Ask the person, not the new number', [
        'If Maya replies “Are you really Coach?” to a stranger, the stranger can say yes. That tells her very little.',
        'Maya calls the number saved before this message arrived, or asks the coach in person. A real change of phone number is possible; it still needs checking.',
      ]),
    ],
    habit:
        'Treat the name as a claim. Check an unusual request through contact details you already had.',
    checkWords:
        'A copied name or photo is easy to fake. Check unusual requests using contact details you had before the message arrived.',
  ),
  'screenshot_scams': ClosureLessonPlan(
    id: 'screenshot_scams',
    invitation: 'A picture says “paid.” Did money arrive?',
    chapters: [
      LessonChapter(LessonPanel.idea, 'A screenshot is a picture', [
        'A screenshot is a picture of a screen at one moment. It is not the live app. It might be old, cropped, or changed with a picture editor.',
        'Cropping means cutting away part of a picture. The missing part could include the date, website name, or other clues.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Try the picture editor', [
        'Change the payment label, then check the account beside it. Editing the picture does not change the account balance.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Useful picture, limited proof', [
        'Screenshots can help show a support team what went wrong. They are not all fake. But a screenshot saying “paid” does not prove money reached an account.',
        'Open the payment app yourself to check whether money arrived. Do not rely on the picture the other person sent.',
      ]),
      LessonChapter(
        LessonPanel.story,
        'Read the image without making up the rest',
        [
          'Maya can say, “The picture shows a paid label.” She cannot know from that picture alone who owns the account or whether the money arrived.',
          'The app has the same limit when it analyzes an uploaded picture. It can examine visible clues; it cannot turn a picture into proof of a real payment.',
        ],
      ),
    ],
    habit:
        'Use a screenshot as a clue. Check an important claim in the real app or with a trusted person.',
    checkWords:
        'An invoice is a bill. A picture of a bill or receipt is not proof of payment; check the actual account.',
  ),
  'domain_structure': ClosureLessonPlan(
    id: 'domain_structure',
    invitation: 'See which part of a link chooses the website.',
    chapters: [
      LessonChapter(LessonPanel.idea, 'An address gives directions', [
        'A browser is an app that opens websites. A URL is a full web address. It tells the browser where to connect and which page to ask for.',
        'At a library, you choose the building before looking for a room or a shelf. A web address works in a similar order: website first, then the page inside it.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Explore the address building', [
        'A link points to a website, then a page inside it. Tap the parts to see how they fit together.',
      ]),
      LessonChapter(LessonPanel.contrast, 'A room name cannot move the building', [
        'In kids.example.org/books, example.org is the registered domain: the main website name someone registered. “kids” is a subdomain, an extra name before it. “/books” is the path, a location inside the site.',
        'A different site can also have a page called /books. A familiar page name does not prove who runs it.',
      ]),
      LessonChapter(LessonPanel.idea, 'One more name: host', [
        'The host is the whole website name the browser contacts: kids.example.org here. A host can include a subdomain. It is not the person running the website.',
        'Say it this way: “My browser contacts kids.example.org and asks for the books page.” The host chooses the website; the path chooses a location inside it.',
      ]),
      LessonChapter(LessonPanel.idea, 'Two important limits', [
        '“https” describes an encrypted connection: information is protected while traveling to that site. It does not prove the site is honest.',
        'Do not always count the last two pieces of a name. Some endings, such as co.uk, contain two pieces themselves. The main name depends on the ending. Use help or a trusted saved address when unsure.',
      ]),
    ],
    habit:
        'Find the website name before looking at page names. An encrypted connection is not a promise of honesty.',
    checkWords:
        'For alerts.accounts.example.org, example.org is the registered domain. “alerts.accounts” are subdomains before it; “org” is the ending.',
  ),
  'homoglyphs_idn': ClosureLessonPlan(
    id: 'homoglyphs_idn',
    invitation: 'Look closer: two letters can wear the same shape.',
    chapters: [
      LessonChapter(LessonPanel.story, 'The letter detective', [
        'Maya sees a website name that looks almost like one she knows. Some letters from different writing systems look very similar.',
        'A writing system is a set of letters or symbols used for a language. English uses Latin letters. Other languages use other letters. Computers can tell two characters apart even when our eyes find them similar.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Open the letter magnifier', [
        'Compare a Latin “a” and a Cyrillic “а”. Touch each letter to see its label. Then look at an ordinary international name. The purpose is careful checking, not guessing which languages are safe.',
      ]),
      LessonChapter(LessonPanel.idea, 'The long names for the idea', [
        'A homoglyph is a character that looks like another character. A domain is a website name. An internationalized domain name, or IDN, allows names written with characters used by different languages.',
        'International names help people use their own languages online. They are not automatically suspicious. A trick happens when similarity is used to pretend to be a different, trusted site.',
      ]),
      LessonChapter(
        LessonPanel.contrast,
        'You do not need to memorize every letter',
        [
          'Trying to spot every copied shape by eye is hard. Even a careful person can miss one. A name looking familiar is not enough proof.',
          'Use the real app or a website address saved earlier. If you do not know the address, check a document you trust or ask someone you trust to help. Avoid guessing from a logo or a single letter.',
        ],
      ),
    ],
    habit:
        'Use a known route when a name is hard to check. A different language is not a danger sign by itself.',
    checkWords:
        'A domain is a website name. International means involving different countries or languages. Harmful means able to cause damage.',
  ),
  'redirect_concepts': ClosureLessonPlan(
    id: 'redirect_concepts',
    invitation: 'One link. More than one stop.',
    chapters: [
      LessonChapter(LessonPanel.idea, 'A link can send you onward', [
        'A browser is the app that opens websites. A link is an address you can open. A redirect happens when one website tells the browser to go to another address.',
        'Think of a library sign saying “We moved next door.” Sometimes this is helpful. Sometimes a chain of signs makes it hard to know where you will end up.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Follow the link’s journey', [
        'Move one stop at a time. Then try the short link: can you tell where it ends from its first address?',
      ]),
      LessonChapter(LessonPanel.story, 'Why a short link hides part of the story', [
        'A short link replaces a longer address with a small one. It can be convenient in an ordinary message. It can also hide the final website name until it is followed.',
        'Seeing the short link alone does not tell you every later stop. The app does not visit suspicious destinations, so it may be unable to show the final destination.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Unknown is its own answer', [
        'A normal website move can use a redirect. A scam can use one too. “There is a redirect” does not decide the whole case.',
        'If a stop was not checked, say so. Do not label it safe or harmful without evidence. For an important request, open the known app or contact the organization using details you already trust.',
      ]),
    ],
    habit:
        'The first address may not be the last. Treat an unchecked final destination as unknown.',
    checkWords:
        'Destination means the place a link leads. Unavailable means a check could not be done. It is not a result about whether the destination is honest.',
  ),
  'network_security': ClosureLessonPlan(
    id: 'network_security',
    invitation: 'Build a guest room for devices.',
    chapters: [
      LessonChapter(LessonPanel.story, 'A visitor brings a tablet', [
        'A school has computers that hold student records, such as private contact details. A visitor brings a tablet and wants to use the internet.',
        'A network is a group of connected devices that can communicate. Wi-Fi is one way a device joins a network without a cable. Sharing a connection does not mean everyone should see every file.',
      ]),
      LessonChapter(LessonPanel.idea, 'Different rooms, different permissions', [
        'A permission says what a person or device may do. A guest usually needs internet access, not access to private school records.',
        'A separate guest network is like a visitor room with a door between it and the records room. It can limit how far a problem spreads. The people responsible for the network set these rules.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Move the visitor’s device', [
        'Move the visitor’s tablet from the shared network to the guest network. Watch whether it can still reach the school records.',
      ]),
      LessonChapter(
        LessonPanel.contrast,
        'A helpful boundary is not a magic shield',
        [
          'An infected device has unwanted harmful software on it. A boundary can reduce its paths to other devices, but separate networks do not stop every problem.',
          'Updates, careful settings, and safe behavior still matter. Only change network settings if you have permission. At school or work, ask the technology team which Wi-Fi to use and report anything unusual.',
        ],
      ),
    ],
    habit:
        'Use the approved guest network when visiting. Internet access should not give visitors access to private files.',
    checkWords:
        'Administrator access means powerful permission to change a system. Student records are private information about students.',
  ),
  'incident_response_basics': ClosureLessonPlan(
    id: 'incident_response_basics',
    invitation: 'Something went wrong. You can ask for help.',
    chapters: [
      LessonChapter(LessonPanel.story, 'Maya opened a strange file', [
        'A download copies a file from the internet onto a device. Maya opens a downloaded file on a school laptop. Then she realizes the message that sent it was suspicious.',
        'An incident is something that might have put information or a device at risk. Response means the steps taken to help. Asking quickly is useful—even when you are unsure what happened.',
      ]),
      LessonChapter(LessonPanel.idea, 'Pause before trying to fix it', [
        'Stop interacting with the message or file. On a school or work device, contact the technology team. For a personal device, contact a support service you trust—not a number from the suspicious message.',
        'Do not open more files to test them or delete everything in a panic. Keep a note of what happened so the support team can work out the next steps.',
        'You do not need proof of damage before asking for help. If you are unsure where to start, someone you trust can help you contact the right support team.',
      ]),
      LessonChapter(LessonPanel.workshop, 'Build Maya’s help plan', [
        'Put three helpful actions in order. Each choice explains its place. Maya’s scene will change as she stops, contacts the school’s technology team, and follows their recovery steps.',
      ]),
      LessonChapter(LessonPanel.contrast, 'Different mistakes need different help', [
        'If you shared a password, use the real app or website to change it and sign out other sessions. If you sent money, contact your bank or payment service promptly.',
        'If you opened a suspicious file on a school or work device, contact the technology team. For a personal device, use trusted technical support. They can help decide whether to disconnect or check the device.',
        'Opening a link alone does not prove an account was stolen. Say what actually happened: “I opened it,” “I typed a password,” or “I opened a file.” Honest details help.',
      ]),
    ],
    habit:
        'Stop interacting, contact the right support team, and follow the recovery steps. You can ask for help before you know how serious it is.',
    checkWords:
        'Tell the support team exactly what happened: whether you opened a link, entered information, or opened a file. That helps them choose the right next step.',
  ),
};
