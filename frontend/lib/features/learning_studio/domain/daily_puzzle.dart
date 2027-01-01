import 'package:flutter/foundation.dart';

typedef Clue = ({String text, String why, bool suspicious});

class MessagePuzzle {
  const MessagePuzzle(this.sender, this.clues, this.takeaway);

  final String sender;
  final List<Clue> clues;
  final String takeaway;
}

const puzzles = [
  MessagePuzzle('Parcel Express', [
    (text: 'Your delivery is on hold.', suspicious: false,
     why: 'Deliveries do get delayed. Which part asks you to do something risky?'),
    (text: r'Pay a $0.30 fee', suspicious: true,
     why: 'A tiny fee can be bait for your card details.'),
    (text: 'within 10 minutes.', suspicious: true,
     why: 'That countdown leaves little time to check the claim.'),
  ], 'A small fee and a tight deadline can rush you into sharing card details. Check the order in your shopping app.'),
  MessagePuzzle('School support', [
    (text: 'Your school account', suspicious: false,
     why: 'Anyone can mention your school. Look at what the sender wants.'),
    (text: 'closes in 10 minutes.', suspicious: true,
     why: 'The short deadline pressures you to act before you think.'),
    (text: 'Reply with your password.', suspicious: true,
     why: 'Giving away your password lets someone else sign in.'),
  ], 'The deadline is pressure. The password request puts your account at risk. Contact your school directly.'),
  MessagePuzzle('Pixel Park Rewards', [
    (text: 'Hi, player!', suspicious: false,
     why: 'A greeting alone tells you very little. Look at the offer.'),
    (text: 'You won a free console!', suspicious: true,
     why: 'An unexpected prize can make you overlook a risky request.'),
    (text: 'Send a gift card to claim it.', suspicious: true,
     why: 'Someone can spend a gift card as soon as you send its code.'),
  ], 'An unexpected prize that costs a gift card is a warning sign. Check the promotion inside the game.'),
  MessagePuzzle('Bank alerts', [
    (text: 'We noticed a purchase.', suspicious: false,
     why: 'A real bank might send an alert. Look at the instructions.'),
    (text: 'Send your login code', suspicious: true,
     why: 'That code could let the sender access your account.'),
    (text: 'and don’t call the bank.', suspicious: true,
     why: 'They’re trying to stop you from checking their story.'),
  ], 'Keep your login code private. Use the number on your card to check the purchase.'),
  MessagePuzzle('Team captain', [
    (text: 'I have a new number.', suspicious: true,
     why: 'A new number breaks the link to the person you know.'),
    (text: 'Practice starts at five.', suspicious: false,
     why: 'A familiar detail can sound convincing. Check who is asking for money.'),
    (text: 'Send me the team fees now.', suspicious: true,
     why: 'A rushed payment request deserves a separate check.'),
  ], 'A new number and a rushed payment request are a risky combination. Ask in your existing team chat.'),
  MessagePuzzle('Concert tickets', [
    (text: 'Two seats are available.', suspicious: false,
     why: 'Ticket availability can change. Look at the payment instructions.'),
    (text: 'Pay outside the app', suspicious: true,
     why: 'Moving off the ticket platform can cost you buyer protection.'),
    (text: 'in the next five minutes.', suspicious: true,
     why: 'The deadline pushes you to skip checks.'),
  ], 'The seller wants you to leave the platform and hurry. Check for tickets in the original app.'),
  MessagePuzzle('IT desk', [
    (text: 'We have an update.', suspicious: false,
     why: 'Updates are routine. Which instructions weaken your protection?'),
    (text: 'Turn off security alerts', suspicious: true,
     why: 'Turning off alerts can hide signs of account access.'),
    (text: 'and share your screen.', suspicious: true,
     why: 'An unexpected screen share could expose private information.'),
  ], 'Leave alerts on and decline the screen share. Ask IT through its usual help channel.'),
  MessagePuzzle('Job offer', [
    (text: 'You’re hired without an interview!', suspicious: true,
     why: 'An instant offer can be bait, especially if you never applied.'),
    (text: 'You start Monday.', suspicious: false,
     why: 'A start date can be real or made up. What would cost you money?'),
    (text: 'Pay us for training first.', suspicious: true,
     why: 'An upfront fee can turn a fake job offer into a real loss.'),
  ], 'Check the employer independently before accepting an unexpected job. Don’t send money to secure it.'),
];

/// In memory, scoped to one learning session. No message or answer is uploaded.
class DailyPuzzle extends ChangeNotifier {
  DailyPuzzle({DateTime? today}) : _day = dayNumber(today ?? DateTime.now());

  static int dayNumber(DateTime date) => DateTime.utc(
    date.year, date.month, date.day,
  ).difference(DateTime.utc(2027)).inDays;

  int _day;
  int _extra = 0;
  final Set<int> _found = {};
  int? last;
  bool dailyDone = false;

  int get count => _found.length;
  bool get solved => count == 2;
  bool get extra => _extra != 0;
  bool found(int index) => _found.contains(index);
  MessagePuzzle get current => puzzles[(_day + _extra) % puzzles.length];

  void choose(int index) {
    if (solved) return;
    last = index;
    if (current.clues[index].suspicious) _found.add(index);
    if (solved) dailyDone = true;
    notifyListeners();
  }

  void another() {
    if (!solved) return;
    _extra = _extra % (puzzles.length - 1) + 1;
    _clear();
  }

  void newDay(DateTime now, {bool reset = false}) {
    final day = dayNumber(now);
    if (!reset && _day == day) return;
    _day = day;
    _extra = 0;
    dailyDone = false;
    _clear();
  }

  void _clear() {
    _found.clear();
    last = null;
    notifyListeners();
  }
}
