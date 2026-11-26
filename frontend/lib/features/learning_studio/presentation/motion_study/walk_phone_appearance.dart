import 'package:flutter/material.dart';

enum CharacterHair { swept, curls, bob, ponytail, bun, cropped }

/// Immutable casting. Never choose appearance from a time, branch or verdict.
@immutable
class WalkPhoneAppearance {
  const WalkPhoneAppearance({
    this.skin = const Color(0xffb77956),
    this.skinShade = const Color(0xff956045),
    this.shirt = const Color(0xff345e80),
    this.shirtShade = const Color(0xff294a66),
    this.shirtLight = const Color(0xff527b99),
    this.hair = const Color(0xff292323),
    this.trousers = const Color(0xff374350),
    this.hairStyle = CharacterHair.swept,
    this.glasses = false,
    this.beard = false,
  });
  final Color skin, skinShade, shirt, shirtShade, shirtLight, hair, trousers;
  final CharacterHair hairStyle;
  final bool glasses, beard;
  static const original = WalkPhoneAppearance();
}
