"""Export deterministic cross-client analysis fixtures."""

import argparse
import base64
import json
import sys
from datetime import UTC, datetime
from importlib import import_module
from io import BytesIO
from pathlib import Path
from typing import Any
from uuid import UUID

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SOURCE = REPOSITORY_ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SOURCE))

FIXTURE_ID = UUID("00000000-0000-4000-8000-000000000001")
QR_FIXTURE_ID = UUID("00000000-0000-4000-8000-000000000002")
MESSAGE_FIXTURE_ID = UUID("00000000-0000-4000-8000-000000000003")
FIXTURE_TIME = datetime(2026, 1, 1, tzinfo=UTC)
SAFE_QR_TEXT = "www.example.com/security-check"
GENERATED_FIXTURES: dict[str, bytes] = {}


def write_json_fixture(name: str, payload: dict[str, Any]) -> None:
    GENERATED_FIXTURES[name] = (json.dumps(payload, indent=2) + "\n").encode("utf-8")


def build_safe_qr_png() -> bytes:
    from PIL import Image

    zxingcpp: Any = import_module("zxingcpp")
    barcode = zxingcpp.create_barcode(SAFE_QR_TEXT, zxingcpp.BarcodeFormat.QRCode)
    image = Image.fromarray(barcode.to_image(scale=4))
    output = BytesIO()
    try:
        image.save(output, format="PNG")
        return output.getvalue()
    finally:
        image.close()
        output.close()


def build_fixtures() -> dict[str, bytes]:
    GENERATED_FIXTURES.clear()
    from security_analyzer_v1.analysis.message.result_builder import (
        MessageResultBuilder,
    )
    from security_analyzer_v1.analysis.message.service import MessageAnalysisService
    from security_analyzer_v1.analysis.qr.result_builder import PassiveQrResultBuilder
    from security_analyzer_v1.analysis.qr.service import QrAnalysisService
    from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
    from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer
    from security_analyzer_v1.analysis.url.result_builder import (
        PassiveUrlResultBuilder,
    )
    from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
    from security_analyzer_v1.analysis.url.vector import (
        URL_FEATURE_CONTRACT,
        LexicalUrlFeatureVectorBuilder,
    )
    from security_analyzer_v1.education.catalog import load_catalog
    from security_analyzer_v1.education.investigator import DeterministicInvestigator
    from security_analyzer_v1.education.learning import (
        KnowledgeCheckService,
        TodayYouLearnedService,
    )
    from security_analyzer_v1.education.references import minimize_analysis_result
    from security_analyzer_v1.education.schemas import (
        KnowledgeCheckAnswerRequest,
        LearnTopicDetailResponse,
        LearnTopicListResponse,
    )
    from security_analyzer_v1.schemas import (
        MessageAnalysisRequest,
        MessageType,
        QrAnalysisRequest,
        QrImageMediaType,
        SenderRecognition,
        UrlAnalysisRequest,
        UserContext,
    )

    service = PassiveUrlAnalysisService(
        result_builder=PassiveUrlResultBuilder(
            id_factory=lambda: FIXTURE_ID,
            clock=lambda: FIXTURE_TIME,
        )
    )
    result = service.analyze(UrlAnalysisRequest(url="https://bit.ly/security-check"))
    write_json_fixture(
        "url_analysis_passive_development.json",
        result.model_dump(mode="json"),
    )
    normalized = PassiveUrlNormalizer().normalize(
        "https://user@paypal-login.example.com:8443/verify/account%2Flogin"
        "?confirm=value"
    )
    features = LexicalUrlFeatureExtractor().extract(normalized)
    vector = LexicalUrlFeatureVectorBuilder().build(features)
    write_json_fixture(
        "url_feature_vector_contract.json",
        {
            "fixture_version": "url-feature-vector-fixture-1.0.0",
            "source_url": (
                "https://user@paypal-login.example.com:8443/verify/"
                "account%2Flogin?confirm=value"
            ),
            "feature_schema_version": vector.schema_version,
            "preprocessing_version": vector.preprocessing_version,
            "features": [
                {
                    "name": definition.name,
                    "logical_type": definition.logical_type.value,
                    "value": value,
                }
                for definition, value in zip(
                    URL_FEATURE_CONTRACT, vector.values, strict=True
                )
            ],
        },
    )

    catalog = load_catalog()
    snapshot = minimize_analysis_result(result)
    investigator_result = DeterministicInvestigator(catalog=catalog).investigate(
        snapshot
    )
    knowledge_service = KnowledgeCheckService(catalog=catalog)
    knowledge_result = knowledge_service.create(snapshot)
    if knowledge_result.check_id is None or knowledge_result.concept_id is None:
        raise RuntimeError("canonical URL fixture must produce a Knowledge Check")
    # Answer the generated question, not the old topic's unrelated question.
    answers = [
        knowledge_service.answer(
            snapshot,
            KnowledgeCheckAnswerRequest(
                check_id=knowledge_result.check_id,
                selected_answer_id=option.answer_id,
            ),
        )
        for option in knowledge_result.options
    ]
    correct_answers = [answer for answer in answers if answer.correct]
    if len(correct_answers) != 1:
        raise RuntimeError("canonical Knowledge Check must have one correct answer")
    answer_result = correct_answers[0]
    today_result = TodayYouLearnedService(catalog=catalog).build(snapshot)
    write_json_fixture(
        "investigator_url_deterministic.json",
        investigator_result.model_dump(mode="json"),
    )
    write_json_fixture(
        "knowledge_check_url.json",
        knowledge_result.model_dump(mode="json"),
    )
    write_json_fixture(
        "knowledge_check_answer_url_correct.json",
        answer_result.model_dump(mode="json"),
    )
    write_json_fixture(
        "today_you_learned_url.json",
        today_result.model_dump(mode="json"),
    )
    learn_topic = catalog.topic("understanding_url_structure")
    if learn_topic is None:
        raise RuntimeError("canonical Learn topic is missing")
    write_json_fixture(
        "learn_topics.json",
        LearnTopicListResponse(
            topics=[topic.to_summary() for topic in catalog.topics]
        ).model_dump(mode="json"),
    )
    write_json_fixture(
        "learn_topic_url_structure.json",
        LearnTopicDetailResponse(topic=learn_topic.to_detail()).model_dump(mode="json"),
    )

    qr_bytes = build_safe_qr_png()
    qr_image_path = REPOSITORY_ROOT / "shared" / "fixtures" / "qr_url_example_com.png"
    GENERATED_FIXTURES[qr_image_path.name] = qr_bytes
    qr_service = QrAnalysisService(
        url_provider=service,
        result_builder=PassiveQrResultBuilder(
            id_factory=lambda: QR_FIXTURE_ID,
            clock=lambda: FIXTURE_TIME,
        ),
    )
    qr_result = qr_service.analyze(
        QrAnalysisRequest(
            filename=qr_image_path.name,
            declared_media_type=QrImageMediaType.PNG,
            image_base64=base64.b64encode(qr_bytes).decode("ascii"),
        )
    )
    write_json_fixture(
        "qr_analysis_url_development.json",
        qr_result.model_dump(mode="json"),
    )

    message_service = MessageAnalysisService(
        url_provider=service,
        result_builder=MessageResultBuilder(
            id_factory=lambda: MESSAGE_FIXTURE_ID,
            clock=lambda: FIXTURE_TIME,
        ),
    )
    message_result = message_service.analyze(
        MessageAnalysisRequest(
            message_type=MessageType.SMS,
            body=(
                "TEST FIXTURE: Act now and enter your password at "
                "https://user@paypal-login.example.com/verify"
            ),
            user_context=UserContext(
                expected=False,
                sender_recognition=SenderRecognition.UNKNOWN,
            ),
        )
    )
    write_json_fixture(
        "message_analysis_development.json",
        message_result.model_dump(mode="json"),
    )
    return dict(GENERATED_FIXTURES)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    generated = build_fixtures()
    mismatches = []
    for name, content in generated.items():
        destination = REPOSITORY_ROOT / "shared" / "fixtures" / name
        if args.check:
            if not destination.is_file() or destination.read_bytes() != content:
                mismatches.append(name)
        else:
            destination.write_bytes(content)
    if mismatches:
        raise SystemExit("Fixture drift: " + ", ".join(mismatches))
    print(
        f"{len(generated)} contract fixtures {'verified' if args.check else 'exported'}."
    )


if __name__ == "__main__":
    main()
