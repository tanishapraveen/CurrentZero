"""PostgreSQL authorization tests for analysis ownership and transfer."""

from __future__ import annotations

import io
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from typing import Any, cast

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from security_analyzer_v1.accounts.api import CSRF_HEADER
from security_analyzer_v1.analysis.screenshot.executor import (
    OcrExecutionResult,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
)
from security_analyzer_v1.analysis.screenshot.service import ScreenshotAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.ownership.access import NATIVE_ANONYMOUS_HEADER
from security_analyzer_v1.persistence.repositories import TransferOperationRepository

AccountClient = tuple[TestClient, Any, Any]
EMAIL = "ownership@example.test"
PASSWORD = "ownership password exactly entered"
IDEMPOTENCY_KEY = "transfer_idempotency_key_000000000001"
OCR_HEADER = (
    "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\t"
    "width\theight\tconf\ttext\n"
)


class _ScreenshotExecutor:
    async def recognize(self, _pgm_bytes: bytes) -> OcrExecutionResult:
        words = ["Please", "act", "now", "and", "send", "your", "password"]
        rows = "".join(
            f"5\t1\t1\t1\t1\t{index}\t0\t0\t10\t10\t96\t{word}\n"
            for index, word in enumerate(words, start=1)
        )
        return OcrExecutionResult(
            tsv=(OCR_HEADER + rows).encode(),
            diagnostic_truncated=False,
        )


class _NoScreenshotQr:
    def extract(self, _image: Image.Image) -> ScreenshotQrExtraction:
        return ScreenshotQrExtraction(payloads=(), detected_count=0, truncated=False)


def _screenshot_png() -> bytes:
    image = Image.new("RGB", (64, 32), "white")
    output = io.BytesIO()
    image.save(output, format="PNG")
    image.close()
    return output.getvalue()


def _register(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": EMAIL, "password": PASSWORD},
    )
    assert response.status_code == 202


def _web_login(client: TestClient) -> dict[str, object]:
    response = client.post(
        "/api/v1/auth/web/login",
        json={"email": EMAIL, "password": PASSWORD},
    )
    assert response.status_code == 200
    return cast(dict[str, object], response.json())


def _native_login(client: TestClient) -> str:
    response = client.post(
        "/api/v1/auth/native/login",
        json={"email": EMAIL, "password": PASSWORD},
    )
    assert response.status_code == 200
    return str(response.json()["access_token"])


def _analyze_url(client: TestClient, headers: dict[str, str]) -> str:
    response = client.post(
        "/api/v1/analyses/url",
        headers=headers,
        json={"url": "https://signin.example.test/account/verify"},
    )
    assert response.status_code == 200, response.text
    return str(response.json()["analysis_id"])


@pytest.mark.postgres
def test_web_analysis_requires_bound_csrf_and_transfer_defaults_to_none(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    bootstrap = client.post("/api/v1/anonymous/web")
    anonymous_csrf = bootstrap.json()["csrf_token"]

    assert (
        client.post(
            "/api/v1/analyses/url",
            json={"url": "https://example.test"},
        ).status_code
        == 403
    )
    analysis_id = _analyze_url(client, {CSRF_HEADER: anonymous_csrf})
    _register(client)
    login = _web_login(client)
    assert cast(dict[str, object], login["user"])["email_verified"] is False

    preview = client.get("/api/v1/transfer/preview")
    assert preview.status_code == 200
    assert preview.json()["selected_analysis_ids"] == []
    assert [item["analysis_id"] for item in preview.json()["candidates"]] == [
        analysis_id
    ]

    transfer = client.post(
        "/api/v1/transfer",
        headers={
            CSRF_HEADER: str(login["csrf_token"]),
            "Idempotency-Key": IDEMPOTENCY_KEY,
        },
        json={"analysis_ids": [analysis_id]},
    )
    assert transfer.status_code == 200
    assert transfer.json()["transferred_analysis_ids"] == [analysis_id]
    history = client.get("/api/v1/history")
    assert history.status_code == 200
    assert history.json()["analyses"][0]["analysis_id"] == analysis_id
    assert client.get(f"/api/v1/history/{analysis_id}").status_code == 200
    authenticated_analysis_id = _analyze_url(
        client,
        {CSRF_HEADER: str(login["csrf_token"])},
    )
    assert (
        client.post(
            f"/api/v1/analyses/{authenticated_analysis_id}/save",
            headers={CSRF_HEADER: str(login["csrf_token"])},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/progress").status_code == 200


@pytest.mark.postgres
def test_web_anonymous_cookie_authorizes_owned_v2_result_experience(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    bootstrap = client.post("/api/v1/anonymous/web")
    assert bootstrap.status_code == 200
    csrf = str(bootstrap.json()["csrf_token"])
    analysis_id = _analyze_url(client, {CSRF_HEADER: csrf})

    response = client.post(
        f"/api/v2/analyses/{analysis_id}/result-experience",
        headers={CSRF_HEADER: csrf},
    )

    assert response.status_code == 200
    assert response.json()["input_type"] == "url"
    assert "analysis_id" not in response.json()
    assert response.headers["cache-control"] == "private, no-store, max-age=0"


@pytest.mark.postgres
def test_native_transfer_is_explicit_and_idempotency_reuse_is_bounded(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    anonymous = client.post("/api/v1/anonymous/native").json()["access_token"]
    analysis_id = _analyze_url(
        client,
        {"Authorization": f"Bearer {anonymous}"},
    )
    _register(client)
    authenticated = _native_login(client)
    auth_headers = {
        "Authorization": f"Bearer {authenticated}",
        NATIVE_ANONYMOUS_HEADER: f"Bearer {anonymous}",
    }

    assert (
        client.get(
            "/api/v1/transfer/preview",
            headers={"Authorization": f"Bearer {authenticated}"},
        ).status_code
        == 404
    )
    preview = client.get("/api/v1/transfer/preview", headers=auth_headers)
    assert preview.status_code == 200
    assert preview.json()["selected_analysis_ids"] == []

    headers = {**auth_headers, "Idempotency-Key": IDEMPOTENCY_KEY}
    first = client.post(
        "/api/v1/transfer",
        headers=headers,
        json={"analysis_ids": [analysis_id]},
    )
    replay = client.post(
        "/api/v1/transfer",
        headers=headers,
        json={"analysis_ids": [analysis_id]},
    )
    assert first.status_code == replay.status_code == 200
    assert first.json() == replay.json()
    mismatch = client.post(
        "/api/v1/transfer",
        headers=headers,
        json={"analysis_ids": ["00000000-0000-0000-0000-000000000001"]},
    )
    assert mismatch.status_code == 409
    assert mismatch.json()["error"]["code"] == "idempotency_payload_mismatch"


@pytest.mark.postgres
def test_concurrent_transfer_with_same_new_idempotency_key_is_serialized(
    account_client: AccountClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, _, _ = account_client
    anonymous = client.post("/api/v1/anonymous/native").json()["access_token"]
    analysis_id = _analyze_url(
        client,
        {"Authorization": f"Bearer {anonymous}"},
    )
    _register(client)
    authenticated = _native_login(client)
    headers = {
        "Authorization": f"Bearer {authenticated}",
        NATIVE_ANONYMOUS_HEADER: f"Bearer {anonymous}",
        "Idempotency-Key": IDEMPOTENCY_KEY,
    }

    arrivals = Barrier(2, timeout=10)
    original = TransferOperationRepository.serialize_scope

    def synchronized_scope(
        repository: TransferOperationRepository,
        *,
        user_id: Any,
        operation: str,
        idempotency_digest: bytes,
    ) -> None:
        arrivals.wait()
        original(
            repository,
            user_id=user_id,
            operation=operation,
            idempotency_digest=idempotency_digest,
        )

    monkeypatch.setattr(
        TransferOperationRepository,
        "serialize_scope",
        synchronized_scope,
    )

    def transfer_once(local_client: TestClient) -> tuple[int, dict[str, object]]:
        response = local_client.post(
            "/api/v1/transfer",
            headers=headers,
            json={"analysis_ids": [analysis_id]},
        )
        return response.status_code, cast(dict[str, object], response.json())

    with (
        TestClient(client.app) as first,
        TestClient(client.app) as second,
        ThreadPoolExecutor(max_workers=2) as executor,
    ):
        futures = [executor.submit(transfer_once, item) for item in (first, second)]
        results = [future.result(timeout=15) for future in futures]

    assert [status for status, _ in results] == [200, 200]
    assert results[0][1] == results[1][1]
    assert results[0][1]["transferred_analysis_ids"] == [analysis_id]


@pytest.mark.postgres
def test_unsaved_authenticated_analysis_is_session_isolated_then_saved_user_owned(
    account_client: AccountClient,
) -> None:
    first, _, _ = account_client
    _register(first)
    first_token = _native_login(first)
    first_headers = {"Authorization": f"Bearer {first_token}"}
    analysis_id = _analyze_url(first, first_headers)

    with TestClient(first.app) as second:
        second_token = _native_login(second)
        second_headers = {"Authorization": f"Bearer {second_token}"}
        assert (
            second.post(
                f"/api/v1/analyses/{analysis_id}/save",
                headers=second_headers,
            ).status_code
            == 404
        )
        assert (
            second.post(
                f"/api/v1/analyses/{analysis_id}/investigator",
                headers=second_headers,
            ).status_code
            == 404
        )

        saved = first.post(
            f"/api/v1/analyses/{analysis_id}/save",
            headers=first_headers,
        )
        assert saved.status_code == 200
        v2_history = second.get("/api/v2/history", headers=second_headers)
        assert v2_history.status_code == 200
        assert v2_history.json()["analyses"][0]["input_type"] == "url"
        v2_detail = second.get(
            f"/api/v2/history/{analysis_id}",
            headers=second_headers,
        )
        assert v2_detail.status_code == 200
        assert v2_detail.json()["analysis"]["snapshot_version"] == (
            "trusted-analysis-snapshot-1.0.0"
        )
        assert (
            second.get("/api/v1/history", headers=second_headers).json()["analyses"][0][
                "analysis_id"
            ]
            == analysis_id
        )
        assert (
            second.post(
                f"/api/v1/analyses/{analysis_id}/investigator",
                headers=second_headers,
            ).status_code
            == 200
        )


@pytest.mark.postgres
def test_authenticated_knowledge_answers_update_progress_once_per_submission(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    _register(client)
    login = _web_login(client)
    headers = {CSRF_HEADER: str(login["csrf_token"])}
    analysis_id = _analyze_url(client, headers)
    check = client.get(f"/api/v1/analyses/{analysis_id}/knowledge-check")
    assert check.status_code == 200
    payload = check.json()

    answer = client.post(
        f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
        headers=headers,
        json={
            "check_id": payload["check_id"],
            "selected_answer_id": payload["options"][0]["answer_id"],
        },
    )
    assert answer.status_code == 200
    progress = client.get("/api/v1/progress")
    assert progress.status_code == 200
    assert progress.json()["total_attempts"] == 1
    assert progress.json()["topics_started"] == 1


@pytest.mark.postgres
def test_cross_owned_transfer_rolls_back_all_selected_analyses(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    first_anonymous = client.post("/api/v1/anonymous/native").json()["access_token"]
    first_id = _analyze_url(
        client,
        {"Authorization": f"Bearer {first_anonymous}"},
    )
    second_anonymous = client.post("/api/v1/anonymous/native").json()["access_token"]
    second_id = _analyze_url(
        client,
        {"Authorization": f"Bearer {second_anonymous}"},
    )
    _register(client)
    authenticated = _native_login(client)
    headers = {
        "Authorization": f"Bearer {authenticated}",
        NATIVE_ANONYMOUS_HEADER: f"Bearer {first_anonymous}",
        "Idempotency-Key": IDEMPOTENCY_KEY,
    }
    rejected = client.post(
        "/api/v1/transfer",
        headers=headers,
        json={"analysis_ids": [first_id, second_id]},
    )
    assert rejected.status_code == 404
    preview = client.get(
        "/api/v1/transfer/preview",
        headers={
            "Authorization": f"Bearer {authenticated}",
            NATIVE_ANONYMOUS_HEADER: f"Bearer {first_anonymous}",
        },
    )
    assert [item["analysis_id"] for item in preview.json()["candidates"]] == [first_id]


@pytest.mark.postgres
def test_authenticated_screenshot_save_history_and_education_are_owned(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    client.app.state.settings = client.app.state.settings.model_copy(
        update={"enable_screenshot_analysis": True}
    )
    client.app.state.screenshot_analysis_provider = ScreenshotAnalysisService(
        url_provider=PassiveUrlAnalysisService(),
        ocr_executor=cast(OcrExecutor, _ScreenshotExecutor()),
        qr_extractor=cast(ScreenshotQrExtractor, _NoScreenshotQr()),
    )
    _register(client)
    login = _web_login(client)
    csrf_headers = {CSRF_HEADER: str(login["csrf_token"])}

    analysis = client.post(
        "/api/v2/analyses/screenshot",
        headers={**csrf_headers, "Content-Type": "image/png"},
        content=_screenshot_png(),
    )
    assert analysis.status_code == 200, analysis.text
    analysis_id = analysis.json()["analysis_id"]

    investigator = client.post(
        f"/api/v2/analyses/{analysis_id}/investigator",
        headers=csrf_headers,
    )
    assert investigator.status_code == 200
    assert investigator.json()["input_type"] == "screenshot"
    check = client.get(f"/api/v2/analyses/{analysis_id}/knowledge-check")
    assert check.status_code == 200
    check_payload = check.json()
    answer = client.post(
        f"/api/v2/analyses/{analysis_id}/knowledge-check/answer",
        headers=csrf_headers,
        json={
            "check_id": check_payload["check_id"],
            "selected_answer_id": check_payload["options"][0]["answer_id"],
        },
    )
    assert answer.status_code == 200
    assert client.get("/api/v1/progress").json()["total_attempts"] == 1

    saved = client.post(
        f"/api/v2/analyses/{analysis_id}/save",
        headers=csrf_headers,
    )
    assert saved.status_code == 200
    assert saved.json()["analysis"]["input_type"] == "screenshot"
    history = client.get("/api/v2/history")
    assert history.status_code == 200
    assert history.json()["analyses"][0]["analysis_id"] == analysis_id
    detail = client.get(f"/api/v2/history/{analysis_id}")
    assert detail.status_code == 200
    assert detail.json()["analysis"]["snapshot_version"] == (
        "trusted-screenshot-snapshot-2.0.0"
    )
    serialized_detail = detail.json()
    assert "observed_value" not in detail.text
    assert "Send MyRealSecretNow" not in detail.text
    assert serialized_detail["analysis"]["input_type"] == "screenshot"
    assert (
        client.get("/api/v2/history/00000000-0000-0000-0000-000000000001").json()[
            "error"
        ]["code"]
        == "analysis_not_available"
    )


@pytest.mark.postgres
def test_v1_transfer_ignores_v2_screenshot_without_breaking_preview(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    client.app.state.settings = client.app.state.settings.model_copy(
        update={"enable_screenshot_analysis": True}
    )
    client.app.state.screenshot_analysis_provider = ScreenshotAnalysisService(
        url_provider=PassiveUrlAnalysisService(),
        ocr_executor=cast(OcrExecutor, _ScreenshotExecutor()),
        qr_extractor=cast(ScreenshotQrExtractor, _NoScreenshotQr()),
    )
    bootstrap = client.post("/api/v1/anonymous/web")
    csrf = str(bootstrap.json()["csrf_token"])
    screenshot = client.post(
        "/api/v2/analyses/screenshot",
        headers={CSRF_HEADER: csrf, "Content-Type": "image/png"},
        content=_screenshot_png(),
    )
    assert screenshot.status_code == 200
    screenshot_id = screenshot.json()["analysis_id"]
    url_id = _analyze_url(client, {CSRF_HEADER: csrf})

    _register(client)
    login = _web_login(client)
    preview = client.get("/api/v1/transfer/preview")

    assert preview.status_code == 200
    assert [item["analysis_id"] for item in preview.json()["candidates"]] == [url_id]
    rejected = client.post(
        "/api/v1/transfer",
        headers={
            CSRF_HEADER: str(login["csrf_token"]),
            "Idempotency-Key": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",
        },
        json={"analysis_ids": [screenshot_id]},
    )
    assert rejected.status_code == 404
    assert rejected.json()["error"]["code"] == "analysis_not_available"
