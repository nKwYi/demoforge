"""Unit tests for skill-visual-diff-review.

Run with:
    python -m pytest skills/skill-visual-diff-review/test_core.py -v

The suite is intentionally stdlib-only: no Playwright, no PIL, no numpy.
"""
from __future__ import annotations

import os
import struct
import sys

# Make the project root importable so ``import skills.*`` resolves
# regardless of where pytest is invoked from.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest  # noqa: E402

from skills.skill_visual_diff_review import SkillError, run  # noqa: E402
from skills.skill_visual_diff_review.core import (  # noqa: E402
    DEFAULT_VIEWPORTS,
    _decide_overall,
    handle_failure,
    validate_input,
)
from skills.skill_visual_diff_review.diff_engine import (  # noqa: E402
    HASH_BITS,
    hamming_distance,
    phash,
    similarity,
)
from skills.skill_visual_diff_review.page_validator import (  # noqa: E402
    DEFAULT_THRESHOLD,
    diff_page,
    mock_screenshot,
    run_interaction_flows,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _valid_input() -> dict:
    return {
        "demoUrl": "https://example-demo.vercel.app",
        "designRefs": [
            "https://cdn.example.com/refs/login.png",
            "https://cdn.example.com/refs/login@2x.png",
        ],
        "pages": ["/login", "/dashboard", "/settings"],
        "viewports": list(DEFAULT_VIEWPORTS),
        "interactionFlows": [
            {"name": "login", "steps": ["fill email", "fill password", "submit"]},
            {"name": "logout", "steps": ["click avatar", "click logout"]},
        ],
    }


# ---------------------------------------------------------------------------
# run() — happy path & shape
# ---------------------------------------------------------------------------


def test_run_returns_full_qa_report_shape():
    """run() with a valid input returns every field SKILL.md promises."""
    result = run(_valid_input())

    # Top-level keys.
    assert set(result) >= {
        "overall", "visualDiff", "interactionResults",
        "consoleErrors", "report", "screenshots",
    }
    assert result["overall"] in {"pass", "fail"}
    assert isinstance(result["report"], str) and result["report"].startswith("https://")

    # visualDiff: one entry per page, well-formed.
    assert isinstance(result["visualDiff"], list)
    assert len(result["visualDiff"]) == 3
    for item in result["visualDiff"]:
        assert {"page", "diffScore", "status"} <= set(item)
        assert isinstance(item["page"], str)
        assert 0.0 <= item["diffScore"] <= 1.0
        assert item["status"] in {"pass", "fail"}
        if item["status"] == "fail":
            assert "issues" in item and item["issues"]

    # interactionResults: one entry per flow.
    assert len(result["interactionResults"]) == 2
    for flow in result["interactionResults"]:
        assert set(flow) == {"flow", "steps", "passed", "failed"}
        assert flow["passed"] + flow["failed"] == flow["steps"]

    # Screenshots: one URL per (page, viewport) pair.
    assert len(result["screenshots"]) == 3 * len(DEFAULT_VIEWPORTS)
    for url in result["screenshots"]:
        assert url.startswith("https://") and url.endswith(".png")


def test_run_uses_config_threshold():
    """config.diffThreshold is honored: a high threshold flips status to fail."""
    # First, confirm the default would pass /login (deterministic).
    base = _valid_input()
    default_out = run(base)
    default_status = next(v for v in default_out["visualDiff"] if v["page"] == "/login")["status"]

    # Now crank the threshold up — almost every page should fail.
    out = run(base, config={"diffThreshold": 0.9999})
    any_fail = any(v["status"] == "fail" for v in out["visualDiff"])
    if default_status == "pass":
        # If the default passed, an aggressive threshold must fail at least one.
        assert any_fail


def test_run_handles_missing_optional_fields():
    """designRefs and interactionFlows are optional; default to empty."""
    minimal = {
        "demoUrl": "https://x.example.com",
        "pages": ["/only"],
    }
    result = run(minimal)
    assert result["visualDiff"][0]["page"] == "/only"
    assert result["interactionResults"] == []
    # 1 page * 3 default viewports = 3 screenshots.
    assert len(result["screenshots"]) == 3


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------


def test_missing_demo_url_raises_skill_error():
    with pytest.raises(SkillError, match="demoUrl"):
        run({"pages": ["/x"]})


def test_missing_pages_raises_skill_error():
    with pytest.raises(SkillError, match="pages"):
        run({"demoUrl": "https://example.com"})


def test_invalid_pages_type_raises_skill_error():
    with pytest.raises(SkillError, match="pages"):
        run({"demoUrl": "https://example.com", "pages": "not-a-list"})


def test_empty_pages_raises_skill_error():
    with pytest.raises(SkillError, match="pages"):
        run({"demoUrl": "https://example.com", "pages": []})


def test_invalid_viewport_type_raises_skill_error():
    bad = dict(_valid_input())
    bad["viewports"] = [1920, 768, 375]  # ints, not strings
    with pytest.raises(SkillError, match="viewports"):
        run(bad)


def test_invalid_flow_shape_raises_skill_error():
    bad = dict(_valid_input())
    bad["interactionFlows"] = [{"steps": ["x"]}]  # missing name
    with pytest.raises(SkillError, match="interactionFlows"):
        run(bad)


def test_top_level_must_be_dict():
    with pytest.raises(SkillError, match="dict"):
        run("not a dict")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Failure handling
# ---------------------------------------------------------------------------


def test_handle_failure_returns_degraded_output():
    """handle_failure() returns a fail result with the error recorded."""
    err = RuntimeError("Playwright: target page crashed")
    out = handle_failure(err, _valid_input())

    assert out["overall"] == "fail"
    assert out["screenshots"] == []
    assert out["interactionResults"] == []
    assert out["consoleErrors"] == [{"level": "error", "message": "Playwright: target page crashed"}]
    assert "degraded" in out["report"]
    assert len(out["visualDiff"]) == 3
    for entry in out["visualDiff"]:
        assert entry["status"] == "fail"
        assert entry["diffScore"] == 0.0
        assert any("Playwright" in i for i in entry["issues"])


def test_handle_failure_with_non_dict_input():
    """handle_failure() must not crash when given garbage input."""
    out = handle_failure(ValueError("oops"), None)  # type: ignore[arg-type]
    assert out["overall"] == "fail"
    assert out["visualDiff"] == []
    assert out["failureReason"] == "oops"


def test_run_does_not_raise_on_execution_error(monkeypatch):
    """If _execute raises mid-pipeline, run() returns a degraded result."""
    from skills.skill_visual_diff_review import core as core_mod

    def boom(*_args, **_kwargs):
        raise RuntimeError("simulated network failure")

    monkeypatch.setattr(core_mod, "_execute", boom)
    out = run(_valid_input())
    assert out["overall"] == "fail"
    assert any("simulated network failure" in e["message"] for e in out["consoleErrors"])


# ---------------------------------------------------------------------------
# diff_engine — pHash / similarity
# ---------------------------------------------------------------------------


def test_phash_returns_64bit_unsigned_integer():
    fp = phash("hello world")
    assert isinstance(fp, int)
    assert 0 <= fp < (1 << HASH_BITS)


def test_phash_is_deterministic():
    assert phash("login page") == phash("login page")
    assert phash(b"binary\x00data") == phash(b"binary\x00data")


def test_phash_different_inputs_diverge():
    assert phash("page::/login") != phash("page::/dashboard")
    # The salt must change the fingerprint even for the same text.
    assert phash("/x", seed_salt="page") != phash("/x", seed_salt="ref")


def test_phash_similarity_identical_is_one():
    fp = phash("anything at all")
    assert similarity(fp, fp) == 1.0
    assert hamming_distance(fp, fp) == 0


def test_phash_similarity_different_is_strictly_less_than_one():
    a = phash("alpha")
    b = phash("beta")
    sim = similarity(a, b)
    assert 0.0 <= sim < 1.0
    assert hamming_distance(a, b) > 0


def test_phash_rejects_non_string_non_bytes():
    with pytest.raises(TypeError):
        phash(12345)  # type: ignore[arg-type]


def test_hamming_distance_rejects_out_of_range():
    with pytest.raises(ValueError):
        hamming_distance(1 << 64, 0)  # 65-bit value
    with pytest.raises(ValueError):
        hamming_distance(-1, 0)


# ---------------------------------------------------------------------------
# page_validator
# ---------------------------------------------------------------------------


def test_mock_screenshot_returns_valid_png():
    """The mocked screenshot must be a real, structurally valid PNG."""
    data = mock_screenshot("/login", "desktop-1920", size=2)
    # Signature.
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    # First chunk: IHDR.
    assert data[12:16] == b"IHDR"
    length = struct.unpack(">I", data[8:12])[0]
    assert length == 13  # IHDR data is always 13 bytes
    # Last chunk: IEND (the IEND chunk is exactly 12 bytes).
    assert data.endswith(b"IEND\xaeB`\x82")


def test_run_interaction_flows_matches_schema():
    flows = [
        {"name": "login", "steps": ["a", "b", "c"]},
        {"name": "empty", "steps": []},
    ]
    results = run_interaction_flows(flows)
    assert [r["flow"] for r in results] == ["login", "empty"]
    for r in results:
        assert set(r) == {"flow", "steps", "passed", "failed"}
        assert r["passed"] + r["failed"] == r["steps"]


def test_diff_page_marks_low_score_as_fail_with_issues():
    """Forcing a very high threshold should make every realistic page fail."""
    out = diff_page("/login", ["https://x/y.png"], threshold=0.9999)
    assert out["page"] == "/login"
    assert out["status"] == "fail"
    assert out["diffScore"] < 0.9999
    assert isinstance(out["issues"], list) and out["issues"]


def test_diff_page_no_design_refs_defaults_to_passing():
    """Without design refs the page is assumed to match (passing score)."""
    out = diff_page("/anything", design_refs=[], threshold=DEFAULT_THRESHOLD)
    assert out["status"] == "pass"
    assert "issues" not in out


# ---------------------------------------------------------------------------
# Aggregate pass/fail decision
# ---------------------------------------------------------------------------


def test_decide_overall_pass_when_all_clean():
    diffs = [{"page": p, "status": "pass", "diffScore": 0.9} for p in ("/a", "/b", "/c")]
    flows = [{"flow": "x", "steps": 1, "passed": 1, "failed": 0}]
    assert _decide_overall(diffs, flows) == "pass"


def test_decide_overall_fail_when_flow_step_fails():
    """Any interaction-flow failure is a P0 → overall fail."""
    diffs = [{"page": "/a", "status": "pass", "diffScore": 0.9}]
    flows = [{"flow": "login", "steps": 2, "passed": 1, "failed": 1}]
    assert _decide_overall(diffs, flows) == "fail"


def test_decide_overall_fail_when_more_than_20_percent_pages_fail():
    # 2 of 5 pages fail => 40% > 20% => fail.
    diffs = [
        *({"page": f"/p{i}", "status": "pass", "diffScore": 0.9} for i in range(3)),
        *({"page": f"/p{i}", "status": "fail", "diffScore": 0.6, "issues": ["x"]}
          for i in range(3, 5)),
    ]
    assert _decide_overall(diffs, []) == "fail"


def test_decide_overall_pass_when_exactly_20_percent_pages_fail():
    # 1 of 5 = 20% — not strictly greater than the limit.
    diffs = [
        *({"page": f"/p{i}", "status": "pass", "diffScore": 0.9} for i in range(4)),
        {"page": "/p4", "status": "fail", "diffScore": 0.6, "issues": ["x"]},
    ]
    assert _decide_overall(diffs, []) == "pass"
