"""Reuse the passive URL service for a bounded message URL batch."""

from dataclasses import dataclass

from pydantic import ValidationError

from security_analyzer_v1.analysis.message.url_extraction import (
    MessageUrlExtraction,
)
from security_analyzer_v1.analysis.url.normalization import UrlNormalizationError
from security_analyzer_v1.schemas import (
    MessageUrlAnalysis,
    UrlAnalysisRequest,
    UrlProcessingSummary,
    UrlSubanalysisFailure,
)
from security_analyzer_v1.services import UrlAnalysisProvider


@dataclass(frozen=True, slots=True)
class MessageUrlBatch:
    summary: UrlProcessingSummary
    analyses: tuple[MessageUrlAnalysis, ...]


class MessageUrlBatchAnalyzer:
    def __init__(self, *, url_provider: UrlAnalysisProvider) -> None:
        self._url_provider = url_provider

    def analyze(self, extraction: MessageUrlExtraction) -> MessageUrlBatch:
        outcomes: list[MessageUrlAnalysis] = []
        analyzed_count = 0
        failed_count = 0
        for candidate in extraction.candidates:
            try:
                request = UrlAnalysisRequest(url=candidate.value, user_context=None)
                result = self._url_provider.analyze(request)
            except (ValidationError, UrlNormalizationError):
                failed_count += 1
                outcomes.append(
                    MessageUrlAnalysis(
                        occurrence_index=candidate.occurrence_index,
                        analysis=None,
                        failure=UrlSubanalysisFailure(
                            code="invalid_extracted_url",
                            summary=(
                                "One extracted link could not be normalized safely."
                            ),
                        ),
                    )
                )
            except Exception:
                failed_count += 1
                outcomes.append(
                    MessageUrlAnalysis(
                        occurrence_index=candidate.occurrence_index,
                        analysis=None,
                        failure=UrlSubanalysisFailure(
                            code="url_analysis_unavailable",
                            summary="One extracted link could not be analyzed.",
                        ),
                    )
                )
            else:
                analyzed_count += 1
                outcomes.append(
                    MessageUrlAnalysis(
                        occurrence_index=candidate.occurrence_index,
                        analysis=result,
                        failure=None,
                    )
                )

        return MessageUrlBatch(
            summary=UrlProcessingSummary(
                detected_count=extraction.detected_count,
                unique_count=extraction.unique_count,
                analyzed_count=analyzed_count,
                skipped_count=extraction.skipped_count,
                failed_count=failed_count,
            ),
            analyses=tuple(outcomes),
        )
