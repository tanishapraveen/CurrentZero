"""Display wording only. Evidence, action IDs and grounding rules are unchanged."""

from security_analyzer_v1.education.investigator_v2.context import (
    InvestigatorEvidenceV2,
)

_CLUES = {
    "brand_lookalike_domain": (
        "The website name imitates a familiar brand with changed letters or "
        "numbers, such as 0 instead of o. Similar spelling does not make it "
        "the same website."
    ),
    "ip_address_hostname": (
        "This link uses a numeric computer address instead of a website name. "
        "That makes it harder to compare with the company you expected, but "
        "numeric addresses can be legitimate too."
    ),
    "internationalized_domain": (
        "Website names can use letters from many languages. Some letters look "
        "alike even when they are different. This alone does not prove a scam."
    ),
    "unencrypted_http_scheme": (
        "With HTTP, information you send is not protected from being read on "
        "the connection. Do not enter passwords or payment details."
    ),
    "non_default_port": (
        "A number after a colon chooses the website's connection point. An unusual "
        "one is worth checking, but does not prove a scam."
    ),
    "long_url": (
        "A long address can hide important parts among many words. Long links "
        "can also be normal; length alone does not prove trust or danger."
    ),
    "suspicious_url_tokens": (
        "Words about sign-in, security, or rewards can make a link feel important. "
        "Ordinary websites use them too. Check the website name as well."
    ),
    "https_transport": (
        "HTTPS scrambles information while it travels to the website. The "
        "website can still read it, so HTTPS does not mean the site is honest."
    ),
    "registered_domain_identified": (
        "The main website name helps you tell which website a link belongs "
        "to. Compare it with an address you already know, not just a familiar "
        "word elsewhere in the link."
    ),
    "url_userinfo_deception": (
        "In this kind of link, the website name after @ chooses where you go. "
        "A familiar name before @ can be a distraction."
    ),
    "brand_domain_mismatch": (
        "A familiar brand word appears in the link, but the main website name "
        "does not match that brand in our checked list. The familiar word "
        "alone does not make it official."
    ),
    "encoded_characters": (
        "Percent codes stand for characters: for example, %20 means a space. "
        "They can make an address harder to read, but ordinary links use them "
        "too."
    ),
    "known_url_shortener": (
        "This short link hides the final website. A well-known short-link "
        "service can be used for ordinary links or scams; its name does not "
        "tell you which."
    ),
    "many_subdomains": (
        "Extra words before the main website name can make an unrelated link "
        "look familiar. Read the whole website name, not just the first word."
    ),
    "message_credential_request": (
        "The request asks for a password. Someone who gets it could use it to "
        "sign in as you."
    ),
    "message_verification_code_request": (
        "A private sign-in code can work like a temporary key. Someone could "
        "use it before it expires."
    ),
    "message_urgency": (
        "The wording pushes you to hurry. That can leave less time to check. "
        "A deadline alone does not prove a scam."
    ),
    "message_threat": (
        "The message uses fear to push for action. The threat does not prove "
        "who sent it or that the threatened event happened."
    ),
    "message_impersonation": (
        "A familiar name or job title is only a claim. Someone can copy it."
    ),
    "message_payment_request": (
        "The message asks for money or payment details. Check who is asking "
        "before paying; a request for payment alone does not prove a scam."
    ),
    "message_personal_information_request": (
        "The message asks for personal details. Someone could use them to "
        "pretend to be you or make another scam more convincing."
    ),
    "message_delivery_problem": (
        "The message claims there is a delivery problem. That can make an "
        "unexpected request for your address or money feel necessary."
    ),
    "message_delivery_information_request": (
        "The message asks you to update delivery details. Check the delivery "
        "company's app or website you already know before changing anything."
    ),
    "qr_content_classified": (
        "A QR code can contain a link or other information. Reading it tells "
        "you what is inside, not whether you should trust it."
    ),
    "message_no_sensitive_action_detected": (
        "The checks did not find a request for passwords, private codes, or "
        "payment. That does not confirm who sent the message."
    ),
    "message_no_manipulation_detected": (
        "No clear pressure pattern was found. Calm wording alone does not "
        "prove that a message is trustworthy."
    ),
}


def simple_evidence(clue: InvestigatorEvidenceV2) -> str:
    key = clue.evidence_id
    if key.startswith("screenshot_"):
        key = key.replace("screenshot_", "message_", 1)
    return _CLUES.get(key, simplify(clue.safe_summary))


def watch_for_next_time(clue: InvestigatorEvidenceV2) -> str:
    """Recognition advice, deliberately not another definition of the clue."""
    key = clue.evidence_id.replace("screenshot_", "message_", 1)
    advice = {
        "https_transport": (
            "Next time, check the website name as well as HTTPS. Watch for "
            "misspellings or a familiar name placed inside a longer, unrelated "
            "address. A padlock alone is not enough."
        ),
        "unencrypted_http_scheme": (
            "Next time, look for HTTPS before entering private information. "
            "Then check the website name too: adding HTTPS does not make an "
            "unfamiliar website trustworthy."
        ),
        "registered_domain_identified": (
            "Next time, compare the main website name with an address you "
            "already know. Read the whole name, not just a familiar word at the "
            "start or in the page name."
        ),
        "url_userinfo_deception": (
            "Next time, look for an @ in a link. If it has one, read the "
            "website name after it; a familiar name before @ can be a "
            "distraction."
        ),
        "brand_domain_mismatch": (
            "Next time, compare the website name with the company's known "
            "address. Watch for a brand name tucked into a longer address that "
            "belongs to someone else."
        ),
        "brand_lookalike_domain": (
            "Next time, check the exact spelling of the website name. Watch "
            "for numbers used as letters, such as 0 instead of o. Use the "
            "company's known app or address when a sign-in link looks different."
        ),
        "encoded_characters": (
            "Next time, notice percent signs followed by two letters or "
            "numbers, such as %20. These stand for characters. Check the "
            "website name separately; the codes alone do not prove a scam."
        ),
        "known_url_shortener": (
            "Next time, watch for short links that hide the final website. If "
            "the message asks you to sign in or pay, open the service's app "
            "yourself instead of relying on the short link."
        ),
        "many_subdomains": (
            "Next time, read past familiar words at the start of a long website "
            "name. Compare the main website name with an address you already "
            "know; the extra names before it can be chosen by the website "
            "owner."
        ),
        "ip_address_hostname": (
            "Next time, notice if the link uses a string of numbers where you "
            "expected a website name. Check the address using the company's "
            "known app or website before entering information."
        ),
        "internationalized_domain": (
            "Next time, compare the spelling closely with the address you know. "
            "Some letters from different alphabets look alike. Unfamiliar "
            "letters deserve a closer look, not an automatic scam verdict."
        ),
        "message_credential_request": (
            "Next time, watch for requests to send a password, reply with it, "
            "or enter it through an unexpected link. Open the service yourself "
            "if you need to sign in."
        ),
        "message_verification_code_request": (
            "Next time, be wary of anyone asking you to read back, forward, or "
            "send a sign-in code. A caller's name or job title does not give "
            "them a reason to have it."
        ),
        "message_urgency": (
            "Next time, notice deadlines such as 'act now' or 'last chance.' "
            "Pause and check the request another way before the deadline pushes "
            "you into a decision."
        ),
        "message_threat": (
            "Next time, watch for threats of a locked account, lost money, or "
            "punishment. Check whether the problem is real using a contact you "
            "already trust."
        ),
        "message_impersonation": (
            "Next time, check who is asking, not just the name or logo shown. "
            "If the request is unexpected, contact that person or organization "
            "another way."
        ),
        "message_payment_request": (
            "Next time, check unexpected fees, changed payment details, and "
            "requests to send money quickly. Confirm the payment with the "
            "person or company using a contact you already know."
        ),
        "message_personal_information_request": (
            "Next time, watch for requests for identity documents, addresses, "
            "or other personal details. Check who needs them and why using a "
            "contact you already trust."
        ),
        "message_no_sensitive_action_detected": (
            "Next time, focus on what the message asks you to do. A request for "
            "a password, private code, payment, or identity information "
            "deserves a separate check, even if the wording is friendly."
        ),
        "message_no_manipulation_detected": (
            "Next time, look beyond a calm tone. Check unexpected links and "
            "requests for money or private information; polite wording can "
            "appear in scams too."
        ),
        "qr_content_classified": (
            "Next time, preview the address behind a QR code before continuing. "
            "Watch for a sticker covering another code or an unexpected request "
            "to sign in or pay."
        ),
    }
    return advice.get(
        key,
        f"Next time, look for this detail: {clue.title}. "
        "Compare it with what you expected, and check any unexpected "
        "request another way before acting.",
    )


def simplify(text: str) -> str:
    actions = {
        "Do not follow the request; verify it through a known channel.": (
            "Do not do what the message asks. Check with the person or company "
            "using contact details you already know."
        ),
        "Pause and verify the destination before taking the requested action.": (
            "Wait before using this link. Open the company's app or known "
            "website yourself to check."
        ),
        "Confirm that you expected the link and recognize the registered domain.": (
            "Check that you expected this link and that the website name matches "
            "the one you know."
        ),
        (
            "Treat this link carefully. No strong warning sign was found, "
            "but this does not prove safety."
        ): ("No strong warning sign was found. Check before signing in or paying."),
        (
            "Treat this message carefully. No strong warning sign was found, "
            "but Low Risk does not prove it is safe or genuine."
        ): (
            "No strong warning sign was found. "
            "Check before sharing information or money."
        ),
        "Pause the interaction": "Stop before acting",
        "Contact the claimed organization separately": (
            "Contact the company another way"
        ),
        (
            "Do not click, open, download, reply, "
            "or continue through the supplied route."
        ): ("Do not use the link, open the attachment, download anything, or reply."),
        "Use contact information you obtained independently from a source you trust.": (
            "Use a phone number or app you already know, not one from the message."
        ),
        (
            "Start a new contact using information you already trust, not details in "
            "the questionable request."
        ): "Call or message using contact details you had before this request.",
        (
            "A trusted adult, IT administrator, or security team can help verify the "
            "request without using its supplied route."
        ): (
            "Ask a trusted adult or your school or workplace's IT team "
            "to help you check."
        ),
    }
    text = actions.get(text, text)
    limits = {
        (
            "The destination was not opened, so page contents and ownership "
            "were not verified."
        ): ("We cannot confirm who runs the website or what it will ask you to do."),
        (
            "Low Risk means fewer warning signs were observed; it is not a "
            "safety guarantee."
        ): "Few warning signs does not mean the website or message is trustworthy.",
        ("There was not enough reliable evidence to assign Risk or Confidence."): (
            "There was not enough clear information to give a risk or confidence level."
        ),
        (
            "The analysis used passive checks and did not investigate "
            "a live destination."
        ): "This result cannot tell you what happens after you use a link.",
    }
    text = limits.get(text, text)
    replacements = {
        "Verify independently": "Check another way",
        "verify independently": "check another way",
        "independent verification": "checking another way",
        "credentials": "passwords or private codes",
        "supplied route": "link or contact details in the message",
        "passive checks": "checks of the submitted text or image",
        "registered domain": "main website name",
        "grounding fields": "details needed to explain it",
        "reliability": "how clearly the clues could be read",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text
