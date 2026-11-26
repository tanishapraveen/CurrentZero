"""Reviewed, deterministic URL lexical rule registries."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class BrandRule:
    """Reviewed brand spelling and known official registered domains."""

    brand_id: str
    display_name: str
    hostname_tokens: frozenset[str]
    official_registered_domains: frozenset[str]


# This registry is intentionally small and conservative. A brand claim is
# considered only at token boundaries or beside reviewed action words. Explicit
# visual substitutions are handled by brand_matching, never fuzzy substrings.
# Updating the
# registry requires tests and review; no remote brand list is loaded at runtime.
BRAND_RULES: tuple[BrandRule, ...] = (
    BrandRule(
        brand_id="apple",
        display_name="Apple",
        hostname_tokens=frozenset({"apple", "icloud"}),
        official_registered_domains=frozenset({"apple.com", "icloud.com"}),
    ),
    BrandRule(
        brand_id="google",
        display_name="Google",
        hostname_tokens=frozenset({"google", "gmail"}),
        official_registered_domains=frozenset({"google.com", "gmail.com"}),
    ),
    BrandRule(
        brand_id="microsoft",
        display_name="Microsoft",
        hostname_tokens=frozenset({"microsoft", "office", "outlook"}),
        official_registered_domains=frozenset(
            {
                "live.com",
                "microsoft.com",
                "microsoftonline.com",
                "office.com",
                "outlook.com",
            }
        ),
    ),
    BrandRule(
        brand_id="paypal",
        display_name="PayPal",
        hostname_tokens=frozenset({"paypal"}),
        official_registered_domains=frozenset({"paypal.com"}),
    ),
)


KNOWN_SHORTENER_DOMAINS: frozenset[str] = frozenset(
    {
        "bit.ly",
        "buff.ly",
        "cutt.ly",
        "goo.gl",
        "is.gd",
        "ow.ly",
        "rb.gy",
        "rebrand.ly",
        "shorturl.at",
        "t.co",
        "tiny.cc",
        "tinyurl.com",
    }
)


SUSPICIOUS_URL_TOKENS: frozenset[str] = frozenset(
    {
        "account",
        "banking",
        "bonus",
        "confirm",
        "credential",
        "gift",
        "invoice",
        "login",
        "password",
        "payment",
        "secure",
        "signin",
        "suspended",
        "unlock",
        "update",
        "urgent",
        "verification",
        "verify",
        "wallet",
    }
)
