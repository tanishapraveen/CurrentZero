"""Message URL extraction, bounds, reuse, and safe failure tests."""

from time import perf_counter
from unittest.mock import patch

import pytest

from security_analyzer_v1.analysis.message.url_analysis import (
    MessageUrlBatchAnalyzer,
)
from security_analyzer_v1.analysis.message.url_extraction import MessageUrlExtractor
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import MAX_MESSAGE_BODY_LENGTH, RiskLevel


def test_extracts_http_https_and_www_in_normalized_first_occurrence_order() -> None:
    body = (
        "First HTTPS://Example.com/a, then www.example.org/path. "
        "Duplicate https://example.com/a and final http://example.net."
    )

    result = MessageUrlExtractor().extract(body)

    assert result.detected_count == 4
    assert result.unique_count == 3
    assert result.skipped_count == 0
    assert [item.value for item in result.candidates] == [
        "HTTPS://Example.com/a",
        "www.example.org/path",
        "http://example.net",
    ]
    assert [item.occurrence_index for item in result.candidates] == sorted(
        item.occurrence_index for item in result.candidates
    )


def test_balanced_path_punctuation_is_preserved_and_sentence_marks_trimmed() -> None:
    result = MessageUrlExtractor().extract(
        "See https://example.com/a_(b), then https://example.org/test)."
    )

    assert [item.value for item in result.candidates] == [
        "https://example.com/a_(b)",
        "https://example.org/test",
    ]


def test_email_domains_and_bare_domains_are_not_extracted() -> None:
    body = (
        "Email person@www.example.com or person@example.net. "
        "A bare example.org/path is intentionally deferred."
    )

    result = MessageUrlExtractor().extract(body)

    assert result.detected_count == 0
    assert result.candidates == ()


def test_reviewed_bare_shorteners_are_extracted_without_general_bare_domains() -> None:
    result = MessageUrlExtractor().extract(
        "Use bit.ly for the request, not example.com or person@t.co."
    )

    assert result.detected_count == 1
    assert [item.value for item in result.candidates] == ["bit.ly"]


def test_screenshot_mode_accepts_psl_validated_bare_domains() -> None:
    result = MessageUrlExtractor(include_bare_domains=True).extract(
        "Consultez example.com, bit.ly, but not notes.txt or person@example.net."
    )

    assert [item.value for item in result.candidates] == ["example.com", "bit.ly"]


def test_more_than_ten_unique_urls_are_bounded_and_reported() -> None:
    body = " ".join(f"https://example{i}.com/path" for i in range(12))

    result = MessageUrlExtractor().extract(body)

    assert result.detected_count == 12
    assert result.unique_count == 12
    assert len(result.candidates) == 10
    assert result.skipped_count == 2
    assert result.candidates[0].value == "https://example0.com/path"
    assert result.candidates[-1].value == "https://example9.com/path"


def test_extracted_url_repr_does_not_echo_private_value() -> None:
    private_value = "https://example.com/private?token=fixture-secret"
    result = MessageUrlExtractor().extract(private_value)

    assert private_value not in repr(result)
    assert private_value not in repr(result.candidates[0])


def test_url_batch_reuses_passive_pipeline_without_destination_contact() -> None:
    extraction = MessageUrlExtractor().extract(
        "Review https://example.com and https://bit.ly/security-check"
    )
    with patch("socket.socket.connect", side_effect=AssertionError("network used")):
        batch = MessageUrlBatchAnalyzer(
            url_provider=PassiveUrlAnalysisService()
        ).analyze(extraction)

    assert batch.summary.analyzed_count == 2
    assert batch.summary.failed_count == 0
    assert len(batch.analyses) == 2
    assert batch.analyses[0].analysis is not None
    assert batch.analyses[0].analysis.risk is not None
    assert batch.analyses[0].analysis.risk.level is RiskLevel.LOW_RISK
    assert batch.analyses[1].analysis is not None
    assert batch.analyses[1].analysis.risk is not None
    assert batch.analyses[1].analysis.risk.level is RiskLevel.CAUTION


def test_malformed_and_provider_failures_are_safe_subanalysis_failures() -> None:
    malformed = MessageUrlExtractor().extract("Broken https:///missing-host")
    malformed_batch = MessageUrlBatchAnalyzer(
        url_provider=PassiveUrlAnalysisService()
    ).analyze(malformed)
    assert malformed_batch.summary.failed_count == 1
    assert malformed_batch.analyses[0].failure is not None
    assert malformed_batch.analyses[0].failure.code == "invalid_extracted_url"
    assert "missing-host" not in repr(malformed_batch)

    class FailingProvider:
        def analyze(self, request):  # type: ignore[no-untyped-def]
            raise RuntimeError("private provider failure")

    valid = MessageUrlExtractor().extract("https://example.com/private")
    failed_batch = MessageUrlBatchAnalyzer(url_provider=FailingProvider()).analyze(
        valid
    )
    assert failed_batch.summary.failed_count == 1
    assert failed_batch.analyses[0].failure is not None
    assert failed_batch.analyses[0].failure.code == "url_analysis_unavailable"
    assert "private provider failure" not in repr(failed_batch)


def test_long_hostile_input_is_linear_and_bounded() -> None:
    body = "a" * MAX_MESSAGE_BODY_LENGTH

    started = perf_counter()
    result = MessageUrlExtractor().extract(body)
    duration = perf_counter() - started

    assert result.detected_count == 0
    assert duration < 1.0


def test_over_limit_body_is_rejected_before_scanning() -> None:
    with pytest.raises(ValueError, match="supported length"):
        MessageUrlExtractor().extract("a" * (MAX_MESSAGE_BODY_LENGTH + 1))
