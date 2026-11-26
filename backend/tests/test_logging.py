"""Privacy-safe structured logging tests."""

import json
import logging

from security_analyzer_v1.education.api import privacy_safe_log_path
from security_analyzer_v1.logging_config import JsonFormatter


def test_json_formatter_includes_only_allowlisted_request_fields() -> None:
    record = logging.LogRecord(
        name="security_analyzer_v1",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="request_completed",
        args=(),
        exc_info=None,
    )
    record.request_id = "request-1"
    record.method = "POST"
    record.path = "/api/v1/analyses/url"
    record.status_code = 200
    record.duration_ms = 1.25
    record.raw_url = "https://example.com/private?token=secret"
    record.authorization = "Bearer private"
    record.temporary_session = "A" * 43
    record.analysis_reference = "00000000-0000-4000-8000-000000000041"

    payload = json.loads(JsonFormatter().format(record))

    assert payload["request_id"] == "request-1"
    assert payload["path"] == "/api/v1/analyses/url"
    assert "raw_url" not in payload
    assert "authorization" not in payload
    assert "temporary_session" not in payload
    assert "analysis_reference" not in payload
    assert "secret" not in json.dumps(payload)


def test_private_resource_identifiers_are_redacted_from_log_paths() -> None:
    identifier = "00000000-0000-4000-8000-000000000041"

    assert privacy_safe_log_path(f"/api/v1/history/{identifier}") == (
        "/api/v1/history/{resource_id}"
    )
    assert privacy_safe_log_path(f"/api/v1/analyses/{identifier}/save") == (
        "/api/v1/analyses/{resource_id}/save"
    )
    assert privacy_safe_log_path("/api/v1/health") == "/api/v1/health"
    assert (
        privacy_safe_log_path("/api/v2/learning/content/private-looking-id")
        == "/api/v2/learning/content/{content_id}"
    )
