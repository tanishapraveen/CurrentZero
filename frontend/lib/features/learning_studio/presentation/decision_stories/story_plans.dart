import '../../domain/learning_game_models.dart';

enum StorySetting { kitchen, study, hallway, workstation, courtyard, dining }

enum StoryAction {
  receiveCall,
  readMail,
  inspectPoster,
  readChat,
  inspectId,
  shareCode,
  knownCall,
  pressuredCall,
  passwordForm,
  accountSettings,
  dismissAlert,
  schoolForm,
  askStaff,
  sharePoster,
  callerInstructions,
  trustedScan,
  remoteCursor,
  sendMoney,
  friendCall,
  chatReply,
  uploadId,
  checkAccount,
  closeForm,
  secureAccount,
  report,
  reconnectCaller,
  approveRequest,
  exposePassword,
  walkAway,
  coverPoster,
  revisitPoster,
  warnFriends,
  friendExposed,
  endCall,
  disconnect,
  payCaller,
  sendMore,
  confrontChat,
  reportExposure,
  uploadMore,
  shareScreenshot,
}

/// Presentation binds to exact governed choices, never positional branch indexes.
class StoryShot {
  const StoryShot(this.action, this.screenTitle, this.screenLines);
  final StoryAction action;
  final String screenTitle;
  final List<String> screenLines;
}

class DecisionStoryPlan {
  const DecisionStoryPlan({
    required this.setting,
    required this.character,
    required this.opening,
    required this.message,
    required this.branches,
    required this.endings,
  });
  final StorySetting setting;
  // Fixed throughout a story; no identity/clothes changes with outcome.
  final int character;
  final StoryShot opening;
  final String message;
  final Map<String, StoryShot> branches;
  final Map<String, StoryShot> endings;

  StoryShot shot(
    LearningGameDecisionBranch? branch,
    LearningGameDecisionOutcome? outcome,
  ) => outcome != null
      ? endings[outcome.id]!
      : branch != null
      ? branches[branch.choiceId]!
      : opening;
}

const decisionStoryPlans = <String, DecisionStoryPlan>{
  'wwyd_bank': DecisionStoryPlan(
    setting: StorySetting.kitchen,
    character: 0,
    opening: StoryShot(StoryAction.receiveCall, 'Incoming call', [
      'Bank security',
      'Sign-in code received',
    ]),
    message:
        '“This is bank security. There is a transfer waiting on your account. Read me the sign-in code we just sent so I can stop it.”',
    branches: {
      'wwyd_bank_code': StoryShot(StoryAction.shareCode, 'Banking app', [
        'Code shared with caller',
        'New sign-in attempt',
      ]),
      'wwyd_bank_call': StoryShot(
        StoryAction.knownCall,
        'Number on bank card',
        ['Original call ended', 'Bank support answers'],
      ),
      'wwyd_bank_wait': StoryShot(
        StoryAction.pressuredCall,
        'Banking app + call',
        ['No transfer shown', 'Caller: “Read another code.”'],
      ),
    },
    endings: {
      'wwyd_bank_code_lock': StoryShot(
        StoryAction.secureAccount,
        'Bank support',
        ['Account locked', 'Shared code under review'],
      ),
      'wwyd_bank_code_more': StoryShot(
        StoryAction.approveRequest,
        'Caller still connected',
        ['Another approval requested', 'The pressure continues'],
      ),
      'wwyd_bank_call_report': StoryShot(StoryAction.report, 'Bank support', [
        'Scam call reported',
        'Account activity reviewed',
      ]),
      'wwyd_bank_call_callback': StoryShot(
        StoryAction.reconnectCaller,
        'Original caller',
        ['Call connected again', '“Follow my instructions.”'],
      ),
      'wwyd_bank_wait_end': StoryShot(
        StoryAction.knownCall,
        'Number on bank card',
        ['Pressure call ended', 'Calling the bank separately'],
      ),
      'wwyd_bank_wait_believe': StoryShot(
        StoryAction.approveRequest,
        'Banking app',
        ['Approval sent', 'Transfer warning'],
      ),
    },
  ),
  'wwyd_reset': DecisionStoryPlan(
    setting: StorySetting.study,
    character: 1,
    opening: StoryShot(StoryAction.readMail, 'Inbox · Password reset', [
      'Reset requested',
      'Cancel Reset',
    ]),
    message:
        '“A password reset was requested for your account. If this was not you, press Cancel Reset.” You did not request a reset, and your app still opens.',
    branches: {
      'wwyd_reset_cancel': StoryShot(
        StoryAction.passwordForm,
        'Page from the email',
        ['Cancel reset', 'Current password: ••••••'],
      ),
      'wwyd_reset_settings': StoryShot(
        StoryAction.accountSettings,
        'Account · Recent activity',
        ['Unfamiliar reset attempt', 'No completed sign-in'],
      ),
      'wwyd_reset_ignore': StoryShot(
        StoryAction.dismissAlert,
        'Later that evening',
        ['First email deleted', 'Another reset alert'],
      ),
    },
    endings: {
      'wwyd_reset_cancel_close': StoryShot(
        StoryAction.closeForm,
        'Account · Recent activity',
        ['Message form closed', 'Password not submitted'],
      ),
      'wwyd_reset_cancel_password': StoryShot(
        StoryAction.exposePassword,
        'Page from the email',
        ['Password submitted', 'Page says “Cancelled”'],
      ),
      'wwyd_reset_settings_secure': StoryShot(
        StoryAction.secureAccount,
        'Account security',
        ['Unknown sessions closed', 'Recovery settings checked'],
      ),
      'wwyd_reset_settings_ignore': StoryShot(
        StoryAction.dismissAlert,
        'Account alert',
        ['Reset attempt unresolved', 'Another alert arrives'],
      ),
      'wwyd_reset_ignore_review': StoryShot(
        StoryAction.accountSettings,
        'Account security',
        ['Reset attempt reviewed', 'Account protection updated'],
      ),
      'wwyd_reset_ignore_again': StoryShot(
        StoryAction.walkAway,
        'Unread alerts',
        ['Reset requested', 'Reset requested again'],
      ),
    },
  ),
  'wwyd_qr': DecisionStoryPlan(
    setting: StorySetting.hallway,
    character: 2,
    opening: StoryShot(StoryAction.inspectPoster, 'School hallway', [
      'FREE SCHOOL HOODIE',
      'Scan to claim today',
    ]),
    message:
        'A new QR sticker partly covers the poster’s original code. Its page preview asks for a school sign-in to claim a free hoodie.',
    branches: {
      'wwyd_qr_login': StoryShot(
        StoryAction.schoolForm,
        'Page from the sticker',
        ['School sign-in', 'Enter your sign-in code'],
      ),
      'wwyd_qr_staff': StoryShot(StoryAction.askStaff, 'School office', [
        'Event calendar checked',
        'No hoodie giveaway',
      ]),
      'wwyd_qr_share': StoryShot(StoryAction.sharePoster, 'Class group chat', [
        'QR image sent',
        'A friend starts signing in',
      ]),
    },
    endings: {
      'wwyd_qr_login_stop': StoryShot(
        StoryAction.coverPoster,
        'School hallway',
        ['Form closed; code private', 'Staff cover the sticker'],
      ),
      'wwyd_qr_login_code': StoryShot(
        StoryAction.friendExposed,
        'School account',
        ['Sign-in code submitted', 'Unfamiliar sign-in'],
      ),
      'wwyd_qr_staff_remove': StoryShot(
        StoryAction.coverPoster,
        'School hallway',
        ['Sticker removed by staff', 'Notice posted for students'],
      ),
      'wwyd_qr_staff_scan': StoryShot(
        StoryAction.revisitPoster,
        'Page from the sticker',
        ['Page reopened', 'Download prompt appears'],
      ),
      'wwyd_qr_share_warn': StoryShot(
        StoryAction.warnFriends,
        'Class group chat',
        ['“Do not use that code.”', 'Friend stops; staff notified'],
      ),
      'wwyd_qr_share_watch': StoryShot(
        StoryAction.friendExposed,
        'Class group chat',
        ['Friend submits a code', 'No hoodie appears'],
      ),
    },
  ),
  'wwyd_support': DecisionStoryPlan(
    setting: StorySetting.workstation,
    character: 0,
    opening: StoryShot(StoryAction.readMail, 'Browser pop-up', [
      'YOUR COMPUTER IS INFECTED',
      'Do not close · Call support',
    ]),
    message:
        '“Your computer is infected. Do not close this page. Call our support number and let an agent control your computer.”',
    branches: {
      'wwyd_support_call': StoryShot(
        StoryAction.callerInstructions,
        'Call in progress',
        ['Install remote-control tool', 'Caller asks for connection code'],
      ),
      'wwyd_support_close': StoryShot(
        StoryAction.trustedScan,
        'Device security',
        ['Browser closed', 'No alert in built-in security'],
      ),
      'wwyd_support_access': StoryShot(
        StoryAction.remoteCursor,
        'Remote session active',
        ['Cursor moves on its own', 'Account pages open'],
      ),
    },
    endings: {
      'wwyd_support_call_end': StoryShot(
        StoryAction.endCall,
        'Device security',
        ['Call ended; unused tool removed', 'Known security controls opened'],
      ),
      'wwyd_support_call_code': StoryShot(
        StoryAction.remoteCursor,
        'Remote session active',
        ['Connection code shared', 'Stranger opens files'],
      ),
      'wwyd_support_close_scan': StoryShot(
        StoryAction.trustedScan,
        'Device security',
        ['Trusted check completed', 'Scare page reported'],
      ),
      'wwyd_support_close_return': StoryShot(
        StoryAction.reconnectCaller,
        'Browser pop-up',
        ['Alarm page reopened', 'Call-support demand returns'],
      ),
      'wwyd_support_access_disconnect': StoryShot(
        StoryAction.disconnect,
        'Connection ended',
        ['Remote cursor stopped', 'Trusted support helps recovery'],
      ),
      'wwyd_support_access_pay': StoryShot(
        StoryAction.payCaller,
        'Remote session active',
        ['Payment form opened', 'Stranger still controls cursor'],
      ),
    },
  ),
  'wwyd_social': DecisionStoryPlan(
    setting: StorySetting.courtyard,
    character: 1,
    opening: StoryShot(
      StoryAction.readChat,
      'Message from a friend’s account',
      ['“I need emergency money.”', '“Please do not call me.”'],
    ),
    message:
        '“I need money right now. Can you send it? Please do not call—I’m embarrassed.” The writing does not sound like your friend.',
    branches: {
      'wwyd_social_send': StoryShot(StoryAction.sendMoney, 'Payment sent', [
        'First payment completed',
        '“Can you send more?”',
      ]),
      'wwyd_social_call': StoryShot(
        StoryAction.friendCall,
        'Saved friend contact',
        ['Real friend answers', '“My account was taken over.”'],
      ),
      'wwyd_social_question': StoryShot(StoryAction.chatReply, 'Same chat', [
        'A familiar answer arrives',
        'Old messages contain the answer',
      ]),
    },
    endings: {
      'wwyd_social_send_stop': StoryShot(
        StoryAction.report,
        'Payment service',
        ['Further payment stopped', 'First payment reported—not refunded'],
      ),
      'wwyd_social_send_more': StoryShot(
        StoryAction.sendMore,
        'Payment service',
        ['Another payment sent', 'Requests keep coming'],
      ),
      'wwyd_social_call_report': StoryShot(
        StoryAction.warnFriends,
        'Direct messages',
        ['Account reported', 'Mutual friends warned'],
      ),
      'wwyd_social_call_argue': StoryShot(
        StoryAction.confrontChat,
        'Compromised chat',
        ['Messages being deleted', 'Other friends still contacted'],
      ),
      'wwyd_social_question_switch': StoryShot(
        StoryAction.friendCall,
        'Saved friend contact',
        ['Separate call connected', '“I did not ask for money.”'],
      ),
      'wwyd_social_question_pay': StoryShot(
        StoryAction.sendMoney,
        'Payment service',
        ['Payment sent', 'Compromised account still active'],
      ),
    },
  ),
  'wwyd_verify': DecisionStoryPlan(
    setting: StorySetting.dining,
    character: 2,
    opening: StoryShot(StoryAction.inspectId, 'Account verification message', [
      'Photo ID required today',
      'Upload through this message',
    ]),
    message:
        '“Your account needs a photo ID today. Use this upload link to verify.” There is no verification notice inside the app you normally use.',
    branches: {
      'wwyd_verify_upload': StoryShot(
        StoryAction.uploadId,
        'Message upload page',
        ['Front of ID received', 'Now send the back and a selfie'],
      ),
      'wwyd_verify_app': StoryShot(
        StoryAction.checkAccount,
        'Your usual account app',
        ['No verification notice', 'No account restriction'],
      ),
      'wwyd_verify_reply': StoryShot(
        StoryAction.chatReply,
        'Reply from the sender',
        ['“It is a hidden check.”', '“Send your ID before midnight.”'],
      ),
    },
    endings: {
      'wwyd_verify_upload_stop': StoryShot(
        StoryAction.reportExposure,
        'Official support',
        ['Further upload stopped', 'Shared ID reported; copy may remain'],
      ),
      'wwyd_verify_upload_finish': StoryShot(
        StoryAction.uploadMore,
        'Message upload page',
        ['Back of ID uploaded', 'Selfie uploaded too'],
      ),
      'wwyd_verify_app_report': StoryShot(
        StoryAction.report,
        'Official support',
        ['Message reported', 'No ID shared'],
      ),
      'wwyd_verify_app_reply': StoryShot(
        StoryAction.shareScreenshot,
        'Reply to sender',
        ['Account screenshot sent', 'Sender invents another excuse'],
      ),
      'wwyd_verify_reply_leave': StoryShot(
        StoryAction.checkAccount,
        'Your usual account app',
        ['Conversation ended', 'No ID request in the app'],
      ),
      'wwyd_verify_reply_comply': StoryShot(
        StoryAction.uploadId,
        'Message upload page',
        ['Private ID uploaded', 'Countdown keeps running'],
      ),
    },
  ),
};
