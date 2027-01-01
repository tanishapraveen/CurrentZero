import 'package:flutter/material.dart';

import 'foundation_lab.dart';

/// Four poses share one transparent image to avoid a fetch on each answer.
enum GuidePose { wave, read, hint, celebrate }

class ByteGuide extends StatelessWidget {
  const ByteGuide(this.pose, {this.size = 148, super.key});
  final GuidePose pose;
  final double size;

  @override
  Widget build(BuildContext context) => Semantics(
    image:true, label:'Byte the Cyber Cat',
    child: AnimatedSwitcher(
      duration: MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds:210),
      switchInCurve: Curves.easeOut, switchOutCurve: Curves.easeIn,
      transitionBuilder:(child, animation) => FadeTransition(
        opacity:animation,child:ScaleTransition(
          scale:Tween<double>(begin:.91,end:1).animate(animation),child:child)),
      child:SizedBox.square(
        key:ValueKey(pose),dimension:size,
        child:ClipRect(child:OverflowBox(
          alignment:Alignment(pose.index.isOdd ? 1 : -1, pose.index>=2 ? 1 : -1),
          minHeight:size*2,maxHeight:size*2,minWidth:size*2,maxWidth:size*2,
          child:Image(image:const ExactAssetImage('assets/home/byte-moods.webp'),
            width:size*2,height:size*2,excludeFromSemantics:true,filterQuality:FilterQuality.medium),
        )),
      ),
    ),
  );
}

typedef _Card = (IconData, String, String);
const _guides = <String, List<_Card>>{
  'phishing_basics': [
    (Icons.card_giftcard_rounded,'The hook','A real contest can make a fake prize feel believable. The tempting part is the hook.'),
    (Icons.lock_outline_rounded,'The request','A password can unlock an account. Even a familiar logo can be copied, so check what the message asks you to give up.'),
    (Icons.sports_esports_rounded,'A separate route','Open your own game app and check Rewards. You can investigate the prize without following the message.'),
  ],
  'social_engineering_basics': [
    (Icons.badge_outlined,'Who is speaking?','A display name like “School support” can borrow authority. It does not prove who sent the message.'),
    (Icons.schedule_rounded,'Why the hurry?','A deadline can crowd out careful thinking. Mentally remove the countdown and read the request again.'),
    (Icons.chat_outlined,'What do they want?','A request for a password is still risky tomorrow. A normal reminder can have a real deadline.'),
  ],
  'risk_vs_confidence': [
    (Icons.warning_amber_rounded,'Risk','Ask what you stand to lose if you act. Sending money or sharing a password could be costly.'),
    (Icons.fact_check_outlined,'Confidence','Ask how well the evidence supports your conclusion. A cropped message may hide who sent it.'),
    (Icons.tune_rounded,'Why they differ','A blurry photo of a payment request gives little evidence. A clearer photo can help you judge the sender without changing what you could lose.'),
  ],
  'safe_verification': [
    (Icons.forum_rounded,'A second message can be the same source','A person who sent a fake notice can also answer replies or a number listed in that notice.'),
    (Icons.contacts_rounded,'Choose your own route','Open a saved app, use an existing contact or find an official directory independently.'),
    (Icons.receipt_long_rounded,'Check the specific claim','Look for the matching order, charge or alert. If details disagree, stop and talk to trusted support.'),
  ],
  'password_account_security': [
    (Icons.key_rounded,'One key, several doors','Reusing a password connects accounts. A leak at one service could expose others that use the same secret.'),
    (Icons.mail_rounded,'Why email matters','Password resets often arrive by email. Someone with access to the inbox could try to reset other accounts.'),
    (Icons.lock_rounded,'A better setup','Use a password manager to generate and store a different long, random password for each service. Turn on MFA where available.'),
  ],
  'mfa_basics': [
    (Icons.fingerprint,'Three kinds of proof','A password is something you know. A security key is something you have. A fingerprint is something you are.'),
    (Icons.phonelink_lock_rounded,'Why two factors help','A stolen password by itself is less useful when signing in also requires a separate physical key.'),
    (Icons.notifications_active_rounded,'The approval is a decision','Only approve a request you initiated and recognize. Deny surprise prompts and check the account yourself. Never read a code to a caller.'),
  ],
  'personal_information_safety': [
    (Icons.location_on_outlined,'Details add up','A location in one post and a regular time in another could reveal where to find you.'),
    (Icons.people_alt_outlined,'Check the audience','A public post can travel beyond your friends. Someone can save or forward a copy.'),
    (Icons.filter_alt_outlined,'Keep what matters','Ask who needs a detail and why. Share only what the task requires through a channel you trust.'),
  ],
};

Future<void> openGuide(BuildContext context, String lessonId) => showDialog<void>(
  context:context,
  builder:(ctx) => Dialog(
    insetPadding:const EdgeInsets.all(16),backgroundColor:lessonPanel,
    child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:550),
      child:SingleChildScrollView(
        padding:const EdgeInsets.all(22),
        child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
          Row(children:[
            const Expanded(child:Text('Learn with Byte',style:lessonTitle)),
            IconButton(tooltip:'Close guide',onPressed:()=>Navigator.pop(ctx),icon:const Icon(Icons.close_rounded)),
          ]),
          const Center(child:ByteGuide(GuidePose.read,size:114)),
          for(final card in _guides[lessonId]!) ...[
            const SizedBox(height:19),
            lessonLabel(card.$2,card.$1),
            const SizedBox(height:7),Text(card.$3,style:lessonBody.copyWith(color:lessonSoft)),
          ],
          const SizedBox(height:24),
          FilledButton(key:const Key('guide-return'),onPressed:()=>Navigator.pop(ctx),
            child:const Text('Back to the case',style:TextStyle(fontSize:17))),
        ]),
      ),
    ),
  ),
);
