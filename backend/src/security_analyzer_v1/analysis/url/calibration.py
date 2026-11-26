"""Risk calibration boundary and disclosed development mapping."""

from dataclasses import dataclass
from typing import Protocol

from security_analyzer_v1.analysis.url.predictor import (
    DevelopmentRiskBand,
    RawUrlPrediction,
)
from security_analyzer_v1.schemas import RiskLevel

DEVELOPMENT_CALIBRATION_VERSION = "development-ordinal-calibration-1.0.0"


@dataclass(frozen=True, slots=True)
class CalibratedUrlRisk:
    level: RiskLevel
    calibration_version: str
    placeholder: bool


class UrlRiskCalibrator(Protocol):
    def calibrate(self, prediction: RawUrlPrediction) -> CalibratedUrlRisk:
        """Map raw predictor output to the public risk taxonomy."""


class DevelopmentOrdinalCalibrator:
    """Identity-like ordinal mapping; not statistical calibration."""

    def calibrate(self, prediction: RawUrlPrediction) -> CalibratedUrlRisk:
        if prediction.band is None:
            raise ValueError("Development calibration requires an ordinal band")
        level = {
            DevelopmentRiskBand.LOW: RiskLevel.LOW_RISK,
            DevelopmentRiskBand.CAUTION: RiskLevel.CAUTION,
            DevelopmentRiskBand.HIGH: RiskLevel.HIGH_RISK,
        }[prediction.band]
        return CalibratedUrlRisk(
            level=level,
            calibration_version=DEVELOPMENT_CALIBRATION_VERSION,
            placeholder=True,
        )
