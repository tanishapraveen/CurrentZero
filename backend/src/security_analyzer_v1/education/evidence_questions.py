"""Evidence-specific teaching checks; no inferred concepts or raw submissions."""

from security_analyzer_v1.education.catalog import (
    CatalogAnswerOption,
    CatalogKnowledgeCheckTemplate,
)

GENERAL_CHECK_ID = "check_v2_safe_verification_guidance"
GENERAL_TEACHING = (
    "To check an unexpected request, use an app, website, or phone number you "
    "already know. Contact details inside the request could lead back to the "
    "same person you are trying to check."
)
GENERAL_QUESTION = CatalogKnowledgeCheckTemplate(
    question=(
        "A message asks you to check a problem with your account. "
        "Which way gives you a separate check?"
    ),
    options=(
        CatalogAnswerOption(
            answer_id="choice_1",
            text="Reply to the message and ask the sender to confirm their name.",
        ),
        CatalogAnswerOption(
            answer_id="choice_2",
            text="Open the service's app yourself using the app you already have.",
        ),
        CatalogAnswerOption(
            answer_id="choice_3",
            text="Call the support number included in that same message.",
        ),
    ),
    correct_answer_id="choice_2",
    answer_explanation=GENERAL_TEACHING,
)

# question, three plausible interpretations, correct option, feedback.
_QUESTIONS: dict[str, tuple[str, tuple[str, str, str], int, str]] = {
    "ip_address_hostname": (
        "This link uses a number instead of a website name. Why look closer?",
        (
            "Numbers are always used by scam websites.",
            "It is harder to compare it with the company's website name.",
            "A numeric address means the connection is encrypted.",
        ),
        1,
        "Numeric addresses can be legitimate. But they make it harder to "
        "recognize the website you intended to reach.",
    ),
    "unencrypted_http_scheme": (
        "What would changing HTTP to HTTPS improve, if the website supports it?",
        (
            "It would confirm who runs the website.",
            "It would remove the website's ability to see a password I submit.",
            "It would encrypt the connection, not confirm the website is trustworthy.",
        ),
        2,
        "HTTPS protects the connection. A website still receives what you "
        "enter, and a scam website can use HTTPS too.",
    ),
    "internationalized_domain": (
        "Why look carefully at the letters in this website name?",
        (
            "Different letters can look almost identical.",
            "Only English letters are allowed in real website names.",
            "Letters from another language guarantee an encrypted connection.",
        ),
        0,
        "Many languages can be used in website names. Look-alike letters can "
        "be confusing, but non-English letters alone are not proof of a scam.",
    ),
    "https_transport": (
        "This link uses HTTPS. What does that tell you?",
        (
            "The connection is encrypted, but the website could still deceive me.",
            "The website owner has been checked and approved.",
            "Any information I enter is protected from the website itself.",
        ),
        0,
        (
            "HTTPS protects information while it travels. The website still "
            "receives what you send, and a scam website can use HTTPS."
        ),
    ),
    "registered_domain_identified": (
        "Why look for the main website name in this link?",
        (
            "A familiar word anywhere in the link is enough to confirm the company.",
            "I can compare that name with the company's website I already know.",
            "Finding a main website name means the website passed a safety check.",
        ),
        1,
        (
            "The main website name helps you compare addresses. Every website has "
            "an address; finding it is not proof of trust."
        ),
    ),
    "url_userinfo_deception": (
        "In a link like this one, which part chooses the website when an @ appears?",
        (
            "The familiar name before @.",
            "The website name after @.",
            "Whichever name looks most like the company.",
        ),
        1,
        (
            "The website name after @ chooses the destination. A familiar name "
            "before it can distract you."
        ),
    ),
    "brand_lookalike_domain": (
        "A website name uses 0 where a familiar brand uses o. What does that change?",
        (
            "It is just another way to write the same website address.",
            "It makes a different website name, so check the exact address "
            "before signing in.",
            "The spelling stops mattering if the link starts with HTTPS.",
        ),
        1,
        "A number and a letter can look alike but create different website names. "
        "HTTPS does not fix a lookalike address.",
    ),
    "brand_domain_mismatch": (
        "The brand word and main website name do not match. What should you compare?",
        (
            "The full address with the sender name shown in the message.",
            "The address with the website named in that same message's footer.",
            "The main website name with an address you already trust.",
        ),
        2,
        (
            "A familiar brand word can appear in an unrelated address. Compare "
            "the main website name with a source you already trust. A sender "
            "name or footer in the same message can repeat the same disguise."
        ),
    ),
    "many_subdomains": (
        "This address has extra names before the main website name. What can that do?",
        (
            "Make a different website look familiar at a quick glance.",
            "Prove that several companies have approved the link.",
            "Make the first name the website that receives your information.",
        ),
        0,
        (
            "Extra names can distract from the main website name. They do not "
            "prove who runs the website."
        ),
    ),
    "encoded_characters": (
        (
            "Some characters in this link use percent codes, such as %20. What is "
            "the best conclusion?"
        ),
        (
            "The codes prove the link hides an attack.",
            "The codes protect me from a fake website.",
            "The codes can make the link harder to read; they can also be normal.",
        ),
        2,
        (
            "Percent codes represent characters. They are common in ordinary "
            "links too, so their presence alone does not prove a scam."
        ),
    ),
    "known_url_shortener": (
        "Why does this short link need a closer look?",
        (
            "The short-link service has already checked the final website.",
            "The visible address does not show the final website it leads to.",
            "A shorter address means the link asks for less information.",
        ),
        1,
        (
            "The visible short address hides the final destination. A well-known "
            "shortening service can be used for both ordinary and harmful links."
        ),
    ),
    "qr_content_classified": (
        "What does reading the content of a QR code establish?",
        (
            "The code's contents, not whether its creator can be trusted.",
            "That the page or message behind the code is genuine.",
            "That the code still belongs to whoever printed the poster.",
        ),
        0,
        "Reading a QR code reveals what it contains. It does not verify "
        "who put it there or whether the content is trustworthy.",
    ),
    "message_personal_information_request": (
        "Why pause before sharing the personal details this message asks for?",
        (
            "Only passwords can be useful to a scammer.",
            "Personal details could help someone pretend to be you later.",
            "A familiar sender name confirms who will receive the details.",
        ),
        1,
        "Personal information can help someone impersonate you or make a later "
        "scam sound more believable. Check who is asking before sharing it.",
    ),
    "message_credential_request": (
        "What is the main concern with this password request?",
        (
            "Someone could use the password to get into the account.",
            "The password would stop working as soon as it was copied.",
            "The sender could only see the account name, not use it.",
        ),
        0,
        (
            "A password can let someone sign in as you. A familiar sender name "
            "does not make sharing it safe."
        ),
    ),
    "message_verification_code_request": (
        (
            "Why does a request for a private sign-in code matter, even if it "
            "expires soon?"
        ),
        (
            "An expiring code cannot be used by another person.",
            "The code only confirms that your phone works.",
            "Someone might use it to sign in before it expires.",
        ),
        2,
        (
            "A verification code can act as a temporary account key. Its short "
            "lifetime does not make sharing it harmless."
        ),
    ),
    "message_urgency": (
        "What does the rush in this message tell you?",
        (
            "Any deadline proves the sender is a scammer.",
            "The rush may leave less time to check, but it is not proof by itself.",
            "A short deadline makes the request more trustworthy.",
        ),
        1,
        (
            "Urgency can push someone to act before checking. Real messages can "
            "be urgent too; use the other clues."
        ),
    ),
    "message_threat": (
        "Why does the threat in this message deserve attention?",
        (
            "Fear can make someone act before checking the request.",
            "A threat confirms the sender can control the account.",
            "A threat means the promised harm has already happened.",
        ),
        0,
        (
            "Threats create pressure. The wording does not prove the sender's "
            "identity or that the threatened event happened."
        ),
    ),
    "message_impersonation": (
        "The sender uses a familiar name or job title. What does that establish?",
        (
            "Who owns the account sending the message.",
            "That the company approved the request.",
            "Who the sender claims to be, not who they really are.",
        ),
        2,
        (
            "A display name is a claim. It can be copied, so it is not enough to "
            "confirm identity."
        ),
    ),
    "message_payment_request": (
        "Why check this payment request another way before paying?",
        (
            "Any request for money is fraudulent.",
            "The request could direct money to someone other than who you expect.",
            "A small amount means the sender has already been verified.",
        ),
        1,
        (
            "A request for money is not proof of fraud, but an unverified request "
            "can send money to the wrong person."
        ),
    ),
    "message_no_sensitive_action_detected": (
        (
            "No request for passwords, private codes, or payment was found. What "
            "does that mean?"
        ),
        (
            (
                "Those requests were not found; the sender's identity is still "
                "unconfirmed."
            ),
            "The sender has been confirmed as someone you know.",
            "Any link in the message can now be trusted.",
        ),
        0,
        (
            "Not finding a sensitive request is useful, but it does not verify "
            "the sender or guarantee that a link is trustworthy."
        ),
    ),
    "message_no_manipulation_detected": (
        "The wording did not show a clear pressure pattern. What can you conclude?",
        (
            "A calm message cannot be a scam.",
            "The sender's claims have been checked.",
            "No clear pressure was found, but calm wording alone does not prove trust.",
        ),
        2,
        (
            "Calm wording is not proof of identity. It only tells us that these "
            "pressure patterns were not detected."
        ),
    ),
}


def evidence_question(
    evidence_id: str,
) -> tuple[str, CatalogKnowledgeCheckTemplate] | None:
    key = (
        evidence_id.replace("screenshot_", "message_", 1)
        if evidence_id.startswith("screenshot_")
        else evidence_id
    )
    entry = _QUESTIONS.get(key)
    if entry is None:
        return None
    question, options, correct, explanation = entry
    return key, CatalogKnowledgeCheckTemplate(
        question=question,
        options=tuple(
            CatalogAnswerOption(answer_id=f"choice_{index + 1}", text=text)
            for index, text in enumerate(options)
        ),
        correct_answer_id=f"choice_{correct + 1}",
        answer_explanation=explanation,
    )
