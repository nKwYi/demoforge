"""skill-visual-diff-review — orchestrator.

Implements the visual-diff-review skill contract:
    * ``run(input_data, config)``         main entry
    * ``validate_input(input_data)``      schema guard
    * ``handle_failure(error, ...)``      degraded-result fallback

Pipeline (mocked in this sub-agent demo):
    1. Validate input.
    2. For each page → diff score (via :mod:`diff_engine` + mock refs).
    3. For each (page, viewport) → mock PNG screenshot URL.
    4. For each interaction flow → mock pass/fail summary.
    5. Collect mock console errors.
    6. Decide overall pass/fail.
    7. Return the structured QA report.
"""
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from .page_validator import (
    DEFAULT_THRESHOLD,
    collect_console_errors,
    diff_page,
    mock_screenshot,
    run_interaction_flows,
)

__all__ = ["run", "validate_input", "handle_failure", "SkillError", "_decide_overall"]

logger = logging.getLogger(__name__)


class SkillError(Exception):
    """Raised for unrecoverable input validation errors."""


# Hard cap from SKILL.md: more than 20% of pages failing ⇒ overall fail.
FAIL_RATIO_LIMIT = 0.20
DEFAULT_VIEWPORTS = ("desktop-1920", "tablet-768", "mobile-375")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def validate_input(input_data: Any) -> bool:
    """Validate the input dict. Raises :class:`SkillError` on bad input."""
    if not isinstance(input_data, dict):
        raise SkillError(
            f"input_data must be a dict, got {type(input_data).__name__}"
        )

    demo_url = input_data.get("demoUrl")
    if not isinstance(demo_url, str) or not demo_url.strip():
        raise SkillError("input_data.demoUrl is required and must be a non-empty string")

    pages = input_data.get("pages")
    if not isinstance(pages, list) or not pages:
        raise SkillError("input_data.pages must be a non-empty list of strings")
    for i, p in enumerate(pages):
        if not isinstance(p, str) or not p.strip():
            raise SkillError(f"input_data.pages[{i}] must be a non-empty string")

    viewports = input_data.get("viewports", list(DEFAULT_VIEWPORTS))
    if not isinstance(viewports, list) or not viewports:
        raise SkillError("input_data.viewports must be a non-empty list of strings")
    for i, v in enumerate(viewports):
        if not isinstance(v, str) or not v.strip():
            raise SkillError(f"input_data.viewports[{i}] must be a non-empty string")

    design_refs = input_data.get("designRefs", [])
    if not isinstance(design_refs, list):
        raise SkillError("input_data.designRefs must be a list when provided")
    for i, u in enumerate(design_refs):
        if not isinstance(u, str):
            raise SkillError(f"input_data.designRefs[{i}] must be a string")

    flows = input_data.get("interactionFlows", [])
    if not isinstance(flows, list):
        raise SkillError("input_data.interactionFlows must be a list when provided")
    for i, f in enumerate(flows):
        if not isinstance(f, dict):
            raise SkillError(f"input_data.interactionFlows[{i}] must be a dict")
        if not f.get("name"):
            raise SkillError(f"input_data.interactionFlows[{i}].name is required")
        if "steps" in f and not isinstance(f["steps"], list):
            raise SkillError(
                f"input_data.interactionFlows[{i}].steps must be a list when provided"
            )
    return True


def run(
    input_data: Dict[str, Any],
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Skill entry point. See ``SKILL.md`` for input/output schemas.

    Args:
        input_data: Dict matching SKILL.md "输入 Schema".
        config: Optional overrides (e.g. ``diffThreshold``).

    Returns:
        Dict matching SKILL.md "输出 Schema".

    Raises:
        SkillError: only for input validation problems. Execution-time
            failures are converted to a degraded result via
            :func:`handle_failure`.
    """
    config = config or {}
    validate_input(input_data)
    try:
        return _execute(input_data, config)
    except SkillError:
        # Validation already passed; re-raise so the caller learns about
        # mid-pipeline validation bugs.
        raise
    except Exception as exc:  # noqa: BLE001 — degraded fallback per spec
        logger.exception("skill-visual-diff-review: execution failed")
        return handle_failure(exc, input_data, config)


def handle_failure(
    error: BaseException,
    input_data: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Map an execution error to a degraded-but-honest QA result.

    Per SKILL.md "失败处理" table:
      * Demo URL unreachable → skip visual diff, keep interaction results.
      * Hard timeout         → best-effort result with known-issue flag.
      * Anything else        → partial result with ``failureReason`` set.
    """
    logger.warning("skill-visual-diff-review: handling failure: %s", error)
    input_data = input_data if isinstance(input_data, dict) else {}
    cdn_base = (config or {}).get("cdn_base") if config else None
    pages = list(input_data.get("pages") or [])

    return {
        "overall": "fail",
        "visualDiff": [
            {
                "page": p,
                "diffScore": 0.0,
                "status": "fail",
                "issues": [f"未完成验证: {error}"],
            }
            for p in pages
        ],
        "interactionResults": [],
        "consoleErrors": [{"level": "error", "message": str(error)}],
        "report": _mock_report_url(input_data, degraded=True, cdn_base=cdn_base),
        "screenshots": [],
        "failureReason": str(error),
    }


# ---------------------------------------------------------------------------
# Internal execution
# ---------------------------------------------------------------------------


def _execute(
    input_data: Dict[str, Any],
    config: Dict[str, Any],
) -> Dict[str, Any]:
    started = time.time()
    cdn_base = (config or {}).get("cdn_base")

    pages: List[str] = list(input_data["pages"])
    viewports: List[str] = list(input_data.get("viewports") or DEFAULT_VIEWPORTS)
    design_refs: List[str] = list(input_data.get("designRefs") or [])
    flows: List[Dict[str, Any]] = list(input_data.get("interactionFlows") or [])

    threshold = float(config.get("diffThreshold", DEFAULT_THRESHOLD))
    if not 0.0 <= threshold <= 1.0:
        raise SkillError(
            f"config.diffThreshold must be in [0, 1], got {threshold!r}"
        )

    logger.info(
        "visual-diff-review start: %d page(s), %d viewport(s), %d flow(s), threshold=%.2f",
        len(pages), len(viewports), len(flows), threshold,
    )

    # 1. Per-page visual diff.
    visual_diff: List[Dict[str, Any]] = [
        diff_page(page, design_refs, threshold=threshold) for page in pages
    ]

    # 2. Mock screenshots — one per (page, viewport) pair.
    screenshots: List[str] = []
    for page in pages:
        for vp in viewports:
            png = mock_screenshot(page, vp)
            screenshots.append(_mock_screenshot_url(page, vp, len(png), cdn_base=cdn_base))

    # 3. Mock interaction flows.
    interaction_results = run_interaction_flows(flows)

    # 4. Mock console errors.
    console_errors = collect_console_errors(pages)

    # 5. Aggregate pass/fail.
    overall = _decide_overall(visual_diff, interaction_results)

    elapsed = time.time() - started
    logger.info("visual-diff-review done in %.2fs: overall=%s", elapsed, overall)

    return {
        "overall": overall,
        "visualDiff": visual_diff,
        "interactionResults": interaction_results,
        "consoleErrors": console_errors,
        "report": _mock_report_url(input_data, elapsed=elapsed, cdn_base=cdn_base),
        "screenshots": screenshots,
    }


def _decide_overall(
    visual_diff: List[Dict[str, Any]],
    interaction_results: List[Dict[str, Any]],
) -> str:
    """Overall pass/fail decision.

    Rules (evaluated top to bottom):
      1. Any interaction flow with ``failed > 0`` → ``"fail"`` (P0).
      2. More than :data:`FAIL_RATIO_LIMIT` of pages failed → ``"fail"``.
      3. Otherwise → ``"pass"``.
    """
    if any(r.get("failed", 0) > 0 for r in interaction_results):
        return "fail"
    if not visual_diff:
        return "pass"
    fail_count = sum(1 for v in visual_diff if v.get("status") == "fail")
    if fail_count / len(visual_diff) > FAIL_RATIO_LIMIT:
        return "fail"
    return "pass"


# ---------------------------------------------------------------------------
# Mock URL helpers
# ---------------------------------------------------------------------------


def _mock_screenshot_url(page: str, viewport: str, size_bytes: int, cdn_base: str | None = None) -> str:
    base = cdn_base or "https://cdn.example.com"
    safe_page = page.strip("/").replace("/", "_") or "root"
    return f"{base}/qa/{safe_page}-{viewport}.png"


def _mock_report_url(
    input_data: Dict[str, Any],
    *,
    degraded: bool = False,
    elapsed: float = 0.0,
    cdn_base: str | None = None,
) -> str:
    base_cdn = cdn_base or "https://cdn.example.com"
    demo_base = ""
    if isinstance(input_data, dict):
        demo_base = str(input_data.get("demoUrl", "")).rstrip("/")
    suffix = "-degraded" if degraded else ""
    seed = f"{demo_base}|{elapsed:.4f}|{suffix}"
    rid = uuid.uuid5(uuid.NAMESPACE_URL, seed).hex[:12]
    return f"{base_cdn}/qa/{rid}{suffix}.md"
