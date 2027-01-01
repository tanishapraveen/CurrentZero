import 'package:flutter/material.dart';

import '../domain/foundation_draft.dart';
import 'case_plans.dart';

const lessonInk = Color(0xff081323);
const lessonPanel = Color(0xff13243c);
const lessonSoft = Color(0xffc2d1e6);
const lessonBlue = Color(0xff8bc5ff);
const lessonMint = Color(0xff79e7be);
const lessonRose = Color(0xffffa7bd);
const lessonGold = Color(0xffffd47b);
const lessonBody = TextStyle(color:Colors.white,fontSize:17,height:1.38);
const lessonTitle = TextStyle(color:Colors.white,fontWeight:FontWeight.w700,fontSize:21,height:1.22);
const _gap = SizedBox(height:11);
const _space = SizedBox(height:18);

Widget lessonLabel(String label,IconData icon) => Row(children:[
  Icon(icon,color:lessonBlue,size:25),
  const SizedBox(width:12),
  Expanded(child:Text(label,style:lessonTitle)),
]);

class LessonPanel extends StatelessWidget {
  const LessonPanel(this.children,{super.key});
  final List<Widget> children;
  @override
  Widget build(BuildContext context) => Container(
    decoration:BoxDecoration(color:lessonPanel,borderRadius:BorderRadius.circular(24),
      border:Border.all(color:const Color(0xff324969))),
    padding:EdgeInsets.all(MediaQuery.sizeOf(context).width<520 ? 15 : 23),
    child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:children),
  );
}

class LessonButton extends StatelessWidget {
  const LessonButton(this.label,this.icon,this.action,{
    this.picked=false,this.tint=lessonBlue,this.solid=false,this.detail,super.key,
  });
  final String label;
  final IconData icon;
  final VoidCallback? action;
  final bool picked;
  final bool solid;
  final Color tint;
  final String? detail;

  @override
  Widget build(BuildContext context) => Semantics(
    selected:picked,button:true,enabled:action!=null,
    child:Material(
      color:solid ? tint : picked ? Color.alphaBlend(tint.withValues(alpha:.14),lessonPanel) : const Color(0xff1a304e),
      shape:RoundedRectangleBorder(
        borderRadius:BorderRadius.circular(16),
        side:BorderSide(width:1.4,color:solid || picked ? tint : const Color(0xff3e5776))),
      child:InkWell(
        borderRadius:BorderRadius.circular(16),onTap:action,
        hoverColor:lessonBlue.withValues(alpha:.13),
        child:Padding(
          padding:const EdgeInsets.symmetric(horizontal:13,vertical:15),
          child:Row(children:[
            Icon(icon,size:22,color:solid ? lessonInk : tint),
            const SizedBox(width:11),
            Expanded(child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
              Text(label,style:lessonBody.copyWith(fontWeight:solid || picked ? FontWeight.bold : FontWeight.w500,
                color:solid ? lessonInk : picked ? tint : Colors.white)),
              if(detail != null) ...[
                const SizedBox(height:4),
                Text(detail!,style:lessonBody.copyWith(color:lessonSoft,fontSize:16)),
              ],
            ])),
          ]),
        ),
      ),
    ),
  );
}

class FoundationLab extends StatelessWidget {
  const FoundationLab({required this.lab,required this.draft,required this.done,
    required this.changed,required this.solve,super.key});
  final Lab lab;
  final FoundationDraft draft;
  final bool done;
  final VoidCallback changed;
  final VoidCallback solve;

  void _update({String? hint,bool finish=false}) {
    draft.hint=hint;
    if (finish) {
      solve();
    } else {
      changed();
    }
  }

  Widget _note(String value,{Color color=lessonSoft}) =>
      Text(value,style:lessonBody.copyWith(color:color));

  Widget _button(String id,String label,IconData icon,VoidCallback? action,
      {bool picked=false,Color tint=lessonBlue,String? detail,bool solid=false}) =>
      LessonButton(label,icon,done ? null : action,key:Key('lab-$id'),
        picked:picked,tint:tint,detail:detail,solid:solid);

  @override
  Widget build(BuildContext context) => LessonPanel([
    ...switch(lab) {
      Lab.reveal=>_reveal(),
      Lab.evidence=>_evidence(context),
      Lab.meters=>_meters(),
      Lab.delivery=>_delivery(),
      Lab.sources || Lab.factors=>_match(context),
      Lab.vault=>_keys(),
      Lab.recovery=>_order(),
      Lab.prompts=>_prompts(),
      Lab.profile=>_profile(),
      Lab.club=>_club(),
    },
    if(draft.hint case final hint?) ...[
      _space, Semantics(liveRegion:true,child:_note(hint,color:lessonGold)),
    ],
  ]);

  List<Widget> _reveal() => [
    lessonLabel('Sam · New number',Icons.chat_bubble_outline_rounded),
    _gap,_note('“I lost my wallet. Can you send me 60 dollars right now?”'),_space,
    for(int i=0;i<2;i++) ...[
      if(i==1) _gap,
      _button('reveal-$i',i==0 ? 'Risk' : 'Confidence',
        i==0 ? Icons.shield_outlined : Icons.search_rounded,
        draft.picked.contains(i) ? null : (){
          draft.picked.add(i);
          _update(finish:draft.picked.length==2);
        },picked:draft.picked.contains(i),tint:i==0 ? lessonRose : lessonBlue,
        detail:!draft.picked.contains(i) ? 'Tap to reveal' : i==0
          ? 'High · If this isn’t Sam, you could lose the money.'
          : 'Low · A name alone gives little evidence about the sender.'),
    ],
  ];

  Widget _bar(BuildContext context,String label,bool high,Color color) => Column(children:[
    Row(children:[
      Expanded(child:Text(label,style:lessonBody)),const SizedBox(width:8),
      Text(high ? 'High' : 'Low',style:lessonBody.copyWith(color:color,fontWeight:FontWeight.bold)),
    ]),
    const SizedBox(height:8),
    TweenAnimationBuilder<double>(
      duration:MediaQuery.disableAnimationsOf(context) ? Duration.zero : const Duration(milliseconds:420),
      tween:Tween<double>(end:high ? .91 : .2),
      builder:(context,value,child)=>LinearProgressIndicator(
        value:value,color:color,backgroundColor:const Color(0xff334966),minHeight:11,borderRadius:BorderRadius.circular(12)),
    ),
  ]);

  List<Widget> _evidence(BuildContext context) => [
    lessonLabel('Send money to this number?',Icons.payments_outlined),_space,
    _bar(context,'Risk',true,lessonRose),_space,
    _bar(context,'Confidence',done,lessonBlue),_space,
    if(!done) _button('call','Call Sam’s saved number',Icons.phone_outlined,
      ()=>_update(finish:true),solid:true)
    else _button('reply','Sam · Saved contact',Icons.phone_in_talk_rounded,null,
      picked:true,tint:lessonMint,detail:'“I didn’t send that text. I have my wallet.”'),
  ];

  List<Widget> _meters() => [
    lessonLabel('Password request',Icons.key_rounded),
    for(int i=0;i<2;i++) ...[
      _space,
      _note(i==0 ? 'Risk of sharing the password' : 'Confidence about the sender'),
      _gap,
      Row(children:[
        for(int j=0;j<2;j++) ...[
          if(j==1) const SizedBox(width:8),
          Expanded(child:_button('meter-$i-$j',j==0 ? 'Low' : 'High',
            j==0 ? Icons.south_rounded : Icons.north_rounded,(){
            if(i==0) {draft.risk=j;} else {draft.confidence=j;}
            _update();
          },picked:(i==0 ? draft.risk : draft.confidence)==j,tint:i==0 ? lessonRose : lessonBlue)),
        ],
      ]),
    ],
    if(!done) ...[
      _space,
      _button('check','Check readings',Icons.done_rounded,(){
        if(draft.risk==null || draft.confidence==null) {
          _update(hint:'Choose one level for each reading.');
        } else if(draft.risk!=1) {
          _update(hint:'What could happen if a stranger accessed your bank account?');
        } else if(draft.confidence!=0) {
          _update(hint:'Look at what the crop leaves out. Can you tell who actually sent it?');
        } else {
          _update(finish:true);
        }
      },solid:true),
    ],
  ];

  List<Widget> _delivery() => [
    lessonLabel(['Messages','Home screen','Parcel app','My orders'][draft.stage],Icons.phone_iphone_rounded),
    _space,
    if(draft.stage==0) ...[
      _note('“Delivery delayed. Pay a small fee today to release your parcel.”'),
      _space,
      _button('link','Pay delivery fee',Icons.link_rounded,()=>
        _update(hint:'This link came from the sender. Leave Messages to find another way to check.')),
      _gap,
      _button('exit','Go to home screen',Icons.home_outlined,(){draft.stage=1;_update();}),
    ] else if (draft.stage==1) ...[
      _button('messages','Messages',Icons.sms_outlined,(){draft.stage=0;_update();}),_gap,
      _button('parcel','Parcel app',Icons.inventory_2_outlined,(){draft.stage=2;_update();}),
    ] else if (draft.stage==2) ...[
      _button('orders','My orders',Icons.local_shipping_outlined,(){draft.stage=3;_update(finish:true);}),
      _gap,_button('back','Go to home screen',Icons.home_outlined,(){draft.stage=1;_update();}),
    ] else _button('result','Out for delivery',Icons.local_shipping_rounded,null,
        picked:true,tint:lessonMint,detail:'Arriving today · No payment due'),
  ];

  List<Widget> _match(BuildContext context) {
    final factors = lab==Lab.factors;
    final left = factors ? ['Password','Security key','Fingerprint'] :
      ['Bank fee','School alert','Late parcel'];
    final right = factors ? ['Something you are','Something you know','Something you have'] :
      ['Order history','Bank app','School portal'];
    const pairs=[1,2,0];
    const notes=['A password is something you remember.','A security key is a physical object.','A fingerprint is a physical trait.'];
    final stacked=MediaQuery.sizeOf(context).width<540 || MediaQuery.textScalerOf(context).scale(16)>21;
    Widget choices(bool source) => Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
      _note(source ? factors ? 'Example' : 'Message' : factors ? 'Type of proof' : 'Trusted source'),
      for(int i=0;i<3;i++) ...[
        _gap,
        Builder(builder:(ctx) {
          final id=source ? i : pairs.indexOf(i);
          final matched=draft.picked.contains(id);
          final selected=source && draft.selected==id;
          return _button(source ? 'left-$i' : 'right-$i',source ? left[i] : right[i],
            matched ? Icons.check_circle_rounded : selected ? Icons.adjust_rounded : Icons.circle_outlined,
            matched ? null : () {
              if(source) {
                draft.selected=i;
                _update();
              } else if(draft.selected==null) {
                _update(hint:factors ? 'Select an example first.' : 'Select a message first.');
              } else if(id!=draft.selected) {
                _update(hint:factors ? notes[draft.selected!] : 'Who keeps the original record for that message?');
              } else {
                draft.picked.add(id);
                draft.selected=null;
                _update(finish:draft.picked.length==3);
              }
            },picked:selected || matched,tint:matched ? lessonMint : lessonBlue,
            detail:!source && matched ? left[id] : null);
        }),
      ],
    ]);
    return [
      lessonLabel('${draft.picked.length} of 3 matched',Icons.link_rounded),_space,
      if(stacked) ...[choices(true),_space,choices(false)]
      else Row(crossAxisAlignment:CrossAxisAlignment.start,children:[
        Expanded(child:choices(true)),const SizedBox(width:11),Expanded(child:choices(false)),
      ]),
    ];
  }


  List<Widget> _keys() {
    const names=['Email','Game','Photos'];
    const colors=[lessonBlue,lessonGold,lessonMint];
    final tested = draft.stage>0;
    return [
      lessonLabel('Practice vault', Icons.lock_rounded),
      _gap,
      _note(!tested ? 'One shared key · Three accounts' : done
          ? 'Old key · No accounts opened'
          : draft.picked.length==3 ? 'Three new keys. Try the old key again.'
          : 'Tap each exposed account to generate a unique key.'),
      _gap,
      for (int i=0;i<3;i++) ...[
        _button('key-$i',names[i],draft.picked.contains(i) ? Icons.lock_rounded
            : tested ? Icons.lock_open_rounded : Icons.key_rounded,
          !tested || draft.picked.contains(i) ? null : () {draft.picked.add(i);_update();},
          picked:tested, tint:draft.picked.contains(i) ? colors[i] : tested ? lessonRose : lessonSoft,
          detail:draft.picked.contains(i) ? 'Unique key ${i+1}' : tested ? 'Exposed · Replace shared key' : 'Shared key'),
        _gap,
      ],
      if (!tested) _button('test','Test the leaked key',Icons.vpn_key_rounded,(){
        draft.stage=1;_update();
      },solid:true)
      else if (!done && draft.picked.length==3)
        _button('retest','Test the old key again',Icons.replay_rounded,(){
          draft.stage=2;_update(finish:true);
        },solid:true),
    ];
  }

  List<Widget> _order() {
    const steps = ['Review recent activity','Give the game a unique password','Secure email through its official app'];
    const sequence = [2,1,0];
    final ready = draft.picked.length;
    return [
      lessonLabel('Recovery plan',Icons.checklist_rounded),_gap,
      for(final i in [...draft.picked,...[0,1,2].where((i)=>!draft.picked.contains(i))]) ...[
        _gap,
        _button('order-$i',draft.picked.contains(i)
            ? '${sequence.indexOf(i)+1}.  ${steps[i]}' : steps[i],
          draft.picked.contains(i) ? Icons.done_rounded : Icons.add_circle_outline_rounded,
          draft.picked.contains(i) ? null : () {
            if(i!=sequence[ready]) {
              _update(hint:ready==0 ? 'Which account can reset the other password?' :
                'The game still accepts a leaked password. Close that gap before reviewing activity.');
              return;
            }
            draft.picked.add(i);
            _update(finish:draft.picked.length==3);
          },picked:draft.picked.contains(i),tint:draft.picked.contains(i) ? lessonMint : lessonBlue),
      ],
    ];
  }

  List<Widget> _prompts() {
    final expected = draft.stage==0;
    return [
      lessonLabel(expected ? '1 of 2 · At your laptop' : '2 of 2 · An hour later', Icons.phonelink_lock_rounded),
      _gap,
      _note(expected ? 'You just signed in on your laptop. The app shows 42. The device, time and number all match.'
          : 'You’re away from the computer. You haven’t tried to sign in again.'),
      _space, Container(
        decoration:BoxDecoration(color:const Color(0xffe8f2ff),borderRadius:BorderRadius.circular(17)),
        padding:const EdgeInsets.all(18),
        child:Column(children:[
          Text(expected ? 'Approve your laptop sign-in?' : 'Approve a new tablet sign-in?',
            style:lessonBody.copyWith(color:lessonInk,fontWeight:FontWeight.bold),textAlign:TextAlign.center),
          const SizedBox(height:10),
          Text(expected ? '42' : '68',style:const TextStyle(fontWeight:FontWeight.w800,fontSize:34,
              color:Color(0xff1555a2),letterSpacing:4)),
        ]),
      ),_gap,
      if (!done) ...[
        _button('approve','Approve',Icons.check_circle_outline_rounded,(){
          if (!expected) {
            _update(hint:'You didn’t start this login. Approving would let that tablet in.');
          } else {
            draft.stage=1;
            _update();
          }
        },tint:lessonBlue),
        _gap,
        _button('deny','Deny',Icons.block_rounded,(){
          if (expected) {
            _update(hint:'Denying is safe if you’re unsure. To finish this practice login, match the device, time and number.');
          } else {
            _update(finish:true);
          }
        },tint:lessonRose),
      ] else _button('denied','Unexpected sign-in blocked',Icons.verified_user_rounded,null,picked:true,tint:lessonMint),
    ];
  }

  List<Widget> _profile() {
    const lines=['Just finished my first mural!','Meet me at the East Gate entrance.','I’m there alone every Friday at 4.'];
    return [
      lessonLabel('Jo’s post · Public',Icons.public_rounded), _space,
      for(int i=0;i<lines.length;i++) ...[
        _button('hide-$i',draft.picked.contains(i) ? 'Hidden from the post' : lines[i],
          draft.picked.contains(i) ? Icons.visibility_off_rounded : Icons.visibility_outlined,
          () {
            if (!draft.picked.add(i)) draft.picked.remove(i);
            _update();
          },picked:draft.picked.contains(i),tint:draft.picked.contains(i) ? lessonMint : lessonBlue),
        _gap,
      ],
      if (!done) _button('preview','Check the public version',Icons.preview_rounded,(){
        if(draft.picked.contains(0)) {
          _update(hint:'Keep the mural news. Tap the first hidden line to bring it back.');
        } else if(!draft.picked.contains(1)) {
          _update(hint:'A stranger can still see the exact entrance. Hide that line.');
        } else if(!draft.picked.contains(2)) {
          _update(hint:'A stranger can still predict when Jo will be alone. Hide the routine.');
        } else {
          _update(finish:true);
        }
      },solid:true),
    ];
  }

  List<Widget> _club() => [
    lessonLabel(['Club registration','Verify the organizer','Art club advisor','Report sent'][draft.stage],
        [Icons.assignment_outlined,Icons.contacts_outlined,Icons.school_rounded,Icons.verified_rounded][draft.stage]),
    _gap,
    if (draft.stage==0) ...[
      _note('“Art club applications close today. Complete all fields to reserve a spot.”'),
      _space,
      _button('inspect','Inspect requested fields',Icons.search_rounded,(){
        draft.picked.add(0);_update();
      },picked:draft.picked.contains(0),detail:draft.picked.contains(0) ?
          'Display name, government ID number and a photo of the ID.' : null),
      _gap,
      if (draft.picked.contains(0)) ...[
        _button('continue','Check with the advisor',Icons.contact_page_rounded,(){
          draft.stage=1;_update();
        }),
        _gap,
      ],
      _button('submit','Start filling out the form', Icons.edit_rounded,
        () => _update(hint:'The form would collect personal information. Inspect the fields and verify the request first.')),
    ] else if (draft.stage==1) ...[
      _note('Where will you find the advisor’s contact details?'), _space,
      _button('form','Help chat on this form',Icons.chat_rounded,(){
        draft.picked.add(1);_update(hint:'Whoever made the form could also run this chat. Find a separate contact.');
      },detail:draft.picked.contains(1) ? '“Of course this is official. Upload the ID now.”' : null),
      _gap,_button('directory','School directory', Icons.school_rounded,(){draft.stage=2;_update();}),
    ] else if (draft.stage==2) ...[
      const Text('“That form isn’t ours. Sign up through the school portal with just a display name.”',style:lessonBody),
      _space,
      _button('forward','Forward the form to friends',Icons.share_rounded,
        () => _update(hint:'Forwarding the form puts more people at risk. Use the report option instead.')),
      _gap,
      _button('report','Report the form and close it',Icons.flag_rounded,(){
        draft.stage=3;_update(finish:true);
      }),
    ] else _note('Form closed · No information shared',color:lessonMint),
  ];
}
