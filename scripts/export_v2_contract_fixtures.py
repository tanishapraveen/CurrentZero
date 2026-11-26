"""Export deterministic additive V2 contract fixtures from frozen V1 results."""

import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SOURCE = REPOSITORY_ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SOURCE))


def main() -> None:
    from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
    from security_analyzer_v1.education.catalog import load_catalog
    from security_analyzer_v1.education.investigator import DeterministicInvestigator
    from security_analyzer_v1.education.references import minimize_analysis_result
    from security_analyzer_v1.experience.service import ResultExperienceService
    from security_analyzer_v1.schemas import AnalysisResult, UrlAnalysisRequest

    source = (
        REPOSITORY_ROOT
        / "shared"
        / "fixtures"
        / "url_analysis_passive_development.json"
    )
    result = AnalysisResult.model_validate(
        json.loads(source.read_text(encoding="utf-8"))
    )
    catalog = load_catalog()
    service = ResultExperienceService(
        catalog=catalog,
        investigator=DeterministicInvestigator(catalog=catalog),
    )
    payload = service.compose(minimize_analysis_result(result)).model_dump(mode="json")
    destination = (
        REPOSITORY_ROOT / "shared" / "fixtures" / "result_experience_url_v2.json"
    )
    destination.write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )
    # Synthetic documentation addresses; parsed as text only, never visited.
    for name, url in (
        ("numeric_high", "http://203.0.113.42/secure-login/verify-account"),
        ("numeric_caution", "https://192.0.2.19/login"),
    ):
        analysis = PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=url))
        response = service.compose(minimize_analysis_result(analysis))
        (destination.parent / f"result_experience_{name}_v2.json").write_text(
            json.dumps(response.model_dump(mode="json"), indent=2) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
