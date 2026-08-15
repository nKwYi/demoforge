"""skill-component-implement 主逻辑。

按 _BASE_SPEC.md 实现 run / validate_input / _execute / handle_failure。
所有副作用通过 page_builder + tsx_generator 完成；本文件只做编排。
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any

# 同时支持 ``import skills.skill_component_implement`` 与直接 ``import core`` 两种模式。
try:
    from .page_builder import assemble_files, derive_dependencies  # type: ignore
    from .tsx_generator import (  # type: ignore
        collect_mock_api_paths,
        generate_component,
    )
except ImportError:  # 脚本式/单文件模式: 走 sys.path 直连
    from page_builder import assemble_files, derive_dependencies  # type: ignore
    from tsx_generator import (  # type: ignore
        collect_mock_api_paths,
        generate_component,
    )

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 异常
# ---------------------------------------------------------------------------

class SkillError(Exception):
    """Skill 失败异常（在 __init__.py 重新导出）。"""


# ---------------------------------------------------------------------------
# 输入验证
# ---------------------------------------------------------------------------

_REQUIRED_TOP_KEYS = ("page", "designTokens", "componentManifest", "mockApi", "codeStyle")
_VALID_LAYOUTS = {"centered-card", "split", "full-width"}
_VALID_CODE_STYLES = {"tailwind-css-modules", "tailwind-inline", "css-in-js"}


def validate_input(input_data: Any) -> bool:
    """验证输入是否符合 SKILL.md "输入 Schema"。

    Returns:
        True 表示合法。

    Raises:
        SkillError: 任一必填字段缺失或类型错误。
    """
    if not isinstance(input_data, dict):
        raise SkillError(f"input_data must be a dict, got {type(input_data).__name__}")

    for key in _REQUIRED_TOP_KEYS:
        if key not in input_data:
            raise SkillError(f"missing required field: {key}")

    page = input_data["page"]
    if not isinstance(page, dict):
        raise SkillError("page must be a dict")
    for f in ("name", "path", "layout"):
        if f not in page or not isinstance(page[f], str) or not page[f].strip():
            raise SkillError(f"page.{f} must be a non-empty string")
    if page["layout"] not in _VALID_LAYOUTS:
        raise SkillError(
            f"page.layout must be one of {sorted(_VALID_LAYOUTS)}, got {page['layout']!r}"
        )

    code_style = input_data["codeStyle"]
    if not isinstance(code_style, str) or code_style not in _VALID_CODE_STYLES:
        raise SkillError(
            f"codeStyle must be one of {sorted(_VALID_CODE_STYLES)}, got {code_style!r}"
        )

    if not isinstance(input_data["designTokens"], (dict, type(None))):
        raise SkillError("designTokens must be a dict or null")
    if not isinstance(input_data["componentManifest"], (list, dict, type(None))):
        raise SkillError("componentManifest must be a list, dict, or null")
    if not isinstance(input_data["mockApi"], (dict, list, str, type(None))):
        raise SkillError("mockApi must be a dict, list, str, or null")

    return True


# ---------------------------------------------------------------------------
# 主逻辑
# ---------------------------------------------------------------------------

def _preview_url(page_path: str, cdn_base: str | None = None) -> str:
    """为生成的页面生成一个稳定的 mock 预览 URL（仅占位, 不真访问）。"""
    base = cdn_base or "https://cdn.example.com"
    slug = (page_path or "/").strip("/").replace("/", "-") or "home"
    digest = hashlib.sha1(slug.encode("utf-8")).hexdigest()[:8]
    return f"{base}/preview/{slug}-{digest}.png"


def _execute(input_data: dict, config: dict) -> dict:
    """执行主逻辑：生成 tsx → 组装文件 → 派生依赖。"""
    logger.info("skill-component-implement start")

    page = input_data["page"]
    design_tokens = input_data.get("designTokens") or {}
    component_manifest = input_data.get("componentManifest") or []
    code_style = input_data["codeStyle"]
    mock_api = input_data.get("mockApi") or {}

    files = assemble_files(
        page=page,
        design_tokens=design_tokens,
        component_manifest=component_manifest,
        code_style=code_style,
        mock_api=mock_api,
        brand=config.get("brand", "Your App"),
    )

    # 至少要有页面文件
    if not any(f["path"].endswith("page.tsx") for f in files):
        raise SkillError("internal error: assembled files missing page.tsx")

    # tsx 不变量快速校验
    for f in files:
        if f["path"].endswith(".tsx") and "className" not in f["content"]:
            raise SkillError(f"generated tsx missing className: {f['path']}")

    # 派生依赖
    dependencies = derive_dependencies(
        code_style=code_style,
        manifest=component_manifest if isinstance(component_manifest, list) else [],
        mock_api=mock_api,
    )

    preview = _preview_url(page.get("path", "/"), cdn_base=config.get("preview_cdn"))
    used_api_paths = collect_mock_api_paths(mock_api)

    logger.info(
        "skill-component-implement done: files=%d deps=%d preview=%s",
        len(files),
        len(dependencies),
        preview,
    )

    return {
        "files": files,
        "dependencies": dependencies,
        "preview": preview,
        "meta": {
            "page": page,
            "codeStyle": code_style,
            "mockApiPaths": used_api_paths,
            "fileCount": len(files),
        },
    }


# ---------------------------------------------------------------------------
# 失败处理（按 SKILL.md 失败处理表）
# ---------------------------------------------------------------------------

def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """失败处理: 永远返回 dict（不抛）。

    退化策略:
    - SkillError: 返回带 status=failed + 错误信息的最小 dict, files=[]。
    - 其他 Exception: 同样包成 failed 状态, 记录到 logs。
    """
    err_type = error.__class__.__name__
    msg = str(error)
    logger.warning("skill-component-implement failed: %s: %s", err_type, msg)

    page = input_data.get("page") if isinstance(input_data, dict) else None
    page_name = page.get("name") if isinstance(page, dict) else "unknown"
    preview = _preview_url(
        page.get("path", "/") if isinstance(page, dict) else "/",
        cdn_base=config.get("preview_cdn") if isinstance(config, dict) else None,
    )

    return {
        "files": [],
        "dependencies": [],
        "preview": preview,
        "status": "failed",
        "error": {
            "type": err_type,
            "message": msg,
            "page": page_name,
        },
        "meta": {"degraded": True},
    }


# ---------------------------------------------------------------------------
# 对外主入口
# ---------------------------------------------------------------------------

def run(input_data: dict, config: dict | None = None) -> dict:
    """Skill 主入口。

    Args:
        input_data: 符合 SKILL.md 输入 Schema 的 dict。
        config: 可选配置 (例如 ``{"mock_llm": True}``) — 当前 mock 实现下被忽略。

    Returns:
        符合 SKILL.md 输出 Schema 的 dict。失败时由 ``handle_failure`` 接管。
    """
    config = config or {}
    logger.debug("run() called with config keys=%s", list(config.keys()))

    # 1. 验证输入
    if not validate_input(input_data):
        # validate_input 自身会抛 SkillError；这里只是兜底。
        raise SkillError(f"Invalid input: {input_data!r}")

    # 2. 执行主逻辑
    try:
        return _execute(input_data, config)
    except Exception as exc:  # noqa: BLE001 - 故意捕获一切转交 handle_failure
        # 3. 失败处理
        return handle_failure(exc, input_data, config)
