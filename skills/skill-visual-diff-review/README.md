# skill-visual-diff-review

> Auto-verify a deployed demo against its design spec — find issues before users do.

This skill is the **QA Reviewer**'s tool. Given a deployed demo URL, the
design references it should match, and the interaction flows it should
support, it produces a structured QA report that the rest of the
DemoForge multi-agent system can act on.

---

## What it does

1. **Captures** one screenshot per `(page, viewport)` pair (mocked here).
2. **Hashes** the page identity with a 64-bit pHash and compares it to the
   design references' fingerprints to produce a diff score.
3. **Runs** every supplied interaction flow end-to-end (mocked).
4. **Collects** console errors (mocked).
5. **Decides** pass / fail based on per-page thresholds and flow results.
6. **Writes** a markdown QA report URL back to the caller.

The real production pipeline swaps the mocked steps for:

* **Playwright** with multiple browser contexts (one per viewport) for
  concurrent capture.
* **WebP** screenshots written to OSS with a ``srcset``.
* **SSIM / perceptual hash** computed on the *actual* rendered pixels.
* **Optional Claude Sonnet 4** second-pass for human-readable fix
  suggestions, invoked only when ``diffScore < 0.85`` to control cost.

---

## Usage

From the project root (so ``skills/`` is importable):

```python
from skills.skill_visual_diff_review import run

result = run({
    "demoUrl": "https://demoforge-demo.vercel.app",
    "designRefs": [
        "https://cdn.demoforge.local/refs/login.png",
    ],
    "pages": ["/login", "/dashboard", "/settings"],
    "viewports": ["desktop-1920", "tablet-768", "mobile-375"],
    "interactionFlows": [
        {
            "name": "login",
            "steps": ["fill email", "fill password", "submit"],
        },
    ],
})

print(result["overall"])  # "pass" or "fail"
for item in result["visualDiff"]:
    print(item["page"], item["diffScore"], item["status"])
```

Output (truncated):

```python
{
    "overall": "fail",
    "visualDiff": [
        {"page": "/login", "diffScore": 0.531, "status": "fail",
         "issues": ["字体回退", "按钮对齐偏差", "响应式断点错位"]},
    ],
    "interactionResults": [
        {"flow": "login", "steps": 3, "passed": 3, "failed": 0},
    ],
    "consoleErrors": [],
    "report": "https://cdn.demoforge.local/qa/2da15f6ea16d.md",
    "screenshots": [
        "https://cdn.demoforge.local/qa/login-desktop-1920.png",
        ...
    ],
}
```

---

## Configuration

| Key             | Type   | Default                | Meaning |
| --------------- | ------ | ---------------------- | ------- |
| `diffThreshold` | float  | `0.85`                 | Per-page similarity below this is `status: "fail"`. Must be in `[0, 1]`. |
| `mock_llm`      | bool   | `True`                 | Reserved for the optional LLM second-pass. Currently a no-op. |

`demoUrl`, `pages`, and `viewports` are required. `designRefs` and
`interactionFlows` default to empty lists.

---

## Module layout

| File                  | Purpose |
| --------------------- | ------- |
| `__init__.py`         | Public surface: re-exports `run` and `SkillError`. |
| `core.py`             | Orchestrator: `run`, `validate_input`, `handle_failure`, `_decide_overall`. |
| `diff_engine.py`      | 64-bit pHash (SHA-256 truncated) + Hamming similarity. Pure stdlib. |
| `page_validator.py`   | Mock screenshot / interaction / console-error helpers. |
| `test_core.py`        | Pytest suite (28 tests covering validation, diff engine, decision logic). |

`core.py` is **268 lines**, well under the 300-line cap from `_BASE_SPEC.md`.

---

## Pass / fail decision

`overall` is decided by `_decide_overall()` in `core.py`. Rules (top-down):

1. Any interaction flow with ``failed > 0`` → **fail** (P0).
2. More than 20% of pages with ``status == "fail"`` → **fail**.
3. Otherwise → **pass**.

The 20% threshold mirrors the SKILL.md note: *“像素对比差异 > 20% →
自动反馈 Manager 重新派单给 Frontend Worker”*.

---

## Failure handling

| Scenario                            | Behavior |
| ----------------------------------- | -------- |
| Missing / wrong-type input          | Raises `SkillError`. |
| `demoUrl` unreachable               | Returns degraded `overall: "fail"` with `failureReason`. |
| Hard 28-min timeout                 | Same degraded shape — caller checks `failureReason`. |
| Any other uncaught exception        | Caught in `run()` and routed through `handle_failure()`. |

The degraded result always includes one `visualDiff` stub per requested
page (so the caller can iterate without KeyError surprises) and an
`interactionResults == []` placeholder.

---

## Testing

```bash
python -m pytest skills/skill-visual-diff-review/test_core.py -v
```

Current status: **28 passed** in ~0.1s. The suite is **stdlib-only** — no
Playwright, no Pillow, no numpy.

---

## Implementation notes

### Why the dynamic loader in `skills/__init__.py`

Python doesn't allow hyphens in module names, but our skill directories
use hyphens (`skill-visual-diff-review/`) for readability. The package
``__init__.py`` walks the directory at import time and registers each
`skill-*/` subpackage under its underscore form
(`skills.skill_visual_diff_review`) so user code can write the
ergonomic import. A sibling-skill `__init__.py` that fails to load is
skipped with a warning so one buggy skill can't take down the others.

### Why absolute imports inside the package

`__init__.py` and `core.py` use absolute imports
(`from skills.skill_visual_diff_review.core import ...`) rather than
relative ones. Pytest's importlib-based test loader runs `__init__.py`
with `__package__` not always set, which makes `from .core import ...`
fail at collection time. Absolute imports survive that.

### Why a seeded RNG in `page_validator`

`random.Random(0xC0FFEE)` keeps the demo reproducible across runs. Real
production code would replace the RNG with the actual Playwright/SSIM
results.

---

## Known limits & next steps

* **Mocked screenshots.** Real version should drive Playwright multi-context
  for concurrent multi-viewport capture and write WebP to OSS.
* **Mocked interactions.** Real version should record Playwright traces so
  failures can be replayed.
* **Mocked diff scores.** Real version should compare the actual rendered
  pixels (SSIM or perceptual hash on the screenshot, not the page path).
* **No LLM second-pass yet.** When wired up, only invoke it on
  `diffScore < 0.85` to control cost.
* **No screenshot diffing between viewports.** A real version should also
  compare desktop vs. mobile to catch responsive-regression bugs.

---

> DemoForge · Mavis 协作出品 · Apache 2.0
