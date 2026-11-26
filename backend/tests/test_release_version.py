"""Release identity remains separate from versioned analysis contracts."""

from security_analyzer_v1 import API_DISPLAY_VERSION, __version__
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app


def test_release_versions_are_consistent() -> None:
    assert __version__ == "2.0.0.dev0"
    assert API_DISPLAY_VERSION == "2.0.0-dev.0"
    app = create_app(
        settings=Settings(
            app_environment=AppEnvironment.TESTING,
            cors_allowed_origins=["http://localhost:7357"],
            use_development_predictor=True,
        )
    )
    assert app.version == API_DISPLAY_VERSION
    assert app.openapi()["info"]["version"] == API_DISPLAY_VERSION
