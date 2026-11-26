"""Shared backend test fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
        use_development_predictor=True,
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings=settings)) as test_client:
        yield test_client
