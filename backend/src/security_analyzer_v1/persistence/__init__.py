"""PostgreSQL persistence boundary for Sprint 5."""

from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.persistence.models import Base

__all__ = ["Base", "Database"]
