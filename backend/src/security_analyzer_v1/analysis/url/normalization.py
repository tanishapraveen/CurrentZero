"""Strict, offline URL normalization and registered-domain extraction."""

import ipaddress
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol
from urllib.parse import SplitResult, urlsplit, urlunsplit

import idna
import tldextract
from tldextract.tldextract import ExtractResult

_SUPPORTED_SCHEMES = frozenset({"http", "https"})
_UNRESERVED_CHARACTERS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
)
_PERCENT_ESCAPE = re.compile(r"%([0-9A-Fa-f]{2})")

# A bundled Public Suffix List snapshot is used. Empty suffix-list URLs are a
# deliberate security boundary: URL analysis must never fetch PSL data or the
# submitted destination at runtime.
_OFFLINE_DOMAIN_EXTRACTOR = tldextract.TLDExtract(
    cache_dir=None,
    suffix_list_urls=(),
    include_psl_private_domains=False,
)


class UrlNormalizationError(ValueError):
    """Raised when a URL cannot be safely normalized for passive analysis."""


@dataclass(frozen=True, slots=True)
class NormalizedUrl:
    """Normalized request-lifetime URL components.

    User-information values are deliberately discarded. The normalized URL is
    never returned by the API or logged, and query/path values are excluded from
    the dataclass representation to reduce accidental diagnostic disclosure.
    """

    normalized_url: str = field(repr=False)
    scheme: str
    hostname_ascii: str
    hostname_unicode: str
    registered_domain: str | None
    public_suffix: str | None
    subdomain: str | None
    port: int | None
    path: str = field(repr=False)
    query: str = field(repr=False)
    fragment: str = field(repr=False)
    used_assumed_scheme: bool
    has_userinfo: bool
    has_password: bool
    has_explicit_port: bool
    is_ip_address: bool
    ip_version: int | None
    uses_idn: bool


class UrlNormalizer(Protocol):
    def normalize(self, value: str) -> NormalizedUrl:
        """Validate and normalize one URL without external network access."""


class PassiveUrlNormalizer:
    """Normalize HTTP(S) URLs using IDNA 2008 and an offline PSL snapshot."""

    def __init__(
        self,
        *,
        domain_extractor: Callable[[str], ExtractResult] | None = None,
    ) -> None:
        self._domain_extractor = domain_extractor or _OFFLINE_DOMAIN_EXTRACTOR

    def normalize(self, value: str) -> NormalizedUrl:
        raw_value = value.strip()
        if not raw_value:
            raise UrlNormalizationError("Enter a URL")
        if any(character.isspace() or ord(character) < 32 for character in raw_value):
            raise UrlNormalizationError(
                "Enter a URL without spaces or control characters"
            )

        used_assumed_scheme = "://" not in raw_value
        candidate = raw_value if not used_assumed_scheme else f"https://{raw_value}"
        parsed = self._split(candidate)
        scheme = parsed.scheme.lower()
        if scheme not in _SUPPORTED_SCHEMES:
            raise UrlNormalizationError("Only HTTP and HTTPS URLs are supported")

        raw_hostname = parsed.hostname
        if not raw_hostname:
            raise UrlNormalizationError("Enter a URL with a valid hostname")
        if raw_hostname.endswith(".."):
            raise UrlNormalizationError("Enter a URL with a valid hostname")
        raw_hostname = raw_hostname.removesuffix(".")

        (
            hostname_ascii,
            hostname_unicode,
            is_ip_address,
            ip_version,
            uses_idn,
        ) = self._normalize_hostname(raw_hostname)

        port = self._read_port(parsed)
        has_explicit_port = port is not None
        has_userinfo = "@" in parsed.netloc
        has_password = parsed.password is not None
        registered_domain, public_suffix, subdomain = self._domain_parts(
            hostname_ascii,
            is_ip_address=is_ip_address,
        )

        normalized_path = _normalize_percent_encoding(parsed.path or "/")
        normalized_query = _normalize_percent_encoding(parsed.query)
        normalized_fragment = _normalize_percent_encoding(parsed.fragment)
        normalized_port = port
        if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
            normalized_port = None
        normalized_host = f"[{hostname_ascii}]" if ip_version == 6 else hostname_ascii
        normalized_netloc = normalized_host
        if normalized_port is not None:
            normalized_netloc = f"{normalized_netloc}:{normalized_port}"
        normalized_url = urlunsplit(
            (
                scheme,
                normalized_netloc,
                normalized_path,
                normalized_query,
                normalized_fragment,
            )
        )

        return NormalizedUrl(
            normalized_url=normalized_url,
            scheme=scheme,
            hostname_ascii=hostname_ascii,
            hostname_unicode=hostname_unicode,
            registered_domain=registered_domain,
            public_suffix=public_suffix,
            subdomain=subdomain,
            port=port,
            path=normalized_path,
            query=normalized_query,
            fragment=normalized_fragment,
            used_assumed_scheme=used_assumed_scheme,
            has_userinfo=has_userinfo,
            has_password=has_password,
            has_explicit_port=has_explicit_port,
            is_ip_address=is_ip_address,
            ip_version=ip_version,
            uses_idn=uses_idn,
        )

    @staticmethod
    def _split(candidate: str) -> SplitResult:
        try:
            parsed = urlsplit(candidate)
            _ = parsed.port
        except ValueError as error:
            raise UrlNormalizationError(
                "Enter a URL with a valid host and port"
            ) from error
        return parsed

    @staticmethod
    def _read_port(parsed: SplitResult) -> int | None:
        try:
            return parsed.port
        except ValueError as error:
            raise UrlNormalizationError(
                "Enter a URL with a valid host and port"
            ) from error

    @staticmethod
    def _normalize_hostname(
        raw_hostname: str,
    ) -> tuple[str, str, bool, int | None, bool]:
        try:
            address = ipaddress.ip_address(raw_hostname)
        except ValueError:
            address = None

        if address is not None:
            canonical = address.compressed.lower()
            return canonical, canonical, True, address.version, False

        try:
            hostname_ascii = (
                idna.encode(
                    raw_hostname,
                    uts46=True,
                    std3_rules=True,
                )
                .decode("ascii")
                .lower()
            )
            hostname_unicode = idna.decode(hostname_ascii.encode("ascii"))
        except (idna.IDNAError, UnicodeError) as error:
            raise UrlNormalizationError("Enter a URL with a valid hostname") from error

        if len(hostname_ascii) > 253:
            raise UrlNormalizationError("Enter a URL with a valid hostname")
        uses_idn = hostname_ascii != hostname_unicode or any(
            ord(character) > 127 for character in raw_hostname
        )
        return hostname_ascii, hostname_unicode, False, None, uses_idn

    def _domain_parts(
        self,
        hostname_ascii: str,
        *,
        is_ip_address: bool,
    ) -> tuple[str | None, str | None, str | None]:
        if is_ip_address:
            return None, None, None

        extracted = self._domain_extractor(hostname_ascii)
        public_suffix = extracted.suffix or None
        registered_domain = extracted.top_domain_under_public_suffix or None
        subdomain = extracted.subdomain or None
        return registered_domain, public_suffix, subdomain


def _normalize_percent_encoding(value: str) -> str:
    def replace_escape(match: re.Match[str]) -> str:
        byte_value = int(match.group(1), 16)
        character = chr(byte_value)
        if character in _UNRESERVED_CHARACTERS:
            return character
        return f"%{byte_value:02X}"

    return _PERCENT_ESCAPE.sub(replace_escape, value)
