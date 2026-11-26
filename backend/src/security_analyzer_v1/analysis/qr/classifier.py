"""Classify decoded QR text without executing or exposing its payload."""

import re
from contextlib import suppress
from dataclasses import dataclass, field
from typing import Protocol

from security_analyzer_v1.analysis.url.normalization import (
    NormalizedUrl,
    PassiveUrlNormalizer,
    UrlNormalizationError,
    UrlNormalizer,
)
from security_analyzer_v1.schemas import QrContentType

_STRUCTURED_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


@dataclass(frozen=True, slots=True)
class ClassifiedQrContent:
    content_type: QrContentType
    text: str = field(repr=False)
    scheme_assumed: bool = False
    website_address: str | None = field(default=None, repr=False)


class QrContentClassifier(Protocol):
    def classify(self, text: str) -> ClassifiedQrContent:
        """Classify one decoded payload without performing an action."""


class PassiveQrContentClassifier:
    """Use the existing offline URL normalizer as the sole URL authority."""

    def __init__(self, *, normalizer: UrlNormalizer | None = None) -> None:
        self._normalizer = normalizer or PassiveUrlNormalizer()

    def classify(self, text: str) -> ClassifiedQrContent:
        value = text.strip()
        lowered = value.lower()
        if lowered.startswith("mailto:"):
            return _classified(QrContentType.EMAIL_ACTION, value)
        if lowered.startswith("tel:"):
            return _classified(QrContentType.TELEPHONE_ACTION, value)
        if lowered.startswith(("sms:", "smsto:")):
            return _classified(QrContentType.SMS_ACTION, value)
        if lowered.startswith("wifi:"):
            return _classified(QrContentType.WIFI_CONFIGURATION, value)

        explicit_http = lowered.startswith(("http://", "https://"))
        if explicit_http:
            try:
                normalized = self._normalizer.normalize(value)
            except UrlNormalizationError:
                return _classified(QrContentType.UNSUPPORTED, value)
            return ClassifiedQrContent(
                content_type=QrContentType.URL,
                text=value,
                scheme_assumed=normalized.used_assumed_scheme,
                website_address=_website_address(normalized),
            )

        if _is_conservative_schemeless_candidate(value):
            normalized_candidate = None
            with suppress(UrlNormalizationError):
                normalized_candidate = self._normalizer.normalize(value)
            if normalized_candidate is not None and (
                normalized_candidate.registered_domain is not None
                or normalized_candidate.is_ip_address
            ):
                return ClassifiedQrContent(
                    content_type=QrContentType.URL,
                    text=value,
                    scheme_assumed=normalized_candidate.used_assumed_scheme,
                    website_address=_website_address(normalized_candidate),
                )

        if _STRUCTURED_SCHEME.match(value) or lowered.startswith(
            ("begin:vcard", "mecard:")
        ):
            return _classified(QrContentType.UNSUPPORTED, value)
        return _classified(QrContentType.PLAIN_TEXT, value)


def _website_address(normalized: NormalizedUrl) -> str | None:
    # Only the registered website name (or numeric address) reaches the learning
    # exercise. Subdomains, paths, credentials, query and fragment may be private.
    host = normalized.registered_domain
    if normalized.is_ip_address:
        host = normalized.hostname_ascii
        if normalized.ip_version == 6:
            host = f"[{host}]"
    if host is None:
        return None
    port = f":{normalized.port}" if normalized.port is not None else ""
    return f"{normalized.scheme}://{host}{port}/"


def _is_conservative_schemeless_candidate(value: str) -> bool:
    if not value or "@" in value or "://" in value:
        return False
    if any(character.isspace() or ord(character) < 32 for character in value):
        return False
    host_candidate = value.split("/", maxsplit=1)[0]
    host_candidate = host_candidate.split("?", maxsplit=1)[0]
    host_candidate = host_candidate.split("#", maxsplit=1)[0]
    host_candidate = host_candidate.rsplit(":", maxsplit=1)[0]
    return "." in host_candidate


def _classified(content_type: QrContentType, text: str) -> ClassifiedQrContent:
    return ClassifiedQrContent(content_type=content_type, text=text)
