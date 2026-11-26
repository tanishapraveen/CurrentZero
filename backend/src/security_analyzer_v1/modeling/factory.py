"""Environment-aware URL provider construction and production model gate."""

from security_analyzer_v1.analysis.url.dark_empirical import (
    DarkEmpiricalUrlAnalysisService,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.modeling.artifacts import (
    ArtifactValidationError,
    LocalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_artifacts import (
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_inference import (
    EmpiricalInferenceProvider,
    ResearchEmpiricalInferenceService,
    UnavailableEmpiricalInferenceService,
)
from security_analyzer_v1.modeling.empirical_signal import EmpiricalInferenceStatus
from security_analyzer_v1.modeling.inference import (
    ArtifactSigmoidRiskCalibrator,
    TransparentLogisticPredictor,
)
from security_analyzer_v1.services import UrlAnalysisProvider


class ModelConfigurationError(RuntimeError):
    """Raised when no approved runtime predictor can be constructed."""


def build_configured_url_provider(settings: Settings) -> UrlAnalysisProvider:
    if settings.use_development_predictor:
        base: UrlAnalysisProvider = PassiveUrlAnalysisService()
    else:
        if settings.app_environment is not AppEnvironment.PRODUCTION:
            raise ModelConfigurationError(
                "Non-development predictor mode requires the production artifact gate"
            )
        if (
            settings.model_artifact_root is None
            or not settings.model_manifest_relative_path
            or not settings.model_manifest_sha256
        ):
            raise ModelConfigurationError(
                "Production requires an approved artifact root, manifest path, "
                "and digest"
            )
        package = LocalArtifactRegistry(
            artifact_root=settings.model_artifact_root
        ).load_for_production(
            manifest_relative_path=settings.model_manifest_relative_path,
            expected_manifest_sha256=settings.model_manifest_sha256,
        )
        base = PassiveUrlAnalysisService(
            predictor=TransparentLogisticPredictor(package),
            calibrator=ArtifactSigmoidRiskCalibrator(package),
        )

    if not settings.enable_empirical_predictor:
        return base
    empirical = _build_empirical_provider(settings)
    return DarkEmpiricalUrlAnalysisService(base=base, empirical=empirical)


def _build_empirical_provider(settings: Settings) -> EmpiricalInferenceProvider:
    if (
        settings.empirical_artifact_root is None
        or not settings.empirical_manifest_relative_path
        or not settings.empirical_manifest_sha256
    ):
        return UnavailableEmpiricalInferenceService(
            EmpiricalInferenceStatus.ARTIFACT_MISSING
        )
    try:
        package = LocalEmpiricalArtifactRegistry(
            artifact_root=settings.empirical_artifact_root
        ).load_research(
            manifest_relative_path=settings.empirical_manifest_relative_path,
            expected_manifest_sha256=settings.empirical_manifest_sha256,
        )
    except ArtifactValidationError:
        return UnavailableEmpiricalInferenceService(
            EmpiricalInferenceStatus.ARTIFACT_INVALID
        )
    return ResearchEmpiricalInferenceService(package)
