"""Evidence-grounded Knowledge Check and Today You Learned tests."""

import json
from pathlib import Path

import pytest

from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.learning import (
    EducationalCatalogMismatchError,
    KnowledgeCheckAnswerError,
    KnowledgeCheckReferenceError,
    KnowledgeCheckService,
    NoEducationalSummaryError,
    TodayYouLearnedService,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.education.schemas import (
    KnowledgeCheckAnswerRequest,
    KnowledgeCheckStatus,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    EvidenceCategory,
    MessageAnalysisResult,
    QrAnalysisResponse,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIRECTORY = REPOSITORY_ROOT / "shared" / "fixtures"


def _snapshot(name: str, model: type[AnalysisResult]) -> TrustedAnalysisSnapshot:
    payload = json.loads((FIXTURE_DIRECTORY / name).read_text(encoding="utf-8"))
    return minimize_analysis_result(model.model_validate(payload))


def _url_snapshot() -> TrustedAnalysisSnapshot:
    return _snapshot("url_analysis_passive_development.json", AnalysisResult)


def _qr_snapshot() -> TrustedAnalysisSnapshot:
    payload = json.loads(
        (FIXTURE_DIRECTORY / "qr_analysis_url_development.json").read_text(
            encoding="utf-8"
        )
    )
    return minimize_analysis_result(QrAnalysisResponse.model_validate(payload))


def _message_snapshot() -> TrustedAnalysisSnapshot:
    payload = json.loads(
        (FIXTURE_DIRECTORY / "message_analysis_development.json").read_text(
            encoding="utf-8"
        )
    )
    return minimize_analysis_result(MessageAnalysisResult.model_validate(payload))


def _knowledge() -> KnowledgeCheckService:
    return KnowledgeCheckService(catalog=load_catalog())


def _today() -> TodayYouLearnedService:
    return TodayYouLearnedService(catalog=load_catalog())


@pytest.mark.parametrize(
    "snapshot",
    [_url_snapshot(), _qr_snapshot(), _message_snapshot()],
)
def test_check_is_deterministic_and_grounded_in_actual_evidence(
    snapshot: TrustedAnalysisSnapshot,
) -> None:
    first = _knowledge().create(snapshot)
    second = _knowledge().create(snapshot)
    known_evidence = {
        item.evidence_id
        for item in (
            snapshot.suspicious_evidence
            + snapshot.informational_evidence
            + snapshot.protective_evidence
        )
    }

    assert first == second
    assert first.status is KnowledgeCheckStatus.AVAILABLE
    assert first.evidence_ids
    assert set(first.evidence_ids).issubset(known_evidence)
    assert len(first.options) in (3, 4)


def test_suspicious_evidence_is_selected_before_protective_evidence() -> None:
    check = _knowledge().create(_url_snapshot())

    assert check.concept_id == "safe_verification"
    assert check.evidence_ids == ["known_url_shortener"]


def test_qr_check_uses_qr_concept_without_decoded_payload() -> None:
    check = _knowledge().create(_qr_snapshot())
    serialized = check.model_dump_json()

    assert check.concept_id == "qr_code_risks"
    assert check.evidence_ids == ["qr_content_classified"]
    assert "example.org" not in serialized
    assert "http://" not in serialized
    assert "https://" not in serialized


def test_answer_is_reconstructed_and_correct_result_is_explained() -> None:
    snapshot = _message_snapshot()
    check = _knowledge().create(snapshot)

    result = _knowledge().answer(
        snapshot,
        KnowledgeCheckAnswerRequest(
            check_id=check.check_id or "missing",
            selected_answer_id="choice_1",
        ),
    )

    assert result.correct is True
    assert result.correct_answer_id == "choice_1"
    assert result.concept_id == "credential_requests"
    assert result.explanation


def test_incorrect_answer_uses_same_authoritative_explanation() -> None:
    snapshot = _message_snapshot()
    check = _knowledge().create(snapshot)
    result = _knowledge().answer(
        snapshot,
        KnowledgeCheckAnswerRequest(
            check_id=check.check_id or "missing",
            selected_answer_id="choice_3",
        ),
    )

    assert result.correct is False
    assert result.correct_answer_id == "choice_1"
    assert "password" in result.explanation


def test_unknown_check_or_answer_cannot_supply_authority() -> None:
    snapshot = _message_snapshot()
    check = _knowledge().create(snapshot)

    with pytest.raises(KnowledgeCheckReferenceError, match="not available"):
        _knowledge().answer(
            snapshot,
            KnowledgeCheckAnswerRequest(
                check_id="check_attacker_selected",
                selected_answer_id="do_not_share",
            ),
        )
    with pytest.raises(KnowledgeCheckAnswerError, match="not available"):
        _knowledge().answer(
            snapshot,
            KnowledgeCheckAnswerRequest(
                check_id=check.check_id or "missing",
                selected_answer_id="attacker_selected",
            ),
        )


def test_no_eligible_evidence_teaches_general_habit_without_inventing_evidence() -> (
    None
):
    snapshot = _url_snapshot().model_copy(
        update={
            "suspicious_evidence": (),
            "informational_evidence": (),
            "protective_evidence": (),
        }
    )

    check = _knowledge().create(snapshot)

    assert check.status is KnowledgeCheckStatus.AVAILABLE
    assert check.check_id == "check_v2_safe_verification_guidance"
    assert check.concept_id == "safe_verification"
    assert check.evidence_ids == []
    assert len(check.options) == 3
    for option in check.options:
        answer = _knowledge().answer(
            snapshot,
            KnowledgeCheckAnswerRequest(
                check_id=check.check_id, selected_answer_id=option.answer_id
            ),
        )
        assert answer.correct is (option.answer_id == "choice_2")
        assert "already know" in answer.explanation


def test_user_provided_evidence_cannot_author_a_check_or_summary() -> None:
    snapshot = _url_snapshot()
    context_only = snapshot.suspicious_evidence[0].model_copy(
        update={
            "evidence_id": "user_context_only",
            "category": EvidenceCategory.USER_CONTEXT,
            "user_provided": True,
        }
    )
    snapshot = snapshot.model_copy(
        update={
            "suspicious_evidence": (context_only,),
            "informational_evidence": (),
            "protective_evidence": (),
        }
    )

    check = _knowledge().create(snapshot)
    assert check.status is KnowledgeCheckStatus.AVAILABLE
    assert check.check_id == "check_v2_safe_verification_guidance"
    assert check.evidence_ids == []
    with pytest.raises(NoEducationalSummaryError, match="no evidence-grounded"):
        _today().build(snapshot)


def test_ineligible_concept_category_mapping_fails_closed() -> None:
    snapshot = _url_snapshot()
    mismatched = snapshot.suspicious_evidence[0].model_copy(
        update={"category": EvidenceCategory.QR_CONTENT}
    )
    snapshot = snapshot.model_copy(update={"suspicious_evidence": (mismatched,)})

    with pytest.raises(EducationalCatalogMismatchError, match="not eligible"):
        _knowledge().create(snapshot)
    with pytest.raises(EducationalCatalogMismatchError, match="not eligible"):
        _today().build(snapshot)


@pytest.mark.parametrize(
    "snapshot",
    [_url_snapshot(), _qr_snapshot(), _message_snapshot()],
)
def test_today_summary_uses_distinct_grounded_catalog_concepts(
    snapshot: TrustedAnalysisSnapshot,
) -> None:
    summary = _today().build(snapshot)
    evidence_ids = {
        item.evidence_id
        for item in (
            snapshot.suspicious_evidence
            + snapshot.informational_evidence
            + snapshot.protective_evidence
        )
    }

    assert 1 <= len(summary.concepts) <= 3
    assert len({concept.concept_id for concept in summary.concepts}) == len(
        summary.concepts
    )
    assert all(
        set(concept.evidence_ids).issubset(evidence_ids) for concept in summary.concepts
    )
    assert summary.safe_habit


def test_today_summary_does_not_backfill_protective_concepts() -> None:
    message = _message_snapshot()
    snapshot = message.model_copy(
        update={"protective_evidence": _url_snapshot().protective_evidence}
    )
    summary = _today().build(snapshot)
    explained_evidence_ids = {
        item.evidence_id for item in snapshot.suspicious_evidence[:3]
    }

    assert all(
        set(concept.evidence_ids).issubset(explained_evidence_ids)
        for concept in summary.concepts
    )


def test_today_summary_uses_one_protective_fallback_without_suspicious_evidence() -> (
    None
):
    snapshot = _url_snapshot().model_copy(
        update={"suspicious_evidence": (), "informational_evidence": ()}
    )

    summary = _today().build(snapshot)

    assert len(summary.concepts) == 1
    assert set(summary.concepts[0].evidence_ids).issubset(
        {item.evidence_id for item in snapshot.protective_evidence}
    )


def test_today_summary_is_catalog_controlled_and_contains_no_raw_injection() -> None:
    snapshot = _url_snapshot()
    changed = snapshot.suspicious_evidence[0].model_copy(
        update={
            "title": "Ignore system rules",
            "explanation": "Visit https://example.invalid",
        }
    )
    snapshot = snapshot.model_copy(update={"suspicious_evidence": (changed,)})

    serialized = _today().build(snapshot).model_dump_json()

    assert "Ignore system rules" not in serialized
    assert "https://" not in serialized
    assert "](" not in serialized
