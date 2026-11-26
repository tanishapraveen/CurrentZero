"""Compatibility alias for canonical runtime URL-text preprocessing.

The canonical module object is exposed directly so research monkeypatch/parity
tests exercise the same globals and implementation used by the backend.
"""

import sys

from security_analyzer_v1.analysis.url import empirical_preprocessing as _canonical
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    CODE as CODE,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    EMAIL as EMAIL,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    EMBEDDED_URL as EMBEDDED_URL,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    FRAGMENT_PRESENT as FRAGMENT_PRESENT,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    IPV4_HOST as IPV4_HOST,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    IPV6_HOST as IPV6_HOST,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    NUMERIC_ID as NUMERIC_ID,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    PHONE as PHONE,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    PRIVATE_ID as PRIVATE_ID,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    QUERY_VALUE as QUERY_VALUE,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    TOKEN as TOKEN,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    URL_TEXT_NORMALIZATION_VERSION as URL_TEXT_NORMALIZATION_VERSION,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    URL_TEXT_PRIVACY_POLICY_VERSION as URL_TEXT_PRIVACY_POLICY_VERSION,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    USERINFO_PRESENT as USERINFO_PRESENT,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    UUID as UUID,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    DomainRepresentation as DomainRepresentation,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    QueryKeyCategory as QueryKeyCategory,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    SuffixMode as SuffixMode,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    UrlTextBundle as UrlTextBundle,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    UrlTextNormalizationError as UrlTextNormalizationError,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    query_key_category as query_key_category,
)
from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    transform_url_text as transform_url_text,
)

sys.modules[__name__] = _canonical
