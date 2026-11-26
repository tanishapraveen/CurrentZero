import 'package:flutter/material.dart';

import '../motion_study/walk_phone_appearance.dart';

enum ScenePlace { entryway, library, study, hallway, workshop, courtyard, cafe }

enum ScreenKind {
  text,
  email,
  form,
  account,
  chat,
  call,
  poster,
  warning,
  files,
  report,
  upload,
}

enum SceneEffect {
  none,
  delivery,
  lock,
  sending,
  remoteCursor,
  disconnected,
  coverSticker,
  report,
  alerts,
}

@immutable
class StoryBeat {
  const StoryBeat(
    this.title,
    this.body, {
    this.kind = ScreenKind.text,
    this.sender,
    this.address,
    this.detail,
    this.picturedAction,
    this.effect = SceneEffect.none,
    this.staffConversation = false,
  });
  final String title, body;
  final String? sender, address, detail, picturedAction;
  final ScreenKind kind;
  final SceneEffect effect;
  final bool staffConversation;
}

@immutable
class EnsembleScript {
  const EnsembleScript(
    this.name,
    this.place,
    this.appearance,
    this.opening,
    this.beats,
  );
  final String name;
  final ScenePlace place;
  final WalkPhoneAppearance appearance;
  final StoryBeat opening;
  final Map<String, StoryBeat> beats;
  bool get desktop =>
      place == ScenePlace.library ||
      place == ScenePlace.study ||
      place == ScenePlace.workshop;
  StoryBeat beat(String? id) => id == null
      ? opening
      : beats[id] ?? (throw StateError('Unknown story beat'));
}

const schoolStaff = WalkPhoneAppearance(
  skin: Color(0xffb58464),
  skinShade: Color(0xff8c5e44),
  shirt: Color(0xff704759),
  shirtShade: Color(0xff503442),
  shirtLight: Color(0xffa0798a),
  hair: Color(0xff686063),
  hairStyle: CharacterHair.bun,
  glasses: true,
);

// Fictional, authored messages: no live destinations, numbers, codes or documents.
// Exact IDs preserve the governed choices; these are presentation, not new scores.
const ensembleScripts = <String, EnsembleScript>{
  'wwyd_package': EnsembleScript(
    'Maya',
    ScenePlace.entryway,
    WalkPhoneAppearance(
      skin: Color(0xff885c41),
      skinShade: Color(0xff66422d),
      shirt: Color(0xffa4543a),
      shirtShade: Color(0xff733b2b),
      shirtLight: Color(0xffc88461),
      hair: Color(0xff261e1e),
      hairStyle: CharacterHair.curls,
      trousers: Color(0xff414b51),
    ),
    StoryBeat(
      'Delivery update',
      r'We could not deliver your package. Pay $1.49 to arrange redelivery today.',
      sender: 'Parcel desk',
      address: 'parcel-redelivery.invalid/pay',
      detail: 'Maya is waiting for a package this week.',
    ),
    {
      'wwyd_package_link': StoryBeat(
        'Redelivery payment',
        r'Pay $1.49 to release your package.',
        kind: ScreenKind.form,
        address: 'parcel-redelivery.invalid/pay',
        detail: 'Card number · Expiry · Security code',
      ),
      'wwyd_package_app': StoryBeat(
        'Your order',
        'Your package is on its way. No extra payment is due.',
        kind: ScreenKind.account,
        sender: 'Carrier app opened by Maya',
        effect: SceneEffect.delivery,
      ),
      'wwyd_package_reply': StoryBeat(
        'Parcel desk',
        'Yes, this is real. Pay now or your package will be returned in ten minutes.',
        kind: ScreenKind.chat,
        detail: 'Maya: “Did you really send this?”',
      ),
      'wwyd_package_link_close': StoryBeat(
        'Your order',
        'On the way · Delivery expected this week.',
        kind: ScreenKind.account,
        detail: 'Payment form closed before any card details were entered.',
        effect: SceneEffect.delivery,
      ),
      'wwyd_package_link_pay': StoryBeat(
        '“Payment received”',
        'The page says the delivery is arranged. Maya is still waiting.',
        kind: ScreenKind.form,
        detail: 'Card details were submitted to the message’s page.',
        effect: SceneEffect.sending,
      ),
      'wwyd_package_app_report': StoryBeat(
        'Text reported and deleted',
        'The carrier app still shows the package moving normally.',
        kind: ScreenKind.report,
        effect: SceneEffect.report,
      ),
      'wwyd_package_app_return': StoryBeat(
        'Redelivery payment',
        r'Enter your card details to pay $1.49.',
        kind: ScreenKind.form,
        address: 'parcel-redelivery.invalid/pay',
        detail: 'The message’s payment page has opened again.',
      ),
      'wwyd_package_reply_leave': StoryBeat(
        'Your order',
        'No fee due. Your package is on its way.',
        kind: ScreenKind.account,
        detail: 'Maya stops replying and opens the carrier app.',
        effect: SceneEffect.delivery,
      ),
      'wwyd_package_reply_trust': StoryBeat(
        'Pay before the package is returned',
        'Only ten minutes left. Enter your card details.',
        kind: ScreenKind.form,
        detail: 'The sender’s reply has led back to the same payment form.',
        effect: SceneEffect.alerts,
      ),
    },
  ),
  'wwyd_school': EnsembleScript(
    'Jules',
    ScenePlace.library,
    WalkPhoneAppearance(
      skin: Color(0xffba865e),
      skinShade: Color(0xff8f603e),
      shirt: Color(0xff53548e),
      shirtShade: Color(0xff393962),
      shirtLight: Color(0xff8684b9),
      hair: Color(0xff292623),
      hairStyle: CharacterHair.cropped,
      glasses: true,
      trousers: Color(0xff39434a),
    ),
    StoryBeat(
      'Keep your school account',
      'Your school account will close today. Sign in using the button below to keep your files.',
      kind: ScreenKind.email,
      sender: '“School account team”',
      picturedAction: 'Sign in',
      detail: 'Jules has not seen a warning in the saved school portal.',
    ),
    {
      'wwyd_school_button': StoryBeat(
        'School sign-in',
        'Sign in to keep your account open.',
        kind: ScreenKind.form,
        address: 'school-account-check.invalid',
        detail: 'Saved school portal: school.example.com\nUsername · Password',
      ),
      'wwyd_school_portal': StoryBeat(
        'School portal',
        'Account active. No closure notice.',
        kind: ScreenKind.account,
        address: 'school.example.com',
        detail: 'Opened from Jules’s saved bookmark.',
        effect: SceneEffect.lock,
      ),
      'wwyd_school_forward': StoryBeat(
        'Class chat',
        'Jules: “Did everyone get this email?”\nSam: “I’m trying the sign-in page now.”',
        kind: ScreenKind.chat,
        detail: 'The message and its sign-in button have been forwarded.',
      ),
      'wwyd_school_button_close': StoryBeat(
        'School portal',
        'Account active. No warning.',
        kind: ScreenKind.account,
        address: 'school.example.com',
        detail: 'The other form closed before a password was entered.',
        effect: SceneEffect.lock,
      ),
      'wwyd_school_button_login': StoryBeat(
        'Password submitted',
        'The page received the password. An account warning arrives later.',
        kind: ScreenKind.form,
        address: 'school-account-check.invalid',
        effect: SceneEffect.sending,
      ),
      'wwyd_school_portal_report': StoryBeat(
        'School support',
        'We received your report and will check the email.',
        kind: ScreenKind.report,
        detail: 'Jules used the support contact listed in the saved portal.',
        effect: SceneEffect.report,
      ),
      'wwyd_school_portal_button': StoryBeat(
        'School sign-in',
        'Enter your password to keep your account.',
        kind: ScreenKind.form,
        address: 'school-account-check.invalid',
        detail: 'The email’s page has reopened.',
      ),
      'wwyd_school_forward_warn': StoryBeat(
        'Class chat',
        'Jules: “Stop—don’t enter your password. I’ve contacted school support.”\nSam: “Stopped. I hadn’t submitted it.”',
        kind: ScreenKind.chat,
        detail: 'Forwarded messages removed; support is checking the email.',
        effect: SceneEffect.report,
      ),
      'wwyd_school_forward_wait': StoryBeat(
        'Class chat',
        'Sam: “I entered my password. Does that mean it worked?”',
        kind: ScreenKind.chat,
        detail: 'A friend’s password has reached the unknown page.',
        effect: SceneEffect.sending,
      ),
    },
  ),
  'wwyd_reset': EnsembleScript(
    'Nora',
    ScenePlace.study,
    WalkPhoneAppearance(
      skin: Color(0xffdfb28c),
      skinShade: Color(0xffb88764),
      shirt: Color(0xff377976),
      shirtShade: Color(0xff275650),
      shirtLight: Color(0xff72a19a),
      hair: Color(0xff704934),
      hairStyle: CharacterHair.ponytail,
      trousers: Color(0xff404c5c),
    ),
    StoryBeat(
      'Password reset requested',
      'If you did not ask to reset your password, press Cancel Reset below.',
      kind: ScreenKind.email,
      sender: '“Account security”',
      picturedAction: 'Cancel Reset',
      detail: 'Nora did not ask for a reset. The usual app still opens.',
    ),
    {
      'wwyd_reset_cancel': StoryBeat(
        'Cancel password reset',
        'Enter your current password to cancel this request.',
        kind: ScreenKind.form,
        address: 'account-reset.invalid/cancel',
        detail: 'Current password · Submit',
      ),
      'wwyd_reset_settings': StoryBeat(
        'Recent activity',
        'Unfamiliar password-reset attempt. No completed sign-in.',
        kind: ScreenKind.account,
        detail: 'Nora opened the account settings herself.',
        effect: SceneEffect.alerts,
      ),
      'wwyd_reset_ignore': StoryBeat(
        'Later that evening',
        'Another password-reset alert arrives.',
        kind: ScreenKind.email,
        detail:
            'The first email was deleted. The account has not been checked.',
        effect: SceneEffect.alerts,
      ),
      'wwyd_reset_cancel_close': StoryBeat(
        'Recent activity',
        'A password-reset attempt needs review.',
        kind: ScreenKind.account,
        detail: 'Message form closed. No password was submitted.',
      ),
      'wwyd_reset_cancel_password': StoryBeat(
        '“Reset cancelled”',
        'The page shows a checkmark after receiving the password.',
        kind: ScreenKind.form,
        detail: 'The reassuring message does not undo sending the password.',
        effect: SceneEffect.sending,
      ),
      'wwyd_reset_settings_secure': StoryBeat(
        'Account security',
        'Unknown sessions closed. Recovery settings checked.',
        kind: ScreenKind.account,
        detail: 'Nora used the account’s own security controls.',
        effect: SceneEffect.lock,
      ),
      'wwyd_reset_settings_ignore': StoryBeat(
        'New reset alert',
        'The unfamiliar reset attempt is still unresolved.',
        kind: ScreenKind.email,
        detail: 'Nora closed settings because the account still worked.',
        effect: SceneEffect.alerts,
      ),
      'wwyd_reset_ignore_review': StoryBeat(
        'Account security',
        'Reset attempt reviewed. Account protection updated.',
        kind: ScreenKind.account,
        detail:
            'Nora checks the real account instead of using the email button.',
        effect: SceneEffect.lock,
      ),
      'wwyd_reset_ignore_again': StoryBeat(
        'Unread account alerts',
        'Password reset requested\nPassword reset requested again',
        kind: ScreenKind.email,
        detail: 'The alerts are piling up without an account review.',
        effect: SceneEffect.alerts,
      ),
    },
  ),
  'wwyd_qr': EnsembleScript(
    'Eli',
    ScenePlace.hallway,
    WalkPhoneAppearance(
      skin: Color(0xff986b4d),
      skinShade: Color(0xff714a32),
      shirt: Color(0xff547d47),
      shirtShade: Color(0xff3e5935),
      shirtLight: Color(0xff88a36c),
      hair: Color(0xff242021),
      hairStyle: CharacterHair.curls,
      trousers: Color(0xff3c4058),
    ),
    StoryBeat(
      'FREE SCHOOL HOODIE',
      'Scan today. Sign in with your school account to claim yours.',
      kind: ScreenKind.poster,
      detail: 'A fresh sticker partly covers the poster’s original code.',
    ),
    {
      'wwyd_qr_login': StoryBeat(
        'Claim your hoodie',
        'Enter the sign-in code that just arrived.',
        kind: ScreenKind.form,
        address: 'school-hoodie.invalid/claim',
        detail: 'School username · Sign-in code',
      ),
      'wwyd_qr_staff': StoryBeat(
        'At the school office',
        'Eli: “Is this hoodie giveaway from school?”\nMs. Rivera: “Let me check our event calendar. No—we aren’t running that offer.”',
        kind: ScreenKind.call,
        staffConversation: true,
        detail: 'Ms. Rivera is the staff member Eli already knows.',
      ),
      'wwyd_qr_share': StoryBeat(
        'Class chat',
        'Eli: “Free hoodie? Here’s the QR.”\nAri: “I’m entering my school username.”',
        kind: ScreenKind.chat,
        detail: 'The unverified poster image has reached classmates.',
      ),
      'wwyd_qr_login_stop': StoryBeat(
        'Show the poster to staff',
        'Eli: “It asked for a sign-in code, so I stopped.”\nMs. Rivera: “Keep that code private. I’ll cover the sticker and report it.”',
        kind: ScreenKind.call,
        staffConversation: true,
        effect: SceneEffect.coverSticker,
      ),
      'wwyd_qr_login_code': StoryBeat(
        'Account alert',
        'An unfamiliar sign-in appears after the code is submitted.',
        kind: ScreenKind.account,
        detail: 'The hoodie page received the sign-in code.',
        effect: SceneEffect.sending,
      ),
      'wwyd_qr_staff_remove': StoryBeat(
        'The offer is reported',
        'Eli: “Can we stop other students scanning it?”\nMs. Rivera: “Yes. I’ll remove the added sticker and put up a notice.”',
        kind: ScreenKind.call,
        staffConversation: true,
        effect: SceneEffect.coverSticker,
      ),
      'wwyd_qr_staff_scan': StoryBeat(
        'Download requested',
        'The sticker’s page asks to download a file.',
        kind: ScreenKind.warning,
        detail:
            'Eli reopened the offer after staff said it was not a school event.',
        effect: SceneEffect.alerts,
      ),
      'wwyd_qr_share_warn': StoryBeat(
        'Class chat',
        'Eli: “Don’t use that code. It isn’t a school giveaway.”\nAri: “I stopped before submitting.”',
        kind: ScreenKind.chat,
        detail: 'Eli deletes the image and tells staff, who cover the code.',
        effect: SceneEffect.coverSticker,
      ),
      'wwyd_qr_share_watch': StoryBeat(
        'Class chat',
        'Ari: “I sent the sign-in code. Where is the hoodie?”',
        kind: ScreenKind.chat,
        detail: 'A friend’s code was shared. No reward arrives.',
        effect: SceneEffect.sending,
      ),
    },
  ),
  'wwyd_support': EnsembleScript(
    'Owen',
    ScenePlace.workshop,
    WalkPhoneAppearance(
      skin: Color(0xffd6a184),
      skinShade: Color(0xffa87557),
      shirt: Color(0xff697c94),
      shirtShade: Color(0xff48576c),
      shirtLight: Color(0xff96a6b8),
      hair: Color(0xff514a43),
      hairStyle: CharacterHair.cropped,
      beard: true,
      glasses: true,
    ),
    StoryBeat(
      'YOUR COMPUTER IS INFECTED',
      'Do not close this page. Call our support team now and let an agent control your computer.',
      kind: ScreenKind.warning,
      detail:
          'This warning is inside the browser, not the device’s security app.',
      effect: SceneEffect.alerts,
    ),
    {
      'wwyd_support_call': StoryBeat(
        'Caller on speaker',
        '“I can see the infections. Install this remote-control tool, then read me its connection code.”',
        kind: ScreenKind.call,
        detail: 'Remote control lets someone else use the computer.',
      ),
      'wwyd_support_close': StoryBeat(
        'Device security',
        'No alert in the built-in security app.',
        kind: ScreenKind.account,
        detail: 'Browser closed. The computer is still responding.',
        effect: SceneEffect.lock,
      ),
      'wwyd_support_access': StoryBeat(
        'Remote session active',
        'Someone else is moving the cursor and opening account pages.',
        kind: ScreenKind.files,
        detail: 'Owen can see the stranger using the screen.',
        effect: SceneEffect.remoteCursor,
      ),
      'wwyd_support_call_end': StoryBeat(
        'Device security',
        'Call ended. Unused remote-control tool removed.',
        kind: ScreenKind.account,
        detail: 'Owen opens the security controls already on the device.',
        effect: SceneEffect.lock,
      ),
      'wwyd_support_call_code': StoryBeat(
        'Remote session active',
        'The cursor moves without Owen touching the mouse. Files are opening.',
        kind: ScreenKind.files,
        detail: 'Sharing the connection code gave the caller control.',
        effect: SceneEffect.remoteCursor,
      ),
      'wwyd_support_close_scan': StoryBeat(
        'Trusted check complete',
        'Owen runs the built-in security check and reports the scare page.',
        kind: ScreenKind.report,
        detail:
            'A completed check is not a guarantee that every threat is absent.',
        effect: SceneEffect.report,
      ),
      'wwyd_support_close_return': StoryBeat(
        'CALL SUPPORT NOW',
        'Do not close this page. Your computer needs urgent help.',
        kind: ScreenKind.warning,
        detail: 'The same scare page is open again.',
        effect: SceneEffect.alerts,
      ),
      'wwyd_support_access_disconnect': StoryBeat(
        'Remote connection ended',
        'The remote cursor has stopped. Known support is helping Owen review what happened.',
        kind: ScreenKind.report,
        detail:
            'Disconnecting limits further access; it does not undo anything already viewed.',
        effect: SceneEffect.disconnected,
      ),
      'wwyd_support_access_pay': StoryBeat(
        'Repair payment requested',
        'The caller opens a payment form while still controlling the computer.',
        kind: ScreenKind.form,
        detail: 'Card number · Expiry · Security code',
        effect: SceneEffect.remoteCursor,
      ),
    },
  ),
  'wwyd_social': EnsembleScript(
    'Leah',
    ScenePlace.courtyard,
    WalkPhoneAppearance(
      skin: Color(0xff76503e),
      skinShade: Color(0xff57382c),
      shirt: Color(0xff985573),
      shirtShade: Color(0xff713c54),
      shirtLight: Color(0xffbd8199),
      hair: Color(0xff242026),
      hairStyle: CharacterHair.bob,
      trousers: Color(0xff485261),
    ),
    StoryBeat(
      'Message from Jamie’s account',
      'I need money right now. Can you send it? Please don’t call—I’m embarrassed.',
      kind: ScreenKind.chat,
      detail: 'The writing does not sound like Leah’s friend Jamie.',
    ),
    {
      'wwyd_social_send': StoryBeat(
        'Jamie’s account',
        'Thanks. Another problem came up. Can you send a bigger amount?',
        kind: ScreenKind.chat,
        detail: 'The first payment has already gone through.',
        effect: SceneEffect.sending,
      ),
      'wwyd_social_call': StoryBeat(
        'Jamie · Saved phone contact',
        'Leah: “Did you ask me for money?”\nJamie: “No! Someone took over my social account.”',
        kind: ScreenKind.call,
        detail:
            'Leah called the number she already had, not one from the message.',
      ),
      'wwyd_social_question': StoryBeat(
        'Same chat',
        'Leah: “Where did we meet?”\nJamie’s account: “At the science club. Now please send the money.”',
        kind: ScreenKind.chat,
        detail: 'Their old messages also mention the science club.',
      ),
      'wwyd_social_send_stop': StoryBeat(
        'Payment report opened',
        'The real Jamie says the account was taken over. Leah stops sending money and reports the first payment.',
        kind: ScreenKind.report,
        detail:
            'A report is not a refund. The first payment may not be recoverable.',
        effect: SceneEffect.report,
      ),
      'wwyd_social_send_more': StoryBeat(
        'Another payment sent',
        'Jamie’s account: “I still need more. Please hurry.”',
        kind: ScreenKind.chat,
        detail: 'More money has left. The requests continue.',
        effect: SceneEffect.sending,
      ),
      'wwyd_social_call_report': StoryBeat(
        'Friends warned directly',
        'Leah: “Jamie’s account was taken over. Don’t send money to its requests.”',
        kind: ScreenKind.chat,
        detail: 'Leah reports the account and contacts friends separately.',
        effect: SceneEffect.report,
      ),
      'wwyd_social_call_argue': StoryBeat(
        'Compromised chat',
        'Leah: “I know this isn’t Jamie.”\nSeveral earlier messages disappear.',
        kind: ScreenKind.chat,
        detail: 'The account is still contacting other friends.',
      ),
      'wwyd_social_question_switch': StoryBeat(
        'Jamie · Saved phone contact',
        '“That wasn’t me. I didn’t ask for money. Please don’t send it.”',
        kind: ScreenKind.call,
        detail: 'Leah checks through a separate number before paying.',
      ),
      'wwyd_social_question_pay': StoryBeat(
        'Payment sent',
        'Leah sends money after the familiar answer. The account is still controlled by someone else.',
        kind: ScreenKind.account,
        detail: 'Knowing an old chat detail did not prove it was Jamie.',
        effect: SceneEffect.sending,
      ),
    },
  ),
  'wwyd_verify': EnsembleScript(
    'Theo',
    ScenePlace.cafe,
    WalkPhoneAppearance(
      skin: Color(0xffcb9465),
      skinShade: Color(0xff9d6c44),
      shirt: Color(0xffb18b38),
      shirtShade: Color(0xff826626),
      shirtLight: Color(0xffceb46d),
      hair: Color(0xff352b24),
      hairStyle: CharacterHair.swept,
      beard: true,
      trousers: Color(0xff384653),
    ),
    StoryBeat(
      'Verify your account today',
      'Upload a photo of your ID through this message before midnight to keep your account.',
      kind: ScreenKind.text,
      sender: '“Account verification”',
      detail: 'Theo has not seen any ID request in the app he normally uses.',
    ),
    {
      'wwyd_verify_upload': StoryBeat(
        'More pictures required',
        'Front of ID received. Now upload the back and a selfie.',
        kind: ScreenKind.upload,
        detail: 'The first ID picture has already been shared.',
        effect: SceneEffect.sending,
      ),
      'wwyd_verify_app': StoryBeat(
        'Account notices',
        'No verification request. No account restriction.',
        kind: ScreenKind.account,
        detail: 'Theo opened his usual app himself.',
        effect: SceneEffect.lock,
      ),
      'wwyd_verify_reply': StoryBeat(
        'Reply from the sender',
        'This is a hidden compliance check. Send your ID before midnight.',
        kind: ScreenKind.chat,
        detail: 'Theo: “Why do you need my ID?”',
      ),
      'wwyd_verify_upload_stop': StoryBeat(
        'Official support case opened',
        'Theo stops uploading and reports the picture already shared.',
        kind: ScreenKind.report,
        detail:
            'A copy may remain with the receiver. Support can help with next steps.',
        effect: SceneEffect.report,
      ),
      'wwyd_verify_upload_finish': StoryBeat(
        'More pictures uploaded',
        'The front, back and selfie have all reached the message’s upload page.',
        kind: ScreenKind.upload,
        detail: 'Sending more does not protect the first picture.',
        effect: SceneEffect.sending,
      ),
      'wwyd_verify_app_report': StoryBeat(
        'Message reported',
        'Support receives the suspicious message through the usual app.',
        kind: ScreenKind.report,
        detail: 'Theo has not shared an ID picture.',
        effect: SceneEffect.report,
      ),
      'wwyd_verify_app_reply': StoryBeat(
        'Reply to sender',
        'Theo sends an account screenshot. The sender answers: “That screen does not show our hidden check.”',
        kind: ScreenKind.chat,
        detail: 'The sender now has more information about the account.',
        effect: SceneEffect.sending,
      ),
      'wwyd_verify_reply_leave': StoryBeat(
        'Account notices',
        'No request for an ID. The message conversation is closed.',
        kind: ScreenKind.account,
        detail: 'Theo checked through the app he already uses.',
        effect: SceneEffect.lock,
      ),
      'wwyd_verify_reply_comply': StoryBeat(
        'ID picture uploaded',
        'The message’s page has received the ID. Its deadline remains on screen.',
        kind: ScreenKind.upload,
        detail:
            'The sender’s official-sounding explanation was not independent confirmation.',
        effect: SceneEffect.sending,
      ),
    },
  ),
};
