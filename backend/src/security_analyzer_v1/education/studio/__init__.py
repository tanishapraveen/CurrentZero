"""Versioned, offline-first Learning Studio foundation."""

from security_analyzer_v1.education.studio.catalog import LearningCatalogService
from security_analyzer_v1.education.studio.game_catalog import (
    LearningGameCatalogService,
)
from security_analyzer_v1.education.studio.game_schemas import GAME_CATALOG_VERSION
from security_analyzer_v1.education.studio.schemas import (
    LEARNING_CATALOG_VERSION,
    LEARNING_SCHEMA_VERSION,
)

__all__ = [
    "GAME_CATALOG_VERSION",
    "LEARNING_CATALOG_VERSION",
    "LEARNING_SCHEMA_VERSION",
    "LearningCatalogService",
    "LearningGameCatalogService",
]
