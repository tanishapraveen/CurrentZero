import '../../url_analysis/domain/analysis_models.dart';
import 'result_experience_models.dart';

/// Presentation only. Never calculates risk, confidence, or new evidence.
List<Evidence> discoveryEvidence(DetectorResultViewData result) {
  final seen = <String>{};
  final suspicious =
      result.suspiciousEvidence
          .where(
            (e) => !e.userProvided && e.source != EvidenceSource.userMetadata,
          )
          .toList()
        ..sort((a, b) {
          final importance = b.importance.index.compareTo(a.importance.index);
          if (importance != 0) return importance;
          final reliability = b.reliability.index.compareTo(
            a.reliability.index,
          );
          return reliability != 0
              ? reliability
              : a.evidenceId.compareTo(b.evidenceId);
        });
  return [
    ...suspicious,
    ...result.protectiveEvidence.where((e) => !e.userProvided),
  ].where((e) => seen.add(e.evidenceId)).toList(growable: false);
}

String _wordingKey(Evidence evidence) =>
    evidence.source == EvidenceSource.screenshotOcr &&
        evidence.evidenceId.startsWith('screenshot_')
    ? evidence.evidenceId.replaceFirst('screenshot_', 'message_')
    : evidence.evidenceId;

String clueTitle(Evidence evidence) => switch (_wordingKey(evidence)) {
  'message_credential_request' => 'A password is being requested',
  'message_verification_code_request' => 'A private code is being requested',
  'message_urgency' => 'The wording pushes you to hurry',
  'message_threat' => 'A threat puts pressure on you',
  'message_impersonation' => 'The sender claims to be someone important',
  'message_caution_url' => 'A link in the message needs a closer look',
  'message_high_risk_url' => 'A link in the message has strong warning signs',
  'message_low_risk_urls' => 'The links had no strong warning signs',
  'message_no_sensitive_action_detected' =>
    'No request for secrets or money was found',
  'message_no_manipulation_detected' => 'No clear pressure to act was found',
  'known_url_shortener' => 'The short link hides its final destination',
  'brand_domain_mismatch' => 'The brand name and website name do not match',
  'brand_lookalike_domain' => 'The website name imitates a familiar brand',
  'url_userinfo_deception' => 'The words before @ can be a distraction',
  'registered_domain_identified' => 'The main website name was found',
  'https_transport' => 'The link protects information while it travels',
  'encoded_characters' => 'Some characters are written as codes',
  'many_subdomains' => 'Extra names can distract from the real website',
  'ip_address_hostname' => 'The link uses a number instead of a website name',
  'internationalized_domain' => 'Some letters may look like other letters',
  'unencrypted_http_scheme' =>
    'Information sent through this link is not protected',
  'non_default_port' => 'The link asks for a different connection point',
  'long_url' => 'The address is unusually long',
  'unusual_path_separators' => 'Slashes make the address harder to read',
  'suspicious_url_tokens' => 'Some words in the link deserve a closer look',
  _ => evidence.title,
};

String clueMeaning(Evidence evidence) => switch (_wordingKey(evidence)) {
  'message_caution_url' =>
    'A link has a detail worth checking. The overall result also considers what the message asks you to do, not just the link.',
  'message_high_risk_url' =>
    'A link has strong warning signs. Check the request through an app or address you already know instead of using it.',
  'message_low_risk_urls' =>
    'The link checks found no strong warning signs. That does not confirm who sent the message or what the website will ask for.',
  'message_delivery_problem' ||
  'message_delivery_information_request' ||
  'message_address_request' ||
  'message_phone_request' ||
  'message_contact_information_request' ||
  'message_identity_information_request' ||
  'message_government_identifier_request' ||
  'message_financial_account_request' ||
  'message_download_request' ||
  'message_alternate_contact_request' ||
  'message_secrecy_or_bypass' ||
  'message_disable_security_request' ||
  'message_account_verification_request' ||
  'message_unexpected_benefit' ||
  'message_open_link_request' => clueTakeaway(evidence),
  'message_credential_request' =>
    'A password is a key to an account. Giving it to the wrong person could let them in.',
  'message_verification_code_request' =>
    'A verification code can be a temporary account key. Sharing it could let someone else sign in.',
  'message_urgency' =>
    'A rush can leave less time to think. Urgent wording alone does not prove a scam.',
  'message_threat' =>
    'Fear can push people to act before checking. A threat alone does not prove who sent it.',
  'message_impersonation' =>
    'Anyone can copy a name or job title. Check who is really asking.',
  'message_payment_request' =>
    'An unverified payment request could send money to the wrong person. Asking for payment alone does not prove a scam.',
  'message_personal_information_request' =>
    'Personal details could help someone pretend to be you or make a later scam sound believable. Check who is asking before sharing them.',
  'message_no_sensitive_action_detected' =>
    'No request for passwords, private codes, or payment was found. That does not confirm who sent the message.',
  'message_no_manipulation_detected' =>
    'No clear pressure pattern was found. Calm wording alone does not prove trust.',
  'qr_content_classified' =>
    'Reading a QR code shows what it contains. It does not prove who put it there or that its contents are trustworthy.',
  'known_url_shortener' =>
    'The short address hides the final website. You cannot tell where it leads just by looking at it.',
  'brand_domain_mismatch' =>
    'A familiar brand appears in the link, but its main website name does not match our reviewed list.',
  'brand_lookalike_domain' =>
    'A changed letter or number, such as 0 instead of o, can make a different website look familiar. Check the exact spelling before signing in.',
  'url_userinfo_deception' =>
    'For this kind of link, the website comes after @. A familiar name before it does not choose the destination.',
  'registered_domain_identified' =>
    'This tells you which website the link belongs to. Compare it with the address you already know.',
  'https_transport' =>
    'HTTPS scrambles information on its way to the website. The website can still read it—even if it is a scam.',
  'encoded_characters' =>
    '%20 means a space. Codes like this can make a link harder to read, but ordinary websites use them too.',
  'many_subdomains' =>
    'Extra names before the main website name can make a link look familiar. Read the whole name carefully.',
  'ip_address_hostname' =>
    'This link uses a computer’s numeric address instead of a website name. That can be legitimate, but makes it harder to compare with the company you expected.',
  'internationalized_domain' =>
    'Website names can use letters from many languages. Some letters look alike even when they are different. That alone does not make a link a scam.',
  'unencrypted_http_scheme' =>
    'With HTTP, information you send can be read on the connection. Do not enter passwords or payment details.',
  'non_default_port' =>
    'A number after a colon tells the browser which connection point to use. An unusual one deserves attention, but is not proof of a scam.',
  'long_url' =>
    'A long link can hide important parts among many words. Long links can also be normal; length alone does not show whether a site is trustworthy.',
  'unusual_path_separators' =>
    'Extra or unusual slashes can make an address harder to follow. They do not prove who runs the website.',
  'suspicious_url_tokens' =>
    'Words about sign-in, security, or rewards can make a link feel important. Ordinary sites use these words too; check the website name as well.',
  _ => evidence.explanation,
};

enum DiscoveryExercise { accountKey, pressure, website, qr, verification }

/// Internal rule counts are useful metadata, not examples of the user's words.
bool showClueObservedValue(Evidence evidence) =>
    evidence.observedValue != null &&
    !const {
      'message_caution_url',
      'message_high_risk_url',
      'message_low_risk_urls',
      'message_no_sensitive_action_detected',
      'message_no_manipulation_detected',
    }.contains(_wordingKey(evidence));

/// A reusable principle, not a restatement of the submitted message. These
/// paraphrase the same concepts explained by clueMeaning, including uncertainty.
String clueTakeaway(Evidence evidence) => switch (_wordingKey(evidence)) {
  'message_delivery_problem' || 'message_delivery_information_request' =>
    'A delivery problem can be used to get your address or money. Check the delivery company’s app or website you already know before updating anything.',
  'message_address_request' ||
  'message_phone_request' ||
  'message_contact_information_request' ||
  'message_identity_information_request' ||
  'message_government_identifier_request' =>
    'Personal details can help someone impersonate you or contact you again. Check who is asking before sharing them.',
  'message_financial_account_request' =>
    'Bank details deserve extra care. Check the request through your bank’s app or a number you already trust.',
  'message_download_request' =>
    'A download can change what runs on your device. Check the source before opening or installing it.',
  'message_alternate_contact_request' =>
    'Moving a conversation to a new number or app does not verify the person. Check using contact details you already had.',
  'message_secrecy_or_bypass' =>
    'A request to keep things secret or skip a normal check can stop others from helping you spot a problem.',
  'message_disable_security_request' =>
    'Turning off a security warning removes a layer of protection. Check the request another way instead.',
  'message_account_verification_request' =>
    'An account-check request is not proof that something is wrong. Open the app or website you already use to check.',
  'message_unexpected_benefit' =>
    'An unexpected reward can make a request tempting. Check the offer before giving anything in return.',
  'message_open_link_request' ||
  'message_high_risk_url' ||
  'message_caution_url' =>
    'The words around a link do not prove where it leads. Check the website name before following the request.',
  'message_claimed_org_domain_mismatch' ||
  'message_claimed_org_domain_alignment' ||
  'message_low_risk_urls' =>
    'A website name is one clue, not proof of who sent a message. Check the sender separately when a request matters.',
  'message_credential_request' =>
    'A password is an account key. A formal-sounding request is not a reason to share it.',
  'message_verification_code_request' =>
    'A sign-in code can let someone into your account. Keep it to yourself, even if the request sounds helpful.',
  'message_payment_request' =>
    'Before sending money, check who is asking using contact details you already trust.',
  'message_personal_information_request' =>
    'Personal details can help someone pretend to be you. Verify who is asking before sharing them.',
  'message_urgency' || 'message_threat' =>
    'Pressure can rush a decision. Pause and check the request before acting; urgency alone does not prove a scam.',
  'message_impersonation' =>
    'Anyone can type a trusted name into a message. A name is not proof of identity.',
  'message_no_sensitive_action_detected' ||
  'message_no_manipulation_detected' =>
    'Calm wording and no obvious warning signs do not prove who sent a message.',
  'url_userinfo_deception' =>
    'In a link with @, the website is after @. A familiar name before it can be a distraction.',
  'https_transport' || 'unencrypted_http_scheme' =>
    'HTTPS protects the connection, not the honesty of the website. A scam site can use it too.',
  'brand_lookalike_domain' =>
    'A tiny spelling change, such as 0 instead of o, can lead to a different website. Use the brand’s known address or app.',
  'registered_domain_identified' ||
  'many_subdomains' ||
  'brand_domain_mismatch' =>
    'Check the main website name, not just a familiar word elsewhere in the link.',
  'encoded_characters' =>
    'Codes such as %20 stand for characters in a link. They can hide details from a quick glance, but are not automatically suspicious.',
  'known_url_shortener' =>
    'A short link hides where it finally leads. Its appearance cannot tell you whether the destination is trustworthy.',
  'internationalized_domain' =>
    'Letters can look alike while spelling different website names. Compare the whole name carefully.',
  'qr_content_classified' =>
    'A QR code is a way to carry information, not a trust badge. Check its contents just as you would a link.',
  'ip_address_hostname' =>
    'A number in place of a website name makes the owner harder to recognize. It is a reason to check, not proof of a scam.',
  'non_default_port' =>
    'The number after a colon changes the connection point, not who owns the website.',
  'long_url' || 'unusual_path_separators' || 'suspicious_url_tokens' =>
    'Extra words and symbols can distract you from the website name. A complicated link is not automatically a scam.',
  _ =>
    'If you are unsure, check through an app or contact method you already trust instead of following the message.',
};

DiscoveryExercise exerciseFor(Evidence evidence) =>
    switch (evidence.educationalConcept) {
      EducationalConcept.credentialRequests => DiscoveryExercise.accountKey,
      EducationalConcept.urgencyAndSocialEngineering =>
        DiscoveryExercise.pressure,
      EducationalConcept.urlStructure ||
      EducationalConcept.suspiciousDomains => DiscoveryExercise.website,
      EducationalConcept.qrCodeRisks => DiscoveryExercise.qr,
      _ => DiscoveryExercise.verification,
    };

final class ResultLessonSuggestion {
  const ResultLessonSuggestion(this.lessonId, this.reason, this.evidenceId);

  final String lessonId;
  final String reason;
  final String? evidenceId;
}

ResultLessonSuggestion suggestResultLesson(DetectorResultViewData result) {
  final clues = discoveryEvidence(result)
      .where(
        (e) =>
            e.educationalConcept != EducationalConcept.developmentLimitations,
      )
      .toList();
  if (clues.isEmpty) {
    return const ResultLessonSuggestion(
      'safe_verification',
      'Not enough clues to choose a specific topic. Learn how to check a request another way.',
      null,
    );
  }
  // Match an actual rule to the closest shipped lesson before broad concepts.
  // Suspicious clues already sort before protective observations; never search
  // private message text or use a risk label as a substitute for a topic.
  final suspiciousIds = result.suspiciousEvidence
      .where((e) => !e.userProvided)
      .map((e) => e.evidenceId)
      .toSet();
  final candidates = suspiciousIds.isEmpty
      ? clues
      : clues.where((e) => suspiciousIds.contains(e.evidenceId)).toList();
  for (final evidence in candidates) {
    final match = switch (_wordingKey(evidence)) {
      'encoded_characters' => (
        'url_encoding',
        'Your link contains character codes. Learn how to read them.',
      ),
      'internationalized_domain' => (
        'homoglyphs_idn',
        'Your link uses an international website name. Explore letters that can look alike.',
      ),
      'known_url_shortener' => (
        'redirect_concepts',
        'Your result found a short link. Learn how one address can lead to another.',
      ),
      'brand_lookalike_domain' => (
        'lookalike_domains',
        'Your link uses a lookalike brand spelling. Learn how a small change can lead to a different website.',
      ),
      'brand_domain_mismatch' => (
        'lookalike_domains',
        'A brand word and the website name did not match. Learn how lookalike addresses work.',
      ),
      'many_subdomains' ||
      'registered_domain_identified' ||
      'https_transport' ||
      'unencrypted_http_scheme' ||
      'non_default_port' => (
        'domain_structure',
        'Explore the parts of the address found in your result, including what HTTPS can and cannot tell you.',
      ),
      'url_userinfo_deception' ||
      'ip_address_hostname' ||
      'long_url' ||
      'unusual_path_separators' ||
      'suspicious_url_tokens' => (
        'suspicious_urls',
        'Your link has a detail worth checking. Learn how to read its actual destination.',
      ),
      'message_delivery_problem' || 'message_delivery_information_request' => (
        'delivery_scams',
        'Your message mentions a delivery problem. Learn how to check unexpected parcel requests.',
      ),
      'message_verification_code_request' => (
        'mfa_basics',
        'Your message asks for a private code. Learn why sign-in codes should stay with you.',
      ),
      'message_credential_request' => (
        'credential_requests',
        'Your message asks for a password. Learn how to recognize and check that request.',
      ),
      'message_payment_request' => (
        'payment_scams',
        'Your message requests a payment. Learn what to check before money changes hands.',
      ),
      'message_personal_information_request' ||
      'message_address_request' ||
      'message_phone_request' ||
      'message_contact_information_request' ||
      'message_identity_information_request' ||
      'message_government_identifier_request' => (
        'personal_information_safety',
        'Your message asks for personal information. Learn what to check before sharing it.',
      ),
      'message_impersonation' || 'message_claimed_org_domain_mismatch' => (
        'message_impersonation',
        'Your result includes an identity claim. Learn how to check who is really asking.',
      ),
      'message_urgency' || 'message_threat' => (
        'urgency_and_pressure',
        'Your result found pressure to act. Learn how to recognize it and pause.',
      ),
      'qr_content_classified' => (
        'qr_phishing',
        'Your result came from a QR code. Learn how to check what is behind one.',
      ),
      _ => null,
    };
    if (match != null) {
      return ResultLessonSuggestion(match.$1, match.$2, evidence.evidenceId);
    }
    // An aggregate URL warning has no specific lesson of its own. Keep looking
    // through suspicious evidence before falling back to a broad concept.
  }
  final evidence = clues.first;
  final (lesson, reason) = switch (evidence.educationalConcept) {
    EducationalConcept.credentialRequests => (
      'credential_requests',
      'Explore why requests for passwords and private codes need care.',
    ),
    EducationalConcept.urgencyAndSocialEngineering => (
      'social_engineering_basics',
      'Explore how messages can use feelings and trust to influence a choice.',
    ),
    EducationalConcept.suspiciousDomains => (
      'suspicious_urls',
      'Practice finding the website name behind a link.',
    ),
    EducationalConcept.urlStructure => (
      'suspicious_urls',
      'Learn what the parts of a link can—and cannot—tell you.',
    ),
    EducationalConcept.qrCodeRisks => (
      'qr_phishing',
      'See why a QR code deserves the same care as a link.',
    ),
    _ => (
      'safe_verification',
      'Learn how to check a request using a route you already trust.',
    ),
  };
  return ResultLessonSuggestion(lesson, reason, evidence.evidenceId);
}
