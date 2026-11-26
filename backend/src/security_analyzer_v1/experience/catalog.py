"""Reviewed, synthetic content used only by the V2 result experience."""

from pydantic import ConfigDict

from security_analyzer_v1.education.schemas import ShortText
from security_analyzer_v1.experience.schemas import SaferExampleDifference
from security_analyzer_v1.schemas import (
    EducationalConcept,
    RequestedActionType,
    StrictModel,
)


class FrozenExperienceModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SaferExampleTemplate(FrozenExperienceModel):
    title: ShortText
    example_text: ShortText
    differences: tuple[SaferExampleDifference, ...]


class ExperienceConceptContent(FrozenExperienceModel):
    concept_id: EducationalConcept
    primary_title: ShortText
    investigator_summary: ShortText
    observed_summary: ShortText
    strategy_summary: ShortText | None
    lesson_title: ShortText
    lesson_takeaway: ShortText
    safer_example: SaferExampleTemplate | None


class LowRiskPatternContent(FrozenExperienceModel):
    title: ShortText
    explanation: ShortText


class ActionPsychologyContent(FrozenExperienceModel):
    opening_move: ShortText
    possible_goal: ShortText
    potential_outcome: ShortText


def _difference(
    difference_id: str,
    title: str,
    explanation: str,
) -> SaferExampleDifference:
    return SaferExampleDifference(
        difference_id=difference_id,
        title=title,
        explanation=explanation,
    )


LOW_RISK_PATTERN_CONTENT: dict[str, LowRiskPatternContent] = {
    "registered_domain_identified": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Destination-disguise patterns often make the real registered domain "
            "difficult to identify. Here the passive parser identified a registered "
            "domain, so this address did not match that specific warning pattern. "
            "This observation does not verify who operates the site or guarantee "
            "safety."
        ),
    ),
    "https_transport": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Some destination warnings involve an unprotected HTTP connection. Here "
            "HTTPS was present, so this address did not match that transport warning. "
            "HTTPS does not verify who operates the site or guarantee safety."
        ),
    ),
    "brand_domain_alignment": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Brand wording aligned with the small reviewed domain mapping, so this "
            "address did not match that specific mismatch pattern. Local alignment "
            "does not authenticate the site or guarantee safety."
        ),
    ),
    "message_no_sensitive_and_no_manipulation": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Many social-engineering messages combine pressure with a request for "
            "sensitive information. Here the text checks detected neither a sensitive "
            "action request nor common pressure language, so it did not match that "
            "combined pattern. Missing those signs does not prove the message or "
            "sender is genuine."
        ),
    ),
    "message_no_sensitive_action_detected": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Many social-engineering messages try to turn attention into a sensitive "
            "action. Here no sensitive-action request was detected, so the message did "
            "not match that part of the pattern. This does not verify the message or "
            "sender."
        ),
    ),
    "message_no_manipulation_detected": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "Many social-engineering messages use pressure to reduce time for "
            "checking. Here no common manipulation indicator was detected, so the "
            "message did not match that part of the pattern. Missing those phrases "
            "does not prove the message is genuine."
        ),
    ),
    "message_low_risk_urls": LowRiskPatternContent(
        title="Why it didn't match here",
        explanation=(
            "The links analyzed from this message returned Low Risk passive results, "
            "so they did not match a stronger link-warning pattern. Passive URL "
            "checks do not verify the sender or destination."
        ),
    ),
}


ACTION_PSYCHOLOGY: dict[RequestedActionType, ActionPsychologyContent] = {
    RequestedActionType.OPEN_LINK: ActionPsychologyContent(
        opening_move=(
            "The link makes acting feel easier than checking. In an attack, that "
            "convenience can get you to click before you ask where it leads."
        ),
        possible_goal=(
            "An attacker may want to move you onto a website they chose, where "
            "they can make the next request."
        ),
        potential_outcome=(
            "If the recipient continued, the attacker might present another request "
            "for information, money, or a download. The link alone does not show "
            "which outcome, if any, was intended."
        ),
    ),
    RequestedActionType.PROVIDE_CREDENTIALS: ActionPsychologyContent(
        opening_move=(
            "Signing in feels routine. An attacker may rely on that habit, or "
            "your fear of losing access, so you enter a password without checking "
            "who is asking."
        ),
        possible_goal=(
            "An attacker may want your password so they can sign in as you. "
            "If you reuse it, they could try it on your other accounts too."
        ),
        potential_outcome=(
            "If the password worked, they could read private information, send "
            "messages as you, or change settings to lock you out."
        ),
    ),
    RequestedActionType.PROVIDE_VERIFICATION_CODE: ActionPsychologyContent(
        opening_move=(
            "'Just send the code' can sound like a small favor. Because codes "
            "expire quickly, an attacker may rush you before you notice that "
            "the code could let them into your account."
        ),
        possible_goal=(
            "An attacker may want the code to finish signing in, reset your "
            "password, or approve a change to your account."
        ),
        potential_outcome=(
            "If the code authorized their attempt, the attacker might complete an "
            "account action that the code was meant to protect. The message does not "
            "prove which action, if any, was underway."
        ),
    ),
    RequestedActionType.MAKE_PAYMENT: ActionPsychologyContent(
        opening_move=(
            "The payment may sound like a normal bill or a quick fix for a "
            "problem. An attacker may hope you pay just to get it over with."
        ),
        possible_goal=(
            "An attacker may want your money. A small first payment could also "
            "make it easier to ask you for more."
        ),
        potential_outcome=(
            "If you paid, you could lose the money and receive more requests to pay."
        ),
    ),
    RequestedActionType.PROVIDE_PERSONAL_INFORMATION: ActionPsychologyContent(
        opening_move=(
            "The message begins with a request that can feel ordinary. Personal "
            "details are shared in many legitimate situations, so the request may "
            "seem less serious than a password or payment. In an attack, that "
            "familiarity could lower hesitation and make a later request easier to "
            "accept."
        ),
        possible_goal=(
            "An attacker may want to learn enough about you to pretend to be you "
            "or make their next message sound more believable."
        ),
        potential_outcome=(
            "They could combine your answers with other details to imitate you "
            "or answer account-recovery questions. Your reply could also encourage "
            "them to ask for more."
        ),
    ),
    RequestedActionType.DOWNLOAD_OR_OPEN: ActionPsychologyContent(
        opening_move=(
            "A document, update, or attachment can look like a familiar part of work "
            "or everyday communication. In an attack, curiosity or a sense of duty "
            "may encourage opening it before checking its source."
        ),
        possible_goal=(
            "An attacker may want you to open something that asks for more "
            "information, requests permission, or changes your device."
        ),
        potential_outcome=(
            "If the content were opened, it could ask for permissions, expose more "
            "information, or lead to another unverified action. The request alone "
            "does not establish what the content contains."
        ),
    ),
    RequestedActionType.CONTACT_ALTERNATE: ActionPsychologyContent(
        opening_move=(
            "'Let's use this number instead' can sound convenient. In an attack, "
            "it may move you away from the conversation or service you know."
        ),
        possible_goal=(
            "An attacker may want you to use a number or account they control."
        ),
        potential_outcome=(
            "If you switched, they could keep making requests while you assume "
            "you are still talking to the right person."
        ),
    ),
    RequestedActionType.DISABLE_SECURITY: ActionPsychologyContent(
        opening_move=(
            "The message may blame a security warning for stopping you. An "
            "attacker could want you to see the warning as a nuisance rather "
            "than a reason to pause."
        ),
        possible_goal=(
            "An attacker may want you to turn off a protection that would "
            "otherwise stop or reveal what they are doing."
        ),
        potential_outcome=(
            "If the safeguard were removed, unauthorized access or changes could be "
            "harder to prevent or notice. The request does not prove which outcome "
            "was intended."
        ),
    ),
    RequestedActionType.VERIFY_ACCOUNT: ActionPsychologyContent(
        opening_move=(
            "'Verify your account' sounds like keeping it secure. An attacker "
            "may use that reassuring idea to get you to follow an unfamiliar process."
        ),
        possible_goal=(
            "An attacker may want you to start a process that later asks for "
            "your password, a private code, or a change to your account."
        ),
        potential_outcome=(
            "If the recipient continued, they might be led to share a secret or "
            "approve an account action. The initial request does not confirm which "
            "outcome, if any, was planned."
        ),
    ),
}


URL_DECEPTION_PSYCHOLOGY: dict[str, ActionPsychologyContent] = {
    "brand_lookalike_domain": ActionPsychologyContent(
        opening_move=(
            "A changed letter or number makes a different website name look "
            "like a familiar brand. At a glance, the spelling can be easy to miss."
        ),
        possible_goal=(
            "The aim may be to get you to trust a different website because "
            "its name looks familiar."
        ),
        potential_outcome=(
            "You could reach a website you did not intend to use. If it asked "
            "for a password or payment, check the address before continuing."
        ),
    ),
    "brand_domain_mismatch": ActionPsychologyContent(
        opening_move=(
            "A familiar brand name catches your eye before the main website name. "
            "In an attack, this could make you think 'I know this company' and "
            "overlook where the link really leads."
        ),
        possible_goal=(
            "The aim may be to get you to open the link because you recognize "
            "the brand, without checking the rest of the website name."
        ),
        potential_outcome=(
            "If that worked, you would reach a different website than the brand "
            "you expected. The link alone does not tell us what that page would do."
        ),
    ),
    "url_userinfo_deception": ActionPsychologyContent(
        opening_move=(
            "The familiar name before @ is the first thing you notice. In this "
            "kind of link, though, the website comes after @. An attacker could "
            "use that difference to fool a quick glance."
        ),
        possible_goal=(
            "The aim may be to get you to trust the name at the start and miss "
            "the different website after @."
        ),
        potential_outcome=(
            "If the disguise worked, you would reach the website after @, not "
            "the familiar name before it. The link alone does not tell us what "
            "that page would do."
        ),
    ),
}

if set(ACTION_PSYCHOLOGY) != set(RequestedActionType):  # pragma: no cover
    raise RuntimeError("action psychology catalog must cover every action type")


# Each entry needs BOTH this clue and suspicious_url_tokens. These are possible
# interactions, never claims about an unseen page or the author's intentions.
# Insertion order prefers a destination-specific story over a general one.
URL_ACTION_COMBINATION_PSYCHOLOGY: dict[str, ActionPsychologyContent] = {
    "ip_address_hostname": ActionPsychologyContent(
        opening_move=(
            "Words in a link can make it sound like a useful task, such as an "
            "account check. Here, the destination is a numeric address instead "
            "of a website name you can recognize."
        ),
        possible_goal=(
            "An attacker could want you to trust those words and continue "
            "without checking who runs the destination."
        ),
        potential_outcome=(
            "If the page then asked for a password or payment, you could give "
            "it to the wrong person. The words in the link do not verify the page."
        ),
    ),
    "known_url_shortener": ActionPsychologyContent(
        opening_move=(
            "The wording gives you a reason to open the link, but the shortened "
            "address hides the final website."
        ),
        possible_goal=(
            "An attacker could use the suggested task to get you to follow "
            "the short link before checking where it ends."
        ),
        potential_outcome=(
            "You could land somewhere unexpected. If that page asked for "
            "private information, the short link would not tell you who gets it."
        ),
    ),
    "unencrypted_http_scheme": ActionPsychologyContent(
        opening_move=(
            "The wording can make the link sound useful or important. But its "
            "HTTP connection is not encrypted; reassuring words do not change that."
        ),
        possible_goal=(
            "An attacker could use the suggested task to get you to continue "
            "and enter information without checking the connection."
        ),
        potential_outcome=(
            "If you sent private information over HTTP, someone able to "
            "intercept the connection could read or change it."
        ),
    ),
    "many_subdomains": ActionPsychologyContent(
        opening_move=(
            "The task-related wording sits in an address with many name "
            "parts. Those extra parts can distract from the main website name."
        ),
        possible_goal=(
            "An attacker could want you to focus on the familiar-sounding "
            "task and miss which website actually receives the visit."
        ),
        potential_outcome=(
            "You could follow the suggested task on a different website than "
            "you expected. Check the main website name before sharing anything."
        ),
    ),
    "long_url": ActionPsychologyContent(
        opening_move=(
            "The wording gives the link a purpose, while its length makes "
            "the full address harder to check at a glance."
        ),
        possible_goal=(
            "An attacker could hope you notice the suggested task and skip "
            "checking the rest of the long address."
        ),
        potential_outcome=(
            "You could miss an important part of the address. If the page "
            "then asked for private information, check who runs it first."
        ),
    ),
    "unusual_path_separators": ActionPsychologyContent(
        opening_move=(
            "The link suggests a task, but repeated or unusual slashes make "
            "its address harder to read."
        ),
        possible_goal=(
            "An attacker could want you to follow the suggested task without "
            "looking closely at the confusing address."
        ),
        potential_outcome=(
            "You could misread where the link leads. Before following any "
            "request on the page, check the main website name."
        ),
    ),
}


EXPERIENCE_CONTENT: dict[EducationalConcept, ExperienceConceptContent] = {
    EducationalConcept.URL_STRUCTURE: ExperienceConceptContent(
        concept_id=EducationalConcept.URL_STRUCTURE,
        primary_title="Look closely at the website name",
        investigator_summary=(
            "Part of this link deserves a closer look. Check the website name, "
            "not just familiar words elsewhere in the address."
        ),
        observed_summary=(
            "The way this address is written may make it harder to see where it leads."
        ),
        strategy_summary=None,
        lesson_title="Read the destination before the decoration",
        lesson_takeaway=(
            "Check the website name before trusting familiar words elsewhere in a link."
        ),
        safer_example=SaferExampleTemplate(
            title="A clearer account notice",
            example_text=(
                "Example Service has a notice for you. Open the official app you "
                "already use to review it; this message includes no sign-in link."
            ),
            differences=(
                _difference(
                    "clear_reason",
                    "Clear reason",
                    "The notice says why the person may want to check an account.",
                ),
                _difference(
                    "independent_route",
                    "Open the app yourself",
                    "You use the app you know instead of the message's link.",
                ),
            ),
        ),
    ),
    EducationalConcept.SUSPICIOUS_DOMAINS: ExperienceConceptContent(
        concept_id=EducationalConcept.SUSPICIOUS_DOMAINS,
        primary_title="The destination name deserves a closer look",
        investigator_summary=(
            "This website name may be easy to misread. Compare it with the "
            "company's address that you already know."
        ),
        observed_summary=(
            "The website name has a detail that could be misleading or hard to read."
        ),
        strategy_summary=None,
        lesson_title="Check which website the link belongs to",
        lesson_takeaway=(
            "A familiar brand word can appear in someone else's link. Check "
            "the main website name."
        ),
        safer_example=SaferExampleTemplate(
            title="A notice without a hidden destination",
            example_text=(
                "Example Service has an account update. Review it by opening a saved "
                "bookmark or the official app rather than following a message link."
            ),
            differences=(
                _difference(
                    "destination_not_hidden",
                    "No hidden destination",
                    "The message does not ask the reader to trust a disguised address.",
                ),
                _difference(
                    "reader_chosen_route",
                    "Use the app you know",
                    ("You choose how to check, instead of using the message's link."),
                ),
            ),
        ),
    ),
    EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING: ExperienceConceptContent(
        concept_id=EducationalConcept.URGENCY_AND_SOCIAL_ENGINEERING,
        primary_title="The wording applies pressure",
        investigator_summary=(
            "The message contains pressure or persuasion language. That wording is "
            "not proof of phishing, but it is a reason to slow down and verify."
        ),
        observed_summary=(
            "The message checks identified wording associated with pressure, fear, "
            "authority, secrecy, or an unexpected reward."
        ),
        strategy_summary=(
            "Pressure shortens the time available for careful checking. A separate "
            "verification step restores time to decide."
        ),
        lesson_title="A deadline is still worth checking",
        lesson_takeaway=(
            "Even when a request is urgent, pause and check it with someone "
            "you already trust."
        ),
        safer_example=SaferExampleTemplate(
            title="A notice without artificial pressure",
            example_text=(
                "Example Service has an account notice. Review it when convenient "
                "in the official app; no immediate reply or sensitive information "
                "is requested."
            ),
            differences=(
                _difference(
                    "no_forced_deadline",
                    "No forced deadline",
                    "The wording leaves time to review the request carefully.",
                ),
                _difference(
                    "no_sensitive_reply",
                    "No sensitive reply",
                    "The notice does not ask for private information in the message.",
                ),
                _difference(
                    "still_verify",
                    "Verification still matters",
                    "The reader should still open a known official app independently.",
                ),
            ),
        ),
    ),
    EducationalConcept.CREDENTIAL_REQUESTS: ExperienceConceptContent(
        concept_id=EducationalConcept.CREDENTIAL_REQUESTS,
        primary_title="The request asks for private information",
        investigator_summary=(
            "The information requested could help someone access your account "
            "or misuse your details. Check who is asking before sharing it."
        ),
        observed_summary=(
            "The message asks for a password, code, payment, or other personal details."
        ),
        strategy_summary=(
            "A short reply could give someone what they need to use your account "
            "or take your money."
        ),
        lesson_title="Keep passwords and sign-in codes to yourself",
        lesson_takeaway=(
            "Enter passwords and sign-in codes only in the service's own app "
            "or website you know. Do not send them to someone in a message."
        ),
        safer_example=SaferExampleTemplate(
            title="A support notice that requests no secret",
            example_text=(
                "Example Service support has an update. We will not ask you to send "
                "a password or verification code; open the official app independently."
            ),
            differences=(
                _difference(
                    "no_secret_request",
                    "No secret requested",
                    "The notice does not ask you to send a password or sign-in code.",
                ),
                _difference(
                    "official_flow",
                    "Open your usual app",
                    (
                        "The reader starts from an app they already use instead of "
                        "replying."
                    ),
                ),
                _difference(
                    "clear_scope",
                    "No rush",
                    (
                        "The message describes an update without demanding "
                        "immediate action."
                    ),
                ),
            ),
        ),
    ),
    EducationalConcept.QR_CODE_RISKS: ExperienceConceptContent(
        concept_id=EducationalConcept.QR_CODE_RISKS,
        primary_title="See what is behind the QR code",
        investigator_summary=(
            "The QR code has been read. Check what it contains and who put it "
            "there before following its instructions."
        ),
        observed_summary=(
            "The result shows whether the QR code contains a link, text, "
            "or another type of information."
        ),
        strategy_summary=None,
        lesson_title="A familiar poster can still hide an unfamiliar link",
        lesson_takeaway=(
            "A QR code can be replaced. Check the address it shows, "
            "even on a familiar poster."
        ),
        safer_example=SaferExampleTemplate(
            title="A clearer QR-code notice",
            example_text=(
                "Scan to see the library's opening hours. Check the website name "
                "in the preview first, or visit the library's website yourself."
            ),
            differences=(
                _difference(
                    "purpose_explained",
                    "Purpose explained",
                    "The sign states what the code is intended to contain.",
                ),
                _difference(
                    "review_first",
                    "Review before acting",
                    "The sign reminds you to check the address before opening it.",
                ),
                _difference(
                    "source_check",
                    "Source check remains",
                    "Clear labeling still does not prove who created the code.",
                ),
            ),
        ),
    ),
    EducationalConcept.SAFE_VERIFICATION: ExperienceConceptContent(
        concept_id=EducationalConcept.SAFE_VERIFICATION,
        primary_title="The requested action should be checked another way",
        investigator_summary=(
            "Check the request using an app or contact details you already know, "
            "not the link or number in the message."
        ),
        observed_summary=(
            "The message asks you to do something worth checking another way."
        ),
        strategy_summary=(
            "If the sender controls both the request and the way you check it, "
            "they can keep giving you the same false story."
        ),
        lesson_title="Check without using the message's link",
        lesson_takeaway=(
            "Open the company's app yourself or call a number you already know."
        ),
        safer_example=SaferExampleTemplate(
            title="A notice you can check in your usual app",
            example_text=(
                "Example Service has a notice for you. Open the official app from "
                "your device and review the notice there; no reply is requested."
            ),
            differences=(
                _difference(
                    "no_supplied_contact",
                    "No reply needed",
                    "The notice does not ask the reader to reply or switch channels.",
                ),
                _difference(
                    "independent_start",
                    "Your usual app",
                    ("You open an app you already use, not a link from the sender."),
                ),
            ),
        ),
    ),
    EducationalConcept.DEVELOPMENT_LIMITATIONS: ExperienceConceptContent(
        concept_id=EducationalConcept.DEVELOPMENT_LIMITATIONS,
        primary_title="The result has documented limits",
        investigator_summary=(
            "The available checks produced a limited result. Review what did not run "
            "before deciding how much confidence to place in it."
        ),
        observed_summary=(
            "The analysis identified checks that were unavailable or outside its "
            "passive scope."
        ),
        strategy_summary=None,
        lesson_title="Treat missing checks as uncertainty",
        lesson_takeaway=(
            "Missing checks describe what remains unknown; they are not evidence of "
            "safety."
        ),
        safer_example=None,
    ),
}


if set(EXPERIENCE_CONTENT) != set(EducationalConcept):  # pragma: no cover
    raise RuntimeError("V2 experience content must cover every educational concept")
