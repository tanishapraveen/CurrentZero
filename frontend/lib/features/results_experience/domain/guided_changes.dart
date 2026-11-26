import '../../url_analysis/domain/analysis_models.dart';
import 'result_discovery.dart';
import 'result_experience_models.dart';

final class GuidedChange {
  const GuidedChange(
    this.label,
    this.text,
    this.explanation, {
    this.styled = false,
  });
  final String label;
  final String text;
  final String explanation;
  final bool styled;
}

final class GuidedChangeSet {
  const GuidedChangeSet(
    this.type,
    this.sourceNote,
    this.choices,
    this.isOriginal, {
    this.exampleCanBeChecked = false,
  });
  final InputType type;
  final String sourceNote;
  final List<GuidedChange> choices;
  final bool isOriginal;
  final bool exampleCanBeChecked;
}

/// Inert transformations. Never visits a destination or guesses private content.
GuidedChangeSet guidedChanges(
  DetectorResultViewData result,
  String? original, {
  String? qrWebsiteAddress,
}) {
  final qrAddress = result.inputType == InputType.qr ? qrWebsiteAddress : null;
  final clues = discoveryEvidence(result);
  if (result.inputType == InputType.screenshot) {
    return _screenshotChanges(clues.map((e) => e.evidenceId).toSet());
  }
  final source = qrAddress ?? original;
  final isOriginal = source != null && source.trim().isNotEmpty;
  final domain = clues
      .where((e) => e.evidenceId == 'registered_domain_identified')
      .firstOrNull
      ?.observedValue;
  final isLink =
      result.inputType == InputType.url ||
      (result.inputType == InputType.qr &&
          (qrAddress != null || domain != null));
  var text = isOriginal ? source.trim() : '';
  var note = isOriginal ? 'Your original link' : 'Example based on this result';
  if (isLink) {
    if (qrAddress != null) note = 'Website address from your QR';
    if (!isOriginal) {
      text = domain == null ? 'https://example.com/help' : 'https://$domain/';
      note = domain == null
          ? 'Teaching example — the original link is not available here.'
          : 'Using the website name found in your result, not the full link.';
    }
    final normalized = text.contains('://') ? text : 'https://$text';
    final uri = Uri.tryParse(normalized);
    if (uri != null &&
        uri.host.isNotEmpty &&
        (uri.scheme == 'http' || uri.scheme == 'https')) {
      final encrypted = uri.scheme == 'https';
      final at = uri.userInfo.isNotEmpty;
      return GuidedChangeSet(InputType.url, note, [
        GuidedChange(qrAddress == null ? 'Original' : 'From your QR', text, ''),
        GuidedChange(
          encrypted ? 'Switch to HTTP' : 'Add HTTPS',
          uri.replace(scheme: encrypted ? 'http' : 'https').toString(),
          encrypted
              ? 'The website name stayed the same, but the connection no longer uses HTTPS. Avoid entering private information.'
              : 'HTTPS protects the connection. It does not change who runs this website or make it trustworthy.',
        ),
        GuidedChange(
          at ? 'Remove the name before @' : 'Add a familiar name',
          uri.replace(userInfo: at ? '' : 'trusted.example').toString(),
          at
              ? 'The distracting name before @ is gone. The destination after @ was the real website all along.'
              : 'Look after @: that is still the destination. Adding trusted.example before it does not send you to trusted.example.',
        ),
        GuidedChange(
          'Add official-sounding words',
          uri
              .replace(
                path:
                    '/official-security${uri.path.startsWith('/') ? '' : '/'}${uri.path}',
              )
              .toString(),
          'The words after the website name changed. Anyone running a website can name a page “official-security”; that does not change who owns it.',
        ),
      ], isOriginal);
    }
  }
  if (!isOriginal) {
    final key = clues.firstOrNull?.evidenceId ?? '';
    text = key.contains('credential')
        ? 'Please send your password now.'
        : key.contains('verification_code')
        ? 'Please send your sign-in code now.'
        : key.contains('payment')
        ? 'Please send the payment now.'
        : 'Please open the link in this message.';
    note = 'Teaching example based on the topic, not a quote from your image.';
  } else {
    note = 'Your original message';
  }
  final pressure = RegExp(
    r'\b(urgent|immediately|now|asap|today)\b',
    caseSensitive: false,
  );
  final hasPressure = pressure.hasMatch(text);
  final changed = hasPressure
      ? _editWording(
          text,
          (words) => words.replaceAllMapped(
            pressure,
            (match) => switch (match[0]!.toLowerCase()) {
              'urgent' => 'Update',
              'today' => 'later',
              _ => 'when you can',
            },
          ),
        )
      : 'URGENT: $text';
  final official = _officialWording(text);
  return GuidedChangeSet(
    result.inputType == InputType.email ? InputType.email : InputType.sms,
    note,
    [
      GuidedChange('Original', text, ''),
      GuidedChange(
        hasPressure ? 'Make it sound calmer' : 'Add urgent wording',
        changed,
        'The tone changed, but the request is still there. Check what it asks you to do, not just how it sounds.',
      ),
      GuidedChange(
        'Make it sound official',
        official,
        'The wording sounds more formal, but the sender has not been verified. The original request and any links still need the same care.',
      ),
    ],
    isOriginal,
  );
}

/// The image's raw OCR text is deliberately not returned or retained. Build a
/// clearly separate, clue-matched exercise, never a reconstructed quotation.
GuidedChangeSet _screenshotChanges(Set<String> ids) {
  bool has(String part) => ids.any((id) => id.contains(part));
  final password = has('credential_request');
  final code = has('verification_code');
  final pressure = has('urgency') || has('threat');
  final requests = <(String, String, String)>[
    if (password)
      (
        'password',
        'Send your password',
        'The password request is gone. Check the other requests separately.',
      ),
    if (code)
      (
        'sign-in code',
        'Send your verification code',
        'The code request is gone. Any password or payment request still matters.',
      ),
    if (has('payment') || has('financial_account'))
      (
        'payment',
        'Send the payment',
        'The payment request is gone. That does not confirm the sender.',
      ),
    if (has('personal_information') ||
        has('identity_information') ||
        has('address_request'))
      (
        'personal details',
        'Send your home address',
        'This version no longer asks you to share personal details.',
      ),
    if (has('download'))
      (
        'download',
        'Download and open the attached file',
        'This version no longer asks you to open an attachment.',
      ),
  ];
  String message({String? without, bool? urgent}) {
    final parts = requests
        .where((item) => item.$1 != without)
        .map((item) => item.$2)
        .toList();
    if (parts.isEmpty) {
      if (without != null) {
        return 'There is an update in your usual account app. You do not need to reply.';
      }
      if (has('url') || has('domain')) {
        return 'Check the account update${(urgent ?? pressure) ? ' now' : ''} at https://example.com/help.';
      }
      if (pressure) {
        return (urgent ?? pressure)
            ? 'Please reply now.'
            : 'Please reply when you can.';
      }
      return (urgent ?? false)
          ? 'Reply now to confirm the meeting time.'
          : 'Our next meeting is on Thursday at 3. No reply is needed.';
    }
    return parts
        .map((part) => '$part${(urgent ?? pressure) ? ' now' : ''}.')
        .join('\n');
  }

  final text = message();
  return GuidedChangeSet(
    InputType.sms,
    requests.isNotEmpty || pressure || has('url') || has('domain')
        ? 'Practice text using the clues in your screenshot'
        : 'A separate practice message',
    [
      GuidedChange('Practice example', text, ''),
      for (final request in requests)
        GuidedChange(
          'Remove the ${request.$1} request',
          message(without: request.$1),
          request.$3,
        ),
      GuidedChange(
        pressure ? 'Remove urgent wording' : 'Add urgent wording',
        message(urgent: !pressure),
        'The pace changes, not who sent it. A calm request can still ask for something risky.',
      ),
      GuidedChange(
        'Make it sound official',
        _officialWording(text),
        'Formal wording does not verify the sender. Look at what the message asks you to do.',
      ),
    ],
    false,
    exampleCanBeChecked: true,
  );
}

/// Do not rewrite addresses, emails, codes, or punctuation inside link tokens.
String _editWording(String text, String Function(String) edit) {
  final protected = RegExp(
    r'(?:https?://|www\.)\S+|\S+@\S+|\b[\w.-]+\.[a-zA-Z]{2,}(?:/\S*)?',
    caseSensitive: false,
  );
  final output = StringBuffer();
  var start = 0;
  for (final match in protected.allMatches(text)) {
    output.write(edit(text.substring(start, match.start)));
    output.write(match[0]);
    start = match.end;
  }
  output.write(edit(text.substring(start)));
  return output.toString();
}

String _officialWording(String text) {
  final changed = _editWording(text, (words) {
    var value = words;
    for (final (pattern, replacement) in [
      (
        r'\b(?:please\s+)?(?:send|share|give)(?:\s+(?:us|me))?\s+(?:your|the)\s+(password|sign-in code|verification code|code)\b',
        'For account verification, provide your \$1',
      ),
      (r'\b(?:please\s+)?pay\s+', 'Please submit a payment of '),
      (
        r'\b(?:send|transfer)\s+(?:the\s+)?(?:money|payment)\b',
        'Please complete the requested payment',
      ),
      (
        r'\b(?:update|confirm|verify)\s+(?:your\s+)?(?:info|information|address|details)\b',
        RegExp(
              r'\b(package|parcel|delivery|delivered)\b',
              caseSensitive: false,
            ).hasMatch(text)
            ? 'Please confirm your delivery details'
            : 'Please confirm your information',
      ),
      (
        r'\b(?:click|tap|open)\s+(?:here|this link|the link)\b',
        'Please use the following link',
      ),
      (r'\b(?:hey|hi)\b', 'Hello'),
      (r'\basap\b', 'at your earliest convenience'),
      (r'\bnow\b', 'at this time'),
    ]) {
      value = value.replaceAllMapped(
        RegExp(pattern, caseSensitive: false),
        (match) => replacement.replaceAll(
          r'$1',
          match.groupCount > 0 ? match[1]! : '',
        ),
      );
    }
    return value;
  });
  // When no supported phrase matches, add a claim *inside the message*, not
  // decorative UI. It is explicitly a hypothetical edit, never observed evidence.
  return changed == text
      ? '$text\nOur support team has authorized this request.'
      : changed;
}
