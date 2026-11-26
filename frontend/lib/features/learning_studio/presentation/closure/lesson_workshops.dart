import 'package:flutter/material.dart';

import '../../../../core/design_system/design_tokens.dart';
import 'lesson_scenes.dart';

/// Each workshop has its own state changes. None collects learner-entered data
/// or turns its toy illustration into a detector result.
class LessonWorkshop extends StatefulWidget {
  const LessonWorkshop({
    required this.lessonId,
    required this.onExplored,
    super.key,
  });
  final String lessonId;
  final VoidCallback onExplored;

  @override
  State<LessonWorkshop> createState() => _LessonWorkshopState();
}

class _LessonWorkshopState extends State<LessonWorkshop> {
  final Set<String> _seen = {};
  String? _selected;
  bool _reported = false;
  int _journey = 0;
  final List<String> _helpOrder = [];
  String? _helpFeedback;

  void _choose(String value, {List<String> required = const []}) {
    setState(() {
      _selected = value;
      _seen.add(value);
    });
    if (!_reported && required.every(_seen.contains)) {
      _reported = true;
      widget.onExplored();
    }
  }

  @override
  Widget build(BuildContext context) => switch (widget.lessonId) {
    'phishing_basics' => _prize(),
    'risk_vs_confidence' => _curtains(),
    'safe_verification' => _routes(),
    'password_account_security' => _keys(),
    'personal_information_safety' => _bag(),
    'lookalike_domains' => _signboards(),
    'urgency_and_pressure' => _clock(),
    'credential_requests' => _code(),
    'payment_scams' => _gift(),
    'delivery_scams' => _desk(),
    'message_impersonation' => _badges(),
    'screenshot_scams' => _editor(),
    'domain_structure' => _building(),
    'homoglyphs_idn' => _letters(),
    'redirect_concepts' => _redirect(),
    'network_security' => _network(),
    'incident_response_basics' => _help(),
    _ => const Text('This activity is not available.'),
  };

  Widget _prize() {
    const details = {
      'bait':
          'The prize is the bait: it makes Maya interested. A prize promise alone does not prove who sent the message.',
      'button':
          'The button chooses where Maya goes. It might open a pretend sign-in page instead of the real game.',
      'secret':
          'The password is what the sender wants. Sharing it could let someone enter Maya’s game account.',
    };
    return _column([
      LessonMotionScene(
        scene: TeachingScene.message,
        changed: _seen.length == 3,
        description: _seen.length == 3
            ? 'Maya pauses before sharing her secret. The prize stays unverified.'
            : 'A prize message reaches Maya’s tablet. She has not given away anything.',
      ),
      _surface('MESSAGE TO MAYA', [
        _region(
          'bait',
          'You won a game prize!',
          Icons.card_giftcard,
          () => _choose('bait', required: details.keys.toList()),
        ),
        _region(
          'button',
          'Use this button to claim it',
          Icons.ads_click,
          () => _choose('button', required: details.keys.toList()),
        ),
        _region(
          'secret',
          'Enter your game password',
          Icons.key,
          () => _choose('secret', required: details.keys.toList()),
        ),
      ]),
      _feedback(
        details[_selected] ??
            'Open each line. What catches attention, what asks for action, and what could be lost?',
      ),
    ]);
  }

  Widget _curtains() {
    final open = _selected == 'clear';
    return _column([
      _surface('PRETEND SCHOOL POSTER', [
        const Icon(Icons.campaign, size: 48, color: AppColors.learning),
        Text(
          open
              ? 'Pay a new fee using this code. No organizer is named.'
              : 'Pay a new fee … [the rest is covered]',
          style: const TextStyle(fontSize: 21),
        ),
        _rowChoices(
          [
            ('covered', 'Cover part of it', Icons.visibility_off),
            ('clear', 'Reveal the whole poster', Icons.visibility),
          ],
          required: const ['covered', 'clear'],
        ),
      ]),
      _surface('RISK · What could go wrong?', [
        const Icon(Icons.payments_outlined, color: AppColors.caution, size: 34),
        const Text(
          'Sending money to the wrong person could cause a loss. The payment request still needs checking.',
        ),
      ]),
      _surface('CONFIDENCE · How much can we see?', [
        Icon(
          open ? Icons.visibility : Icons.visibility_off,
          color: AppColors.action,
          size: 34,
        ),
        Text(
          open
              ? 'More of the message is visible. We can describe its request more clearly, but we still do not know who posted it.'
              : 'Part of the message is missing. We have less evidence for any conclusion.',
        ),
      ]),
      _feedback(
        'More visible detail can support an explanation. It does not prove that paying is a good idea. These are teaching cards, not detector scores.',
      ),
    ]);
  }

  Widget _routes() {
    final independent = _selected == 'known';
    return _column([
      _surface('START: “ART CLUB PAYMENT FAILED”', [
        const Icon(Icons.mail_outline, size: 42, color: AppColors.learning),
        const Text('Which route controls where Maya ends up? Trace both.'),
        _rowChoices(
          [
            ('message', 'Trace the message button', Icons.touch_app),
            ('known', 'Open the saved school app', Icons.school),
          ],
          required: const ['message', 'known'],
        ),
      ]),
      if (_selected != null) ...[
        _trail(
          independent
              ? [
                  'Maya closes the message',
                  'She opens her usual school app',
                  'She asks the real club organizer',
                ]
              : [
                  'Maya uses the new button',
                  'The message chooses the website',
                  'The site asks for payment',
                ],
        ),
        _feedback(
          independent
              ? 'Maya started from a route she already knew. The new message did not choose her contact or destination.'
              : 'The button might be real or fake. Asking that same page to prove itself is not an independent check.',
        ),
      ],
    ]);
  }

  Widget _keys() {
    final separate = _selected == 'different';
    final tried = _selected != null;
    return _column([
      _surface('ONE GAME PASSWORD WAS COPIED', [
        const Icon(Icons.key, size: 54, color: AppColors.caution),
        const Text('Compare the two setups. Each door is a pretend account.'),
        _rowChoices(
          [
            ('same', 'Try one reused password', Icons.copy),
            ('different', 'Try separate passwords', Icons.key_outlined),
          ],
          required: const ['same', 'different'],
        ),
      ]),
      Wrap(
        spacing: 12,
        runSpacing: 12,
        children: [
          for (var i = 0; i < 3; i++)
            SizedBox(
              width: 160,
              child: _surface(['Game', 'Email', 'Photos'][i], [
                AnimatedSwitcher(
                  duration: AppMotion.duration(
                    context,
                    const Duration(milliseconds: 700),
                  ),
                  child: Icon(
                    tried && (!separate || i == 0)
                        ? Icons.lock_open
                        : Icons.lock,
                    key: ValueKey('$separate-$tried-$i'),
                    size: 50,
                    color: tried && (!separate || i == 0)
                        ? AppColors.caution
                        : AppColors.protective,
                  ),
                ),
                Text(
                  !tried
                      ? 'Ready to try the key'
                      : (!separate || i == 0)
                      ? 'Copied key fits'
                      : 'Copied key does not fit',
                ),
              ]),
            ),
        ],
      ),
      _feedback(
        !tried
            ? 'Choose a setup to test the copied game key.'
            : separate
            ? 'Only the game door opens in this example. Separate passwords keep this one stolen key from opening the other two accounts.'
            : 'The same key opens all three doors. A leak from one service can put other accounts at risk when the password is reused.',
      ),
    ]);
  }

  Widget _bag() {
    const cards = [
      ('name', 'First name', Icons.badge_outlined),
      ('activity', 'Drawing or painting?', Icons.brush),
      ('address', 'Home address', Icons.home_outlined),
      ('alone', 'When I am home alone', Icons.schedule),
    ];
    const replies = {
      'name':
          'After a teacher checks this real club form, a first name can help the teacher know who is joining.',
      'activity':
          'An activity choice helps the teacher prepare supplies. It fits this form’s purpose.',
      'address':
          'This drawing-club form does not need a home address. Leave it out and ask the teacher why it was requested.',
      'alone':
          'This is private information about your safety. A club form does not need it. Check the request with the real organizer.',
    };
    return _column([
      _surface('CLUB BAG · checked by the teacher first', [
        const Icon(
          Icons.backpack_outlined,
          size: 65,
          color: AppColors.learning,
        ),
        Text(
          'Packed: ${_seen.contains('name') ? 'first name' : '…'}${_seen.contains('activity') ? ' + activity choice' : ''}',
        ),
        _rowChoices(cards, required: cards.map((x) => x.$1).toList()),
      ]),
      _feedback(
        replies[_selected] ??
            'Open each sample card. We will pack only what this club needs.',
      ),
      if (_seen.contains('address') || _seen.contains('alone'))
        const Text(
          'Kept private: home address and home-alone times. Nothing is submitted.',
        ),
    ]);
  }

  Widget _signboards() {
    const samples = [
      ('known', 'library.example.org', 'example.org'),
      (
        'disguise',
        'library.example.org.check-now.invalid',
        'check-now.invalid',
      ),
      ('page', 'check-now.invalid/library', 'check-now.invalid'),
    ];
    return _column([
      const Text(
        'The fictional library’s known main website name is example.org.',
      ),
      for (final sample in samples)
        _surface('ADDRESS SIGNBOARD', [
          const Icon(
            Icons.signpost_outlined,
            size: 34,
            color: AppColors.action,
          ),
          SelectableText(sample.$2, style: const TextStyle(fontSize: 19)),
          _region(
            sample.$1,
            'Lift this signboard',
            Icons.manage_search,
            () =>
                _choose(sample.$1, required: samples.map((x) => x.$1).toList()),
          ),
          if (_seen.contains(sample.$1)) ...[
            Text(
              'Main website name: ${sample.$3}',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            Text(
              sample.$1 == 'known'
                  ? 'The name matches this fictional library. That alone still cannot guarantee a page is harmless.'
                  : 'The library wording is a disguise here. This is a different main website name.',
            ),
          ],
        ]),
      _feedback(
        'Extra words before the main name, or after a slash, do not turn a different website into the library.',
      ),
    ]);
  }

  Widget _clock() {
    final paused = _seen.contains('pause');
    return _column([
      _surface('“YOUR GAME CLOSES IN FIVE MINUTES!”', [
        SizedBox(
          height: 130,
          child: Center(
            child: TweenAnimationBuilder<double>(
              key: ValueKey(paused),
              tween: Tween(begin: 0, end: paused ? 0 : 1),
              duration: AppMotion.duration(context, const Duration(seconds: 5)),
              builder: (context, t, _) => Transform.rotate(
                angle: t * 1.8,
                child: Icon(
                  paused ? Icons.pause_circle_outline : Icons.timer_outlined,
                  size: 96,
                  color: paused ? AppColors.protective : AppColors.caution,
                ),
              ),
            ),
          ),
        ),
        const Text(
          'Pretend deadline. Your lesson has no countdown or speed score.',
        ),
        _region(
          'pause',
          'Take a breath',
          Icons.pause,
          () => _choose('pause', required: const ['pause', 'inspect']),
        ),
        if (paused)
          _region(
            'inspect',
            'What do we still need to check?',
            Icons.search,
            () => _choose('inspect', required: const ['pause', 'inspect']),
          ),
      ]),
      _feedback(
        _seen.contains('inspect')
            ? 'We still do not know who sent it or where the button goes. Stopping the rush creates time to open the real game app and check the account.'
            : paused
            ? 'Maya can stop and think. The message’s claim is still unproven; pausing does not confirm or fix it.'
            : 'The moving clock tries to grab attention. Use “Take a breath” whenever you are ready.',
      ),
    ]);
  }

  Widget _code() {
    final shared = _selected == 'chat';
    return _column([
      _surface('PRETEND SIGN-IN CODE: ● ● ● ●', [
        const Text(
          'Compare both routes. The dots are a prop, not a working code.',
        ),
        _rowChoices(
          [
            ('own', 'Maya’s own sign-in in the real app', Icons.phone_android),
            ('chat', 'A person asking in chat', Icons.chat_bubble_outline),
          ],
          required: const ['own', 'chat'],
        ),
      ]),
      if (_selected != null)
        LessonMotionScene(
          scene: TeachingScene.code,
          changed: shared,
          description: shared
              ? 'The shared code reaches someone else. They may use it to finish their sign-in to Maya’s account.'
              : 'Maya enters the code in the real app for a sign-in she started. She does not send it to another person.',
        ),
      _feedback(
        _selected == null
            ? 'Where does the code go? Open both routes.'
            : shared
            ? 'A code can unlock access while it still works. Being temporary does not make it okay to share.'
            : 'This is the intended use: her own sign-in, in the real app. An unexpected request is different.',
      ),
    ]);
  }

  Widget _gift() {
    final flipped = _seen.contains('flip');
    final sent = _seen.contains('send');
    return _column([
      _surface(
        flipped ? 'BACK OF THE PRETEND GIFT CARD' : 'A PRETEND GIFT CARD',
        [
          Icon(
            flipped ? Icons.qr_code_2 : Icons.card_giftcard,
            size: 72,
            color: AppColors.learning,
          ),
          Text(
            flipped
                ? 'Secret code: [practice picture only]'
                : 'Gift value: 20 pretend coins',
          ),
          if (!flipped)
            _region(
              'flip',
              'Turn the card over',
              Icons.flip,
              () => _choose('flip', required: const ['flip', 'send']),
            )
          else
            _region(
              'send',
              'Show what sending the code could do',
              Icons.forward_to_inbox,
              () => _choose('send', required: const ['flip', 'send']),
            ),
        ],
      ),
      if (sent)
        LessonMotionScene(
          scene: TeachingScene.gift,
          changed: true,
          description:
              'The code lets another person spend the card’s value. Maya still holds the card, but its money may be gone.',
        ),
      _feedback(
        sent
            ? 'The useful part is the spendable code, not who is holding the plastic. Do not send it to a stranger to claim a prize.'
            : flipped
            ? 'This code can be used to spend the value. A picture of the code can give that power away.'
            : 'Gift cards can be real gifts. The warning is an unexpected demand to send the secret code.',
      ),
    ]);
  }

  Widget _desk() {
    const details = {
      'text':
          'The text claims the address is missing and asks for a fee. It could have been sent to many people; it does not prove it knows Maya’s order.',
      'order':
          'The order in the known shop app shows a book on its way. That is a separate source, reached without the message link.',
      'parcel':
          'Maya expecting a book makes the text feel believable. It still does not connect this sender to her actual order.',
    };
    return _column([
      LessonMotionScene(
        scene: TeachingScene.parcel,
        changed: _seen.contains('order'),
        description:
            'Maya is expecting a book. A real order and a new delivery text can exist at the same time without coming from the same sender.',
      ),
      _surface('MAYA’S ORDER DESK', [
        _rowChoices([
          ('text', 'New text: pay a small fee', Icons.sms_outlined),
          ('order', 'Known shop app: book on its way', Icons.receipt_long),
          ('parcel', 'The book Maya expects', Icons.inventory_2_outlined),
        ], required: details.keys.toList()),
      ]),
      _feedback(
        details[_selected] ??
            'Inspect all three desk items. Which one did Maya reach independently?',
      ),
    ]);
  }

  Widget _badges() => _column([
    const Text('Two messages can wear the same copied name and picture.'),
    for (final id in ['first', 'second'])
      _surface('COACH · “PLEASE BUY GIFT CARDS”', [
        const CircleAvatar(
          radius: 29,
          child: Icon(Icons.sports_soccer, size: 34),
        ),
        _region(
          id,
          'Inspect ${id == 'first' ? 'first' : 'second'} name badge',
          Icons.badge,
          () => _choose(id, required: const ['first', 'second', 'call']),
        ),
        if (_seen.contains(id))
          Text(
            id == 'first'
                ? 'This name is text a sender can choose. It is a claim, not an identity check.'
                : 'The same image can be copied. Even a familiar picture does not prove this is Coach.',
          ),
      ]),
    _region(
      'call',
      'Use Coach’s already-saved number',
      Icons.contacts_outlined,
      () => _choose('call', required: const ['first', 'second', 'call']),
    ),
    if (_seen.contains('call'))
      _feedback(
        'The real coach says they sent no gift-card request. Maya checked through a contact she had before the new message.',
      ),
  ]);

  Widget _editor() {
    final edited = _seen.contains('edit');
    return _column([
      _surface('PICTURE EDITOR · PRETEND SCREENSHOT', [
        const Icon(Icons.crop_original, size: 45, color: AppColors.learning),
        AnimatedSwitcher(
          duration: AppMotion.duration(
            context,
            const Duration(milliseconds: 600),
          ),
          child: Text(
            edited ? 'PAID ✓' : 'NOT PAID',
            key: ValueKey(edited),
            style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold),
          ),
        ),
        _region(
          'edit',
          'Change the word in the picture',
          Icons.edit,
          () => _choose('edit', required: const ['edit', 'account']),
        ),
      ]),
      _surface('PRETEND REAL ACCOUNT · OPENED SEPARATELY', [
        const Icon(
          Icons.account_balance_wallet_outlined,
          size: 42,
          color: AppColors.action,
        ),
        const Text(
          'Money received: 0 coins',
          key: Key('screenshot-real-balance'),
        ),
        _region(
          'account',
          'Check whether money arrived',
          Icons.refresh,
          () => _choose('account', required: const ['edit', 'account']),
        ),
      ]),
      _feedback(
        _seen.contains('account')
            ? 'The account still received 0 coins. Changing a screenshot did not make a payment.'
            : edited
            ? 'Only the picture changed. Check the other panel before deciding whether money arrived.'
            : 'A picture can show a word. A real account records what actually happened.',
      ),
    ]);
  }

  Widget _building() {
    const sections = [
      ('connection', 'https://', Icons.lock_outline),
      ('room', 'kids.', Icons.meeting_room_outlined),
      ('building', 'example.org', Icons.local_library_outlined),
      ('shelf', '/books', Icons.menu_book),
    ];
    const captions = {
      'connection':
          'HTTPS protects information on its way to the website. The website still receives it, so check its name too.',
      'room':
          'kids is a subdomain: a section named by the owner of example.org. It is like choosing a room in the same building.',
      'building':
          'example.org is the main website name, called the registered domain. This chooses the building; the other parts choose places inside it.',
      'shelf':
          '/books is the path to a page on this website. Like a shelf name, it can appear in many different places.',
    };
    return _column([
      _surface('WEB ADDRESS', [
        const SelectableText(
          'https://kids.example.org/books',
          style: TextStyle(fontSize: 21),
        ),
        const Text('Tap each part to see its job.'),
        _rowChoices(sections, required: sections.map((x) => x.$1).toList()),
      ]),
      _surface('ADDRESS BUILDING', [
        Wrap(
          spacing: 22,
          runSpacing: 16,
          children: [
            for (final section in sections)
              Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    section.$3,
                    size: _selected == section.$1 ? 64 : 44,
                    color: _selected == section.$1
                        ? AppColors.caution
                        : AppColors.textMuted,
                  ),
                  Text(switch (section.$1) {
                    'connection' => 'Travel',
                    'room' => 'Room',
                    'building' => 'Building',
                    _ => 'Shelf',
                  }),
                ],
              ),
          ],
        ),
        _feedback(
          captions[_selected] ??
              'Start with example.org: it tells you which website the other parts belong to.',
        ),
      ]),
      const Text(
        'Together, kids.example.org is called the host. It includes the main website name and the section before it.',
      ),
    ]);
  }

  Widget _letters() {
    const info = {
      'latin':
          'a — Latin small letter a. It is used in English and many other languages.',
      'cyrillic':
          'а — Cyrillic small letter a. It looks similar here but is a different computer character.',
      'international':
          'café.example — an invented international name. Accented letters have normal uses. Their presence alone is not proof of a scam.',
    };
    return _column([
      _surface('LETTER MAGNIFIER', [
        Wrap(
          spacing: 18,
          runSpacing: 12,
          children: [
            for (final entry in [('latin', 'a'), ('cyrillic', 'а')])
              OutlinedButton(
                key: Key('explore-${entry.$1}'),
                onPressed: () =>
                    _choose(entry.$1, required: info.keys.toList()),
                child: Column(
                  children: [
                    Text(entry.$2, style: const TextStyle(fontSize: 66)),
                    Text(
                      entry.$1 == 'latin' ? 'Latin letter' : 'Cyrillic letter',
                    ),
                  ],
                ),
              ),
          ],
        ),
        const Text(
          'Compare: park · pаrk. The second example swaps the “a”. Both words are teaching samples, not links.',
        ),
      ]),
      _region(
        'international',
        'Inspect café.example',
        Icons.language,
        () => _choose('international', required: info.keys.toList()),
      ),
      _feedback(
        info[_selected] ??
            'Open both letters, then inspect the international name. Similar shapes can be different characters.',
      ),
    ]);
  }

  Widget _redirect() => _column([
    _surface('ILLUSTRATED JOURNEY · NO WEBSITES OPEN', [
      _trail([
        '1. Start: old-library.example',
        if (_journey >= 1) '2. Sign says the library moved',
        if (_journey >= 2) '3. Arrive: new-library.example',
      ]),
      if (_journey < 2)
        _region(
          'next-stop',
          'Follow the next illustrated sign',
          Icons.directions,
          () {
            setState(() => _journey++);
            if (_journey == 2) {
              _choose('journey', required: const ['journey', 'unknown']);
            }
          },
        ),
    ]),
    _surface('A DIFFERENT CASE: SHORT LINK', [
      const Text('short.example/abc → ?'),
      _region(
        'unknown',
        'Was this final stop checked?',
        Icons.help_outline,
        () => _choose('unknown', required: const ['journey', 'unknown']),
      ),
      if (_seen.contains('unknown'))
        const Text(
          'No. Its final stop is unknown. Do not fill the gap with “safe” or “malicious.”',
        ),
    ]),
    _feedback(
      _journey == 2
          ? 'The drawn journey shows a normal move. That does not tell us where a different, unvisited short link will lead.'
          : 'Advance through the known teaching journey and inspect the unknown case too.',
    ),
  ]);

  Widget _network() {
    final separate = _selected == 'guest';
    return _column([
      _rowChoices(
        [
          (
            'shared',
            'Let the guest reach the records area',
            Icons.lan_outlined,
          ),
          ('guest', 'Put the guest in a separate area', Icons.shield_outlined),
        ],
        required: const ['shared', 'guest'],
      ),
      LessonMotionScene(
        scene: TeachingScene.network,
        changed: separate,
        description: separate
            ? 'The guest tablet’s attempt stops at the boundary. The school records stay outside its allowed area in this example.'
            : 'In this simplified shared setup, the guest tablet has a path to the school records. The moving dot shows that path.',
      ),
      _feedback(
        separate
            ? 'Staff set the boundary. Guest internet access need not include access to private records. Separation helps limit paths; it cannot stop every threat.'
            : 'A device connecting to Wi-Fi should not automatically get permission to open private files.',
      ),
    ]);
  }

  Widget _help() {
    const steps = ['stop', 'tell', 'follow'];
    const labels = [
      'Stop using the message or file',
      'Tell the support team what happened',
      'Follow their recovery steps',
    ];
    return _column([
      LessonMotionScene(
        scene: TeachingScene.help,
        changed: _helpOrder.length >= 2,
        description: _helpOrder.length >= 2
            ? 'Maya contacts the school’s technology team. A staff member comes to help with the laptop.'
            : 'Maya pauses at the laptop. She does not need to test more files or solve this alone.',
      ),
      _surface('BUILD A CALM HELP PLAN', [
        for (final index in [1, 2, 0])
          _region(
            steps[index],
            labels[index],
            [Icons.pause, Icons.record_voice_over, Icons.checklist][index],
            () {
              if (_helpOrder.contains(steps[index])) return;
              if (steps[_helpOrder.length] != steps[index]) {
                setState(
                  () => _helpFeedback = _helpOrder.isEmpty
                      ? 'First stop interacting. That gives you space to ask for help.'
                      : 'Tell the support team what happened first. They need those details to suggest the right recovery steps.',
                );
                return;
              }
              setState(() {
                _helpOrder.add(steps[index]);
                _helpFeedback = [
                  'Good start. Stop trying things in the suspicious message or file.',
                  'Say what happened, even if you are unsure. Those details help the team decide what to check.',
                  'Follow the school technology team’s recovery steps for this laptop.',
                ][index];
              });
              _choose(steps[index], required: steps);
            },
          ),
        if (_helpOrder.isNotEmpty)
          _trail([
            for (var i = 0; i < _helpOrder.length; i++)
              '${i + 1}. ${labels[steps.indexOf(_helpOrder[i])]}',
          ]),
      ]),
      _feedback(
        _helpFeedback ??
            'Choose what Maya should do first. You can try again; there is no timer.',
      ),
    ]);
  }

  Widget _rowChoices(
    List<(String, String, IconData)> choices, {
    required List<String> required,
  }) => Wrap(
    spacing: 10,
    runSpacing: 10,
    children: [
      for (final choice in choices)
        _region(
          choice.$1,
          choice.$2,
          choice.$3,
          () => _choose(choice.$1, required: required),
        ),
    ],
  );

  Widget _region(String id, String label, IconData icon, VoidCallback onTap) =>
      Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: OutlinedButton.icon(
          key: Key('explore-$id'),
          style: OutlinedButton.styleFrom(
            minimumSize: const Size(48, 52),
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            alignment: Alignment.centerLeft,
            foregroundColor: _selected == id
                ? AppColors.caution
                : AppColors.textPrimary,
            side: BorderSide(
              color: _selected == id
                  ? AppColors.caution
                  : AppColors.strongBorder,
              width: 2,
            ),
          ),
          onPressed: onTap,
          icon: Icon(icon),
          label: Text('$label${_seen.contains(id) ? ' · explored' : ''}'),
        ),
      );

  Widget _feedback(String text) => Semantics(
    liveRegion: true,
    child: Container(
      key: const Key('workshop-feedback'),
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: AppColors.surfaceRaised,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: AppColors.action),
      ),
      child: Text(text, style: const TextStyle(fontSize: 18, height: 1.5)),
    ),
  );

  Widget _trail(List<String> stops) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (var i = 0; i < stops.length; i++) ...[
        if (i > 0)
          const Padding(
            padding: EdgeInsets.all(8),
            child: Icon(Icons.arrow_downward, color: AppColors.action),
          ),
        _surface(stops[i], const []),
      ],
    ],
  );

  Widget _surface(String title, List<Widget> children) => Container(
    width: double.infinity,
    padding: const EdgeInsets.all(18),
    decoration: BoxDecoration(
      color: AppColors.surfaceInset,
      borderRadius: BorderRadius.circular(20),
      border: Border.all(color: AppColors.strongBorder),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          title,
          style: const TextStyle(
            fontWeight: FontWeight.bold,
            color: AppColors.textPrimary,
            height: 1.4,
          ),
        ),
        for (final child in children) ...[const SizedBox(height: 14), child],
      ],
    ),
  );

  Widget _column(List<Widget> children) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      for (var i = 0; i < children.length; i++) ...[
        if (i > 0) const SizedBox(height: 18),
        children[i],
      ],
    ],
  );
}
