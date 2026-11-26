"""Build version-scoped OpenAPI views from the combined FastAPI application."""

from copy import deepcopy
from typing import Any


def versioned_openapi_view(
    document: dict[str, Any],
    *,
    path_prefix: str,
    version: str,
    title: str | None = None,
) -> dict[str, Any]:
    """Return paths and their transitive schema dependencies for one API version."""

    projected = deepcopy(document)
    projected["paths"] = {
        path: value
        for path, value in document.get("paths", {}).items()
        if path.startswith(path_prefix)
    }
    projected["info"]["version"] = version
    if title is not None:
        projected["info"]["title"] = title

    source_schemas = document.get("components", {}).get("schemas", {})
    required = _schema_references(projected["paths"])
    pending = list(required)
    while pending:
        name = pending.pop()
        schema = source_schemas.get(name)
        if schema is None:
            continue
        for reference in _schema_references(schema) - required:
            required.add(reference)
            pending.append(reference)
    projected["components"] = {
        "schemas": {
            name: deepcopy(schema)
            for name, schema in source_schemas.items()
            if name in required
        }
    }
    return projected


def _schema_references(value: object) -> set[str]:
    references: set[str] = set()
    if isinstance(value, dict):
        reference = value.get("$ref")
        if isinstance(reference, str) and reference.startswith("#/components/schemas/"):
            references.add(reference.rsplit("/", maxsplit=1)[-1])
        for nested in value.values():
            references.update(_schema_references(nested))
    elif isinstance(value, list):
        for nested in value:
            references.update(_schema_references(nested))
    return references
