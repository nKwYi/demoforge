"""Unit tests for skill-mock-api-builder.

The on-disk directory uses hyphens (``skill-mock-api-builder``) which Python
can't ``import`` directly. The tests therefore bootstrap the package via
``importlib`` before running any test case. The same module is also reachable
as ``skills.skill_mock_api_builder`` when ``skills/__init__.py`` (the bridge
discoverer) is on the import path — see README.md for both invocation styles.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))


# --- Bootstrap: load the skill package without relying on the parent bridge --

def _load_module(modname: str, filepath: str, is_package: bool = False) -> types.ModuleType:
    kwargs = {}
    if is_package:
        kwargs["submodule_search_locations"] = [HERE]
    spec = importlib.util.spec_from_file_location(modname, filepath, **kwargs)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    spec.loader.exec_module(mod)
    return mod


# 1. Register the parent package as a shell so relative imports resolve
_parent = types.ModuleType("skill_mock_api_builder")
_parent.__path__ = [HERE]
sys.modules["skill_mock_api_builder"] = _parent

# 2. Load submodules in dependency order
_faker = _load_module("skill_mock_api_builder.faker_local", os.path.join(HERE, "faker_local.py"))
_api = _load_module("skill_mock_api_builder.api_generator", os.path.join(HERE, "api_generator.py"))
_core = _load_module("skill_mock_api_builder.core", os.path.join(HERE, "core.py"))

# 3. Reload the package shell with __init__.py content (so `from skill_mock_api_builder import run` works)
del sys.modules["skill_mock_api_builder"]
_pkg = _load_module("skill_mock_api_builder", os.path.join(HERE, "__init__.py"), is_package=True)

# Public surface
run = _pkg.run
SkillError = _pkg.SkillError
validate_input = _core.validate_input
handle_failure = _core.handle_failure
LocalFaker = _faker.LocalFaker
build_routes = _api.build_routes


# --- Fixtures --------------------------------------------------------------

def _sample_input() -> dict:
    return {
        "prd": {"name": "Sample SaaS", "dataMode": "mock"},
        "dataModels": [
            {"name": "User", "fields": ["id", "name", "email", "role"]},
            {"name": "Order", "fields": ["id", "userId", "total", "status"]},
            {"name": "Product", "fields": ["id", "name", "price", "stock"]},
        ],
        "complexity": "medium",
        "realism": "realistic",
    }


# --- Tests -----------------------------------------------------------------

def test_valid_input_returns_expected_output():
    """Normal input returns the documented output schema."""
    out = run(_sample_input())
    assert "apiRoutes" in out and isinstance(out["apiRoutes"], list)
    assert "fakeData" in out and isinstance(out["fakeData"], dict)
    assert "dataRelationships" in out and isinstance(out["dataRelationships"], dict)
    # 3 models × 5 base routes = 15
    assert len(out["apiRoutes"]) >= 15


def test_missing_required_field_raises_skillerror():
    """Missing dataModels raises SkillError (not a generic Exception)."""
    with pytest.raises(SkillError):
        run({"prd": {}, "complexity": "low", "realism": "realistic"})


def test_invalid_type_raises_skillerror():
    """Non-list dataModels raises SkillError."""
    with pytest.raises(SkillError):
        run({"dataModels": "User,Order", "complexity": "low"})


def test_invalid_complexity_raises_skillerror():
    """Unknown complexity value is rejected."""
    with pytest.raises(SkillError):
        run({**_sample_input(), "complexity": "ultra"})


def test_empty_models_raises_skillerror():
    """dataModels must be non-empty."""
    with pytest.raises(SkillError):
        run({"dataModels": []})


def test_failure_returns_degraded_output():
    """handle_failure returns a degraded response with degraded=True."""
    err = RuntimeError("boom")
    out = handle_failure(err, _sample_input(), {})
    assert out.get("degraded") is True
    assert "apiRoutes" in out and len(out["apiRoutes"]) >= 1
    assert "error" in out and "boom" in out["error"]


def test_mock_faker_returns_structured_data():
    """LocalFaker returns realistic structured values for known field names."""
    f = LocalFaker(seed=7, realism="realistic")
    rec = {
        "id": f.generate_for_field("id"),
        "name": f.generate_for_field("name"),
        "email": f.generate_for_field("email"),
        "phone": f.generate_for_field("phone"),
        "address": f.generate_for_field("address"),
        "isActive": f.generate_for_field("isActive"),
        "price": f.generate_for_field("price"),
        "createdAt": f.generate_for_field("createdAt"),
    }
    assert isinstance(rec["id"], int) and rec["id"] >= 1
    assert isinstance(rec["name"], str) and len(rec["name"]) >= 2
    assert "@" in rec["email"]
    assert len(rec["phone"]) == 11
    assert any(city in rec["address"] for city in ("北京", "上海", "广州", "深圳", "杭州"))
    assert isinstance(rec["isActive"], bool)
    assert isinstance(rec["price"], float)
    assert "T" in rec["createdAt"]  # ISO datetime


def test_faker_at_least_three_types_generated():
    """User, Order, Product are all present in fakeData with records."""
    out = run(_sample_input())
    assert "users" in out["fakeData"]
    assert "orders" in out["fakeData"]
    assert "products" in out["fakeData"]
    assert len(out["fakeData"]["users"]) > 0
    assert len(out["fakeData"]["orders"]) > 0
    assert len(out["fakeData"]["products"]) > 0
    # Records are real dicts
    assert isinstance(out["fakeData"]["users"][0], dict)
    assert "email" in out["fakeData"]["users"][0]


def test_data_relationships_derived_from_models():
    """Order.userId -> Order belongsTo User, User hasMany orders."""
    out = run(_sample_input())
    rels = out["dataRelationships"]
    assert rels.get("Order.User") == "belongsTo"
    assert rels.get("User.orders") == "hasMany"


def test_foreign_keys_wired_consistently():
    """All order.userId values must point to an existing user id."""
    out = run(_sample_input())
    user_ids = {u["id"] for u in out["fakeData"]["users"]}
    for o in out["fakeData"]["orders"]:
        assert o["userId"] in user_ids


def test_complexity_controls_record_count():
    """low < medium < high record counts (per model)."""
    low = run({**_sample_input(), "complexity": "low"})
    med = run({**_sample_input(), "complexity": "medium"})
    high = run({**_sample_input(), "complexity": "high"})
    n_low = len(low["fakeData"]["users"])
    n_med = len(med["fakeData"]["users"])
    n_high = len(high["fakeData"]["users"])
    assert n_low < n_med < n_high


def test_api_routes_include_crud_methods():
    """Each model yields list / create / get / update / delete routes."""
    out = run(_sample_input())
    by_path_method = {(r["path"], r["method"]) for r in out["apiRoutes"]}
    for path, method in [
        ("/api/users", "GET"),
        ("/api/users", "POST"),
        ("/api/users/:id", "GET"),
        ("/api/users/:id", "PUT"),
        ("/api/users/:id", "DELETE"),
    ]:
        assert (path, method) in by_path_method, f"missing route: {method} {path}"


def test_too_many_routes_triggers_merge_strategy():
    """When N models produce > 30 routes, sub-resource GETs are merged via ?include=."""
    # 8 models, 7 of them have model0Id → 7 hasMany relations + 40 base = 47 > 30
    models: list[dict] = [{"name": "Model0", "fields": ["id", "name"]}]
    for i in range(1, 8):
        models.append({"name": f"Model{i}", "fields": ["id", "name", "model0Id"]})
    out = run({"dataModels": models, "complexity": "low", "realism": "placeholder"})
    routes = out["apiRoutes"]

    # Merge marker present on at least one route
    has_include_hint = any(
        "include" in (r.get("description") or "").lower()
        or any(q.get("name") == "include" for q in r.get("queryParams", []))
        for r in routes
    )
    assert has_include_hint, "expected at least one route to carry a ?include= merge hint"

    # Sub-resource endpoints (e.g. /api/model0s/:id/model1s) must NOT be present
    has_subresource = any(
        r["path"].count("/") >= 4 and r["path"].endswith("model1s")
        for r in routes
    )
    assert not has_subresource, "sub-resource endpoints should be merged away"

    # Total bounded — no sub-resource explosion
    assert len(routes) <= 50


def test_placeholder_realism_uses_stub_values():
    """realism='placeholder' should still produce valid records (may be stub strings)."""
    out = run({**_sample_input(), "realism": "placeholder"})
    assert len(out["fakeData"]["users"]) > 0
    # Every user is still a dict
    for u in out["fakeData"]["users"]:
        assert isinstance(u, dict)
        assert "id" in u
