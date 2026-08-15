"""skill-mock-api-builder — orchestration, validation, and failure handling.

Coordinates faker_local + api_generator to emit a complete mock backend
spec from a PRD + dataModels input.
"""
from __future__ import annotations

import logging
from typing import Any

from .api_generator import build_routes
from .faker_local import LocalFaker

logger = logging.getLogger(__name__)


class SkillError(Exception):
    """Raised when the skill cannot proceed with the given input."""


# --- Counts scaled by complexity -------------------------------------------
_COMPLEXITY_TO_COUNT: dict[str, int] = {"low": 5, "medium": 20, "high": 50}

VALID_COMPLEXITY: set[str] = {"low", "medium", "high"}
VALID_REALISM: set[str] = {"realistic", "placeholder"}

REQUIRED_TOP_KEYS: set[str] = {"dataModels"}


# --- Public entry point ----------------------------------------------------

def run(input_data: dict, config: dict | None = None) -> dict:
    """Skill main entry — see SKILL.md for input/output schemas.

    Args:
        input_data: {prd, dataModels, complexity, realism}
        config: optional — {seed, mock_llm, openai_api_key, model}

    Returns:
        {apiRoutes, fakeData, dataRelationships}

    Raises:
        SkillError: input validation failed.
    """
    config = config or {}
    if not validate_input(input_data):
        raise SkillError(
            f"Invalid input: required={sorted(REQUIRED_TOP_KEYS)}, "
            f"got_keys={sorted(input_data.keys()) if isinstance(input_data, dict) else type(input_data).__name__}"
        )
    try:
        return _execute(input_data, config)
    except Exception as e:
        logger.exception("skill-mock-api-builder execution failed")
        return handle_failure(e, input_data, config)


def validate_input(input_data: Any) -> bool:
    """Check the input dict has the required shape and types."""
    if not isinstance(input_data, dict):
        return False
    for k in REQUIRED_TOP_KEYS:
        if k not in input_data:
            return False
    models = input_data["dataModels"]
    if not isinstance(models, list) or not models:
        return False
    for m in models:
        if not isinstance(m, dict):
            return False
        if "name" not in m or not isinstance(m["name"], str) or not m["name"]:
            return False
        if "fields" not in m or not isinstance(m["fields"], list) or not m["fields"]:
            return False
        if not all(isinstance(f, str) and f for f in m["fields"]):
            return False
    if "complexity" in input_data and input_data["complexity"] not in VALID_COMPLEXITY:
        return False
    if "realism" in input_data and input_data["realism"] not in VALID_REALISM:
        return False
    return True


# --- Core execution --------------------------------------------------------

def _execute(input_data: dict, config: dict) -> dict:
    """Generate fake data + API routes + relationships from data models."""
    data_models: list[dict] = input_data["dataModels"]
    complexity: str = input_data.get("complexity", "medium")
    realism: str = input_data.get("realism", "realistic")
    seed: int = int(config.get("seed", 42))
    count: int = _COMPLEXITY_TO_COUNT.get(complexity, 20)

    faker = LocalFaker(seed=seed, realism=realism)

    # 1) Generate fake records per model
    fake_data: dict[str, list[dict]] = _generate_fake_data(data_models, faker, count)

    # 2) Wire foreign keys so each FK points to a real id (breaks cycles)
    fake_data = _wire_foreign_keys(data_models, fake_data)

    # 3) Build API route specs (with merge strategy if too many)
    routes = build_routes(data_models, fake_data, complexity=complexity)

    # 4) Derive hasMany / belongsTo graph
    relationships = _derive_relationships(data_models)

    return {
        "apiRoutes": routes,
        "fakeData": fake_data,
        "dataRelationships": relationships,
    }


def _generate_fake_data(
    data_models: list[dict], faker: LocalFaker, count: int
) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for model in data_models:
        plural = _pluralize(model["name"]).lower()
        records: list[dict] = []
        for _ in range(count):
            rec = {field: faker.generate_for_field(field) for field in model["fields"]}
            records.append(rec)
        out[plural] = records
    return out


def _wire_foreign_keys(
    data_models: list[dict], fake_data: dict[str, list[dict]]
) -> dict[str, list[dict]]:
    """Make sure every FK field references a real id in the target table.

    Resolves the target by case-insensitive match on the model name.
    Sets the FK to None if the target has no records (defensive).
    """
    name_to_plural: dict[str, str] = {
        m["name"].lower(): _pluralize(m["name"]).lower() for m in data_models
    }
    for model in data_models:
        plural = _pluralize(model["name"]).lower()
        records = fake_data.get(plural, [])
        for field in model["fields"]:
            f_lower = field.lower()
            if f_lower == "id" or not f_lower.endswith("id") or len(f_lower) <= 2:
                continue
            target_name_l = f_lower[:-2]
            target_plural = name_to_plural.get(target_name_l)
            if not target_plural:
                continue
            target_records = fake_data.get(target_plural, [])
            target_ids = [r.get("id") for r in target_records if isinstance(r.get("id"), int)]
            for i, rec in enumerate(records):
                if not target_ids:
                    rec[field] = None
                else:
                    rec[field] = target_ids[i % len(target_ids)]
    return fake_data


def _derive_relationships(data_models: list[dict]) -> dict[str, str]:
    """Build a {Model.RelatedOrPlural: 'hasMany' | 'belongsTo'} graph."""
    rels: dict[str, str] = {}
    for parent in data_models:
        p_l = parent["name"].lower()
        for child in data_models:
            if child["name"] == parent["name"]:
                continue
            for f in child.get("fields", []):
                if f.lower() == f"{p_l}id":
                    rels[f"{child['name']}.{parent['name']}"] = "belongsTo"
                    rels[f"{parent['name']}.{_pluralize(child['name']).lower()}"] = "hasMany"
                    break
    return rels


# --- Failure handling ------------------------------------------------------

def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """Return a degraded-but-useful response when execution blows up.

    Per SKILL.md failure handling:
    - API count too high        → handled in api_generator.build_routes
    - data-relationship cycles  → _wire_foreign_keys breaks them
    - too much data             → complexity controls count
    - "too fake" data           → realism='placeholder' uses stub strings
    - Faker.js domain mismatch  → n/a (no Faker.js dep; we use LocalFaker)

    So handle_failure is the last-resort safety net for unexpected exceptions
    (e.g. non-string field names, OOM on huge inputs).
    """
    logger.warning("mock-api-builder degraded: %s", error)
    safe_err = str(error).replace('"', "'")
    return {
        "apiRoutes": [
            {
                "path": "/api/health",
                "method": "GET",
                "response": '{"status":"degraded","error":"%s"}' % safe_err,
                "description": "Degraded health endpoint — original generation failed",
            }
        ],
        "fakeData": {},
        "dataRelationships": {},
        "degraded": True,
        "error": safe_err,
    }


# --- Internal helpers ------------------------------------------------------

def _pluralize(name: str) -> str:
    if not name:
        return name
    n = name.lower()
    if n.endswith("y") and len(n) > 1 and n[-2] not in "aeiou":
        return name[:-1] + "ies"
    if n.endswith("s") or n.endswith("x") or n.endswith("ch") or n.endswith("sh"):
        return name + "es"
    return name + "s"


__all__ = [
    "run",
    "validate_input",
    "handle_failure",
    "SkillError",
]
