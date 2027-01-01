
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
