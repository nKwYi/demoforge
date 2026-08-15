"""Mock page-validation helpers.

The real production pipeline would:
    * drive Playwright across multiple browser contexts (one per viewport),
    * capture full-page WebP screenshots into OSS,
    * record interaction traces for replay,
    * subscribe to ``console`` and ``pageerror`` events to surface errors.

For the sub-agent demo we replace every one of those with a deterministic
mock that still produces a structurally valid output. The PNG returned by
:meth:`mock_screenshot` is a real 1x1 (or NxN) image so callers that try
to decode the bytes won't blow up.
"""
from __future__ import annotations

import hashlib
import random
import struct
import zlib
from typing import Any, Dict, List, Optional

from .diff_engine import phash, similarity

__all__ = [
    "mock_screenshot",
    "run_interaction_flows",
    "collect_console_errors",
    "diff_page",
    "DEFAULT_THRESHOLD",
]

# Seeded RNG keeps the demo reproducible across runs.
_rng = random.Random(0xC0FFEE)

DEFAULT_THRESHOLD = 0.85

# Pool of mock issues — used to label failed pages in the QA report.
_ISSUE_POOL = [
    "按钮对齐偏差",
    "颜色偏差",
    "字体回退",
    "间距过大",
    "图标缺失",
    "加载态残留",
    "响应式断点错位",
    "可点击区域过小",
]

# ---------------------------------------------------------------------------
# Mock screenshot — returns a structurally valid PNG.
# ---------------------------------------------------------------------------

_PNG_SIG = b"\x89PNG\r\n\x1a\n"


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    """Build one PNG chunk: [length][tag][data][crc]."""
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def mock_screenshot(page: str, viewport: str, *, size: int = 1) -> bytes:
    """Generate a small but valid PNG tinted by ``(page, viewport)``.

    Args:
        page: Path of the page being captured (e.g. ``"/login"``).
        viewport: Viewport key (e.g. ``"desktop-1920"``).
        size: Square pixel size; ``size >= 1``. Default ``1`` (1x1).

    Returns:
        PNG bytes suitable for writing to disk.
    """
    if size < 1:
        raise ValueError(f"size must be >= 1, got {size}")

    # Tint the pixel so different pages produce different bytes.
    seed = hashlib.md5(f"{page}|{viewport}".encode("utf-8")).digest()
    r, g, b = seed[0], seed[1], seed[2]

    row = b"\x00" + bytes((r, g, b)) * size  # filter byte + RGB pixels
    raw = row * size
    idat = zlib.compress(raw, 9)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        _PNG_SIG
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------------------
# Mock interaction flows.
# ---------------------------------------------------------------------------


def _flow_summary(flow: Dict[str, Any]) -> Dict[str, Any]:
    """Mock the result of running one interaction flow end-to-end."""
    name = str(flow.get("name", "unnamed"))
    steps = flow.get("steps")
    if not isinstance(steps, list):
        raise ValueError(
            f"flow.steps must be a list, got {type(steps).__name__}"
        )

    total = len(steps)
    # Mock: 90% of flows pass cleanly. 10% fail exactly one step.
    if total == 0 or _rng.random() < 0.9:
        passed, failed = total, 0
    else:
        passed, failed = max(total - 1, 0), 1 if total else 0
    return {
        "flow": name,
        "steps": total,
        "passed": passed,
        "failed": failed,
    }


def run_interaction_flows(flows: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Mock-validate a list of interaction flows. ``None`` → empty list."""
    return [_flow_summary(f) for f in (flows or [])]


# ---------------------------------------------------------------------------
# Mock console-error collection.
# ---------------------------------------------------------------------------


def collect_console_errors(pages: Optional[List[str]]) -> List[Dict[str, str]]:
    """Mock console error collection — usually empty.

    Returns 5% chance of one benign warning per page so the demo shows
    that the field is populated. Real implementation would subscribe to
    Playwright's ``page.on("console", ...)`` and ``page.on("pageerror", ...)``.
    """
    errors: List[Dict[str, str]] = []
    for page in pages or []:
        if _rng.random() < 0.05:
            errors.append({
                "page": page,
                "level": "warning",
                "message": "Mock: resource hint preloaded but not used within 3s",
            })
    return errors


# ---------------------------------------------------------------------------
# Per-page diff score (mocked but routed through the real diff engine).
# ---------------------------------------------------------------------------


def _issues_for_low_score(score: float) -> List[str]:
    """Pick a handful of mock issues when a page falls below threshold."""
    if score >= DEFAULT_THRESHOLD:
        return []
    if score >= 0.75:
        n = 1
    elif score >= 0.65:
        n = 2
    else:
        n = 3
    return _rng.sample(_ISSUE_POOL, k=min(n, len(_ISSUE_POOL)))


def diff_page(
    page: str,
    design_refs: List[str],
    *,
    threshold: float = DEFAULT_THRESHOLD,
) -> Dict[str, Any]:
    """Compute a diff score for one page.

    The score is derived from the pHash similarity between the page's
    deterministic fingerprint and each design-ref's fingerprint, then
    averaged. This keeps the same input producing the same score across
    runs, while still varying across different pages / refs.
    """
    page_fp = phash(f"page::{page}", seed_salt="vdiff")

    if design_refs:
        sims = [
            similarity(
                page_fp,
                phash(f"ref::{u}", seed_salt="vdiff"),
            )
            for u in design_refs
        ]
        score = sum(sims) / len(sims)
    else:
        # No design refs → assume a passing score (so the demo isn't noisy).
        score = 0.90

    score = round(max(0.0, min(1.0, score)), 3)
    status = "pass" if score >= threshold else "fail"
    item: Dict[str, Any] = {
        "page": page,
        "diffScore": score,
        "status": status,
    }
    if status == "fail":
        item["issues"] = _issues_for_low_score(score)
    return item
