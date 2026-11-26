"""Proof that Sprint 5B-1A is credential-free, offline, and product-neutral."""

from __future__ import annotations

import hashlib
import tomllib
from pathlib import Path

from backend.tests.grounded_ai_test_support import grounded_case

from security_analyzer_v1.config import Settings
from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    GroundedInvestigatorRequestV1,
    ProviderInvocationV1,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
GROUNDED_SOURCE = (
    REPOSITORY_ROOT
    / "backend"
    / "src"
    / "security_analyzer_v1"
    / "education"
    / "investigator_v2"
    / "grounded_ai"
)


def test_no_provider_sdk_or_network_client_is_a_runtime_dependency() -> None:
    configuration = tomllib.loads(
        (REPOSITORY_ROOT / "backend" / "pyproject.toml").read_text(encoding="utf-8")
    )
    dependencies = " ".join(configuration["project"]["dependencies"]).casefold()

    for forbidden in (
        "openai",
        "anthropic",
        "google-genai",
        "google-generativeai",
        "requests",
    ):
        assert forbidden not in dependencies


def test_grounded_harness_has_no_network_or_provider_sdk_import() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8") for path in GROUNDED_SOURCE.glob("*.py")
    ).casefold()

    for forbidden in (
        "import openai",
        "from openai",
        "import anthropic",
        "from anthropic",
        "import httpx",
        "import requests",
        "import socket",
        "urllib.request",
    ):
        assert forbidden not in source


def test_provider_contract_has_no_conversation_or_persistence_capability() -> None:
    request_fields = set(GroundedInvestigatorRequestV1.model_fields)
    invocation_fields = set(ProviderInvocationV1.model_fields)
    forbidden = {
        "conversation",
        "background",
        "files",
        "retrieval",
        "web_search",
        "tools",
        "cache",
        "store",
        "api_key",
        "credential",
    }

    assert request_fields.isdisjoint(forbidden)
    assert invocation_fields.isdisjoint(forbidden)
    assert invocation_fields == {
        "request",
        "safety_identifier",
        "maximum_output_tokens",
    }


def test_feature_flags_preserve_the_approved_deterministic_state() -> None:
    disabled = Settings()
    deterministic = Settings(enable_investigator_v2=True)

    assert disabled.enable_investigator_v2 is False
    assert disabled.enable_external_ai_provider is False
    assert deterministic.enable_investigator_v2 is True
    assert deterministic.enable_external_ai_provider is False


def test_existing_deterministic_response_is_byte_reproducible() -> None:
    case = grounded_case()
    response = case.response.model_dump_json().encode("utf-8")

    # Current product copy approved in the October detector-learning review.
    # The a844d8c digest is retained in the closure audit; only answer prose
    # and suggested questions changed, not the response plan or grounding.
    assert hashlib.sha256(response).hexdigest() == (
        "199ed02700bb938b2ef97ba4f32d9df921b6b63ec8be8c115429cbe2a86c3906"
    )
    assert response == grounded_case().response.model_dump_json().encode("utf-8")
    assert case.response.answer.answer == (
        "The result is High Risk. The request asks for a password. "
        "Someone who gets it could use it to sign in as you."
    )
    assert [item.evidence_id for item in case.response.answer.evidence_references] == [
        "message_credential_request"
    ]
    assert {item.limitation_id.value for item in case.response.answer.limitations} == {
        "sender_not_verified",
        "destination_not_opened",
    }
