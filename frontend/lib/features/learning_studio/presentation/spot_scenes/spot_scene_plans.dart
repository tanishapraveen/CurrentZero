/// Presentation metadata only. The governed game catalog owns all clue IDs,
/// correctness and scores. No content in this file is sent to a destination.
enum SpotSetting { phone, mail, browser, poster, document }

class SpotScenePlan {
  const SpotScenePlan({
    required this.setting,
    required this.place,
    required this.arrival,
    required this.openLabel,
    required this.orientation,
    required this.vocabulary,
    required this.sender,
    required this.subject,
    this.referenceLabel,
    this.referenceText,
  });

  final SpotSetting setting;
  final String place;
  final String arrival;
  final String openLabel;
  final String orientation;
  final String vocabulary;
  final String sender;
  final String subject;
  final String? referenceLabel;
  final String? referenceText;
}

const detailedSpotPlans = <String, SpotScenePlan>{
  'rf_delivery': SpotScenePlan(
    setting: SpotSetting.phone,
    place: 'Waiting for a parcel',
    arrival: 'A delivery text arrives on the family phone.',
    openLabel: 'Read the delivery text',
    orientation: 'Compare the text with the order details you already have.',
    vocabulary:
        'A parcel is a package. A redelivery fee is money to bring it again. A tracking number helps identify a shipment, but anyone can type one into a text.',
    sender: 'PARCEL TEAM',
    subject: 'Delivery update',
    referenceLabel: 'SAVED ORDER · MEADOW PARCEL',
    referenceText: 'meadow-parcel.invalid\nDelivery paid · No extra fee',
  ),
  'rf_school': SpotScenePlan(
    setting: SpotSetting.mail,
    place: 'Checking school email',
    arrival: 'An email says the school is maintaining its computers.',
    openLabel: 'Read the school email',
    orientation:
        'Read the request, then compare it with your separate check of the school portal.',
    vocabulary:
        'IT means the people who help with computers. Maintenance means keeping something working. A portal is a website used to reach school tools. Your password is a secret for opening your account.',
    sender: 'School IT',
    subject: 'School account maintenance',
  ),
  'rf_password': SpotScenePlan(
    setting: SpotSetting.browser,
    place: 'At the computer',
    arrival: 'A saved picture shows a page asking someone to sign in.',
    openLabel: 'Inspect the sign-in picture',
    orientation:
        'Look at the page’s request and the address above it. You are looking at a pretend picture, not opening a website.',
    vocabulary:
        'Signing in means opening your account. A password is a secret used to do that. A website address tells your browser where to go.',
    sender: 'SECURITY CENTER',
    subject: 'Password notice',
    referenceLabel: 'SAVED SCHOOL BOOKMARK',
    referenceText: 'learn.meadow-school.invalid',
  ),
  'rf_payment': SpotScenePlan(
    setting: SpotSetting.mail,
    place: 'The school office',
    arrival: 'The office receives an email about paying for supplies.',
    openLabel: 'Open the practice email',
    orientation:
        'Read the sender and each part of the request. A name is what the email displays; it does not prove who wrote it.',
    vocabulary:
        'An invoice is a request to pay for something. A bank account is where money is kept. A new bank account would send the payment to a different place.',
    sender: 'Northside Supplies',
    subject: 'Invoice change',
  ),
  'rf_bank': SpotScenePlan(
    setting: SpotSetting.phone,
    place: 'A phone on the kitchen table',
    arrival: 'A new text says money is about to leave an account.',
    openLabel: 'Read the practice text',
    orientation:
        'Inspect the words inside the conversation. Tapping a part marks it as a possible clue; it does not reply.',
    vocabulary:
        'A transfer moves money between accounts. Fraud means cheating someone. A sign-in code is another secret that can help open an account.',
    sender: 'Bank Account Alerts',
    subject: 'Transfer alert',
  ),
  'rf_social': SpotScenePlan(
    setting: SpotSetting.phone,
    place: 'Looking at a saved message',
    arrival:
        'A picture of a social-app message claims a creator is in trouble.',
    openLabel: 'Inspect the saved message',
    orientation:
        'This is a pretend screenshot: a picture of a screen. Its appearance cannot tell you whether the sender is really the app’s support team.',
    vocabulary:
        'A creator posts things such as videos or drawings. Copyright protects someone’s work. An appeal asks someone to review a decision.',
    sender: 'Creator Support',
    subject: 'Account notice',
    referenceLabel: 'SAVED PICTURENEST ADDRESS',
    referenceText: 'picturenest.invalid',
  ),
  'rf_support': SpotScenePlan(
    setting: SpotSetting.browser,
    place: 'A browser window',
    arrival: 'A warning suddenly covers the page someone was reading.',
    openLabel: 'Inspect the pretend warning',
    orientation:
        'Read the warning as a message that makes claims. Nothing in this practice scene has scanned your device.',
    vocabulary:
        'A pop-up is a box that appears over a page. Remote control means letting someone use your computer from somewhere else. “Virus” here is only the warning’s claim.',
    sender: 'Device support',
    subject: 'Unexpected pop-up',
    referenceLabel: 'OPEN TAB',
    referenceText: 'Recipe page · No device scan requested',
  ),
  'rf_qr': SpotScenePlan(
    setting: SpotSetting.poster,
    place: 'A notice beside the parking area',
    arrival: 'A payment notice has a square sticker over part of the paper.',
    openLabel: 'Look closely at the notice',
    orientation:
        'Inspect the physical paper and the pretend phone preview. The drawn code is not a working QR code; there is nothing to scan.',
    vocabulary:
        'A QR code is a square picture a camera can read. It can contain a website address. A preview shows that address before a website is opened.',
    sender: 'Parking notice',
    subject: 'PARKING PAYMENT UPDATE',
  ),
  'rf_verify': SpotScenePlan(
    setting: SpotSetting.mail,
    place: 'The email inbox',
    arrival: 'An email asks for a document to finish an account profile.',
    openLabel: 'Read the document request',
    orientation:
        'Look at what the sender wants and where it would go. Do not provide a real document; this is only a practice message.',
    vocabulary:
        'Verification means checking that something is true. A profile holds details about an account. A photo ID is a document with your name and picture, such as a student card.',
    sender: 'Account Verification Team',
    subject: 'Your profile is incomplete',
    referenceLabel: 'YOUR MAPLE CLUB ACCOUNT',
    referenceText: 'maple-club.invalid\nNo profile change requested',
  ),
  'rf_benign_library': SpotScenePlan(
    setting: SpotSetting.mail,
    place: 'After a visit to the library',
    arrival: 'A reminder about a borrowed book arrives in the inbox.',
    openLabel: 'Read the library reminder',
    orientation:
        'Read what the message asks the person to do. You may mark clues, or choose that you found no suspicious clue in this example.',
    vocabulary:
        'A reminder helps you remember something. A due date is when something should be returned. The library desk is a physical place you can visit.',
    sender: 'School Library',
    subject: 'Book reminder',
    referenceLabel: 'LIBRARY LOAN SLIP',
    referenceText: 'Book due: Friday\nToday: Thursday',
  ),
  'rf_benign_schedule': SpotScenePlan(
    setting: SpotSetting.phone,
    place: 'Getting ready for practice',
    arrival: 'A message arrives about the time practice starts.',
    openLabel: 'Read the schedule message',
    orientation:
        'You can compare the message with the team calendar the family already uses. The calendar is a separate source, not a link from the message.',
    vocabulary:
        'A schedule says when things happen. A separate source is somewhere else you can check, instead of asking the same message whether it is true.',
    sender: 'Coach',
    subject: 'Practice time',
  ),
  'rf_attachment': SpotScenePlan(
    setting: SpotSetting.document,
    place: 'A computer at work',
    arrival: 'An unexpected email includes a file about employee pay.',
    openLabel: 'Inspect the pretend file preview',
    orientation:
        'This is an inert drawing of a document window. Selecting its buttons only marks clues; it never opens a file or changes device settings.',
    vocabulary:
        'An attachment is a file sent with a message. Payroll means employee pay. Editing means changing a file. Macros are instructions inside a file that a computer can run.',
    sender: 'Unknown outside address',
    subject: 'Shared payroll file',
    referenceLabel: 'SAVED STAFF PAY WEBSITE',
    referenceText:
        'meadow-school.invalid\nPay details are normally posted here, not emailed.',
  ),
};
