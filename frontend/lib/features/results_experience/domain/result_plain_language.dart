import '../../url_analysis/domain/analysis_models.dart';
import 'result_discovery.dart';
import 'result_experience_models.dart';

/// Presentation wording only; the original evidence and decision remain intact.
String plainAction(String value) {
  const replacements = {
    'Confirm that you expected the link and recognize the registered domain.':
        'Check that you were expecting this link.',
    'Compare the registered domain with a trusted source.':
        'Open the company’s app or use a website address you already know.',
    'Use a known app or manually entered address for sensitive actions.':
        'For sign-in or payment, open the company’s app yourself.',
    'Stop if the destination asks for unexpected credentials or payment.':
        'Stop if the page unexpectedly asks for a password, private code, or payment.',
    'Do not follow the request; verify it through a known channel.':
        'Do not do what the message asks. Check with the person or company another way.',
    'Pause and verify the destination before taking the requested action.':
        'Wait before using this link. Check with the person or company another way.',
    'Treat this link carefully. No strong warning sign was found, but this does not prove safety.':
        'No strong warning sign was found. Check before signing in or paying.',
    'Treat this message carefully. No strong warning sign was found, but Low Risk does not prove it is safe or genuine.':
        'No strong warning sign was found. Check before sharing information or money.',
    'For sensitive work, use a number, app, or website you already trust.':
        'For sign-in or payment, use an app or website you already know.',
    "Do not follow the screenshot's requested action until independently verified.":
        'Do not do what the picture asks. Check with the person or company another way.',
    'Pause and verify the request through a route you already trust.':
        'Wait before acting. Open the company’s app or call a number you already know.',
    'No approved warning pattern was found, but continue with normal caution.':
        'No strong warning sign was found. Check before sharing information or money.',
    'Contact the organization through a saved number or official channel if the request matters.':
        'If you need to check, call the company on a number you already know.',
  };
  return replacements[value] ??
      value
          .replaceAll('verify independently', 'check another way')
          .replaceAll('Verify independently', 'Check another way')
          .replaceAll('credentials', 'passwords or private codes')
          .replaceAll('independent verification', 'checking another way');
}

String simplePattern(DetectorResultViewData detector) {
  final clues = discoveryEvidence(detector);
  if (detector.risk == RiskLevel.lowRisk &&
      detector.suspiciousEvidence.where((e) => !e.userProvided).isEmpty) {
    return detector.inputType == InputType.url ||
            detector.inputType == InputType.qr
        ? 'Some links hide a different website behind familiar words. We did not find that warning sign here. That alone does not prove the website is trustworthy.'
        : 'Scam messages may ask for secrets, money, or a rushed decision. The checks did not find a strong warning pattern here. That does not prove who sent it.';
  }
  if (clues.isEmpty) {
    return 'There is not enough information to explain a pattern.';
  }
  return clueMeaning(clues.first);
}
