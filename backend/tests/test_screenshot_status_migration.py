"""Narrow upgrade/downgrade contract for screenshot status width."""

from importlib import import_module
from unittest.mock import patch

from sqlalchemy import String


def test_status_width_migration_upgrades_without_data_rewrite() -> None:
    migration = import_module(
        "backend.alembic.versions.6f8b3c4a2d11_widen_analysis_status_for_screenshot"
    )
    with patch.object(migration.op, "alter_column") as alter:
        migration.upgrade()

    assert alter.call_count == 1
    call = alter.call_args
    assert call.args == ("analyses", "status")
    assert isinstance(call.kwargs["existing_type"], String)
    assert call.kwargs["existing_type"].length == 16
    assert isinstance(call.kwargs["type_"], String)
    assert call.kwargs["type_"].length == 32
    assert call.kwargs["existing_nullable"] is False


def test_status_width_migration_has_exact_reverse_operation() -> None:
    migration = import_module(
        "backend.alembic.versions.6f8b3c4a2d11_widen_analysis_status_for_screenshot"
    )
    with patch.object(migration.op, "alter_column") as alter:
        migration.downgrade()

    call = alter.call_args
    assert isinstance(call.kwargs["existing_type"], String)
    assert call.kwargs["existing_type"].length == 32
    assert isinstance(call.kwargs["type_"], String)
    assert call.kwargs["type_"].length == 16
