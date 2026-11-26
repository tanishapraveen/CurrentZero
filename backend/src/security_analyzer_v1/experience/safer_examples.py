"""Scenario-matched, authored contrasts selected only from trusted evidence IDs."""

from security_analyzer_v1.experience.catalog import SaferExampleTemplate
from security_analyzer_v1.experience.schemas import SaferExampleDifference


def _template(title: str, text: str, change: str, reason: str) -> SaferExampleTemplate:
    return SaferExampleTemplate(
        title=title,
        example_text=text,
        differences=(
            SaferExampleDifference(
                difference_id="request_changed",
                title=change,
                explanation=reason,
            ),
            SaferExampleDifference(
                difference_id="choose_your_own_contact",
                title="You choose how to check",
                explanation=(
                    "Start with an app or contact you already know. Better wording "
                    "alone would not prove that a message is genuine."
                ),
            ),
        ),
    )


# Order prioritizes a concrete situation over a broad sensitive-action category.
# These are fictional contrasts, not rewritten user messages or verified senders.
SCENARIO_EXAMPLES: tuple[tuple[frozenset[str], str, SaferExampleTemplate], ...] = (
    (
        frozenset({"message_delivery_problem", "message_delivery_information_request"}),
        "delivery",
        _template(
            "A delivery notice you can check yourself",
            "There is an update about your delivery. Open the carrier app you "
            "already use and check the order there. You do not need to send "
            "your address or pay through this message.",
            "No details or payment sent through the message",
            "The delivery update can be checked against your original order "
            "instead of an unexpected link.",
        ),
    ),
    (
        frozenset({"message_verification_code_request"}),
        "sign_in_code",
        _template(
            "A sign-in notice that keeps your code private",
            "If you did not try to sign in, open your usual account app to "
            "review the activity. Do not send your sign-in code to anyone.",
            "The code stays with you",
            "A person asking for your code could use it before it expires. "
            "This example does not ask you to share one.",
        ),
    ),
    (
        frozenset({"message_credential_request"}),
        "password",
        _template(
            "An account notice without a password request",
            "Please check the notice in your usual account app. You do not "
            "need to reply with your password.",
            "No password sent in a reply",
            "You check the account yourself instead of handing its password "
            "to the person who sent the message.",
        ),
    ),
    (
        frozenset({"message_payment_request", "message_financial_account_request"}),
        "payment",
        _template(
            "A payment request you can verify first",
            "Please review the payment in the account or order record you "
            "already use. If the payment details have changed, call your "
            "usual contact before sending money.",
            "A separate check before payment",
            "A familiar-looking request can still contain changed payment "
            "details. This example gives you room to check them first.",
        ),
    ),
    (
        frozenset(
            {
                "message_personal_information_request",
                "message_address_request",
                "message_phone_request",
                "message_contact_information_request",
                "message_identity_information_request",
                "message_government_identifier_request",
            }
        ),
        "personal_details",
        _template(
            "A request that lets you check why details are needed",
            "Before sending any identity document or personal details, "
            "contact the service through its usual app or a number you "
            "already have. Ask why the information is needed and how to send it.",
            "Check the need before sharing",
            "You can confirm who is asking and why before giving away "
            "details that could help someone impersonate you.",
        ),
    ),
)
