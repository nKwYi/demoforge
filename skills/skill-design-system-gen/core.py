"""
skill-design-system-gen 主逻辑
==============================

把 PRD 翻译成可工程化的设计系统：
1. 选风格模板 → 生成 Design Token
2. 选组件清单（按 maxComponents 限制 + 自动合并）
3. 生成 Tailwind 配置源码
4. 输出 mock 页面草图 URL 列表
"""

from __future__ import annotations
import logging
import re
from typing import Any

from .tokens import build_tokens, list_styles, list_color_moods
from .components import select_components, list_all_components
from .tailwind_gen import generate_tailwind_config


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 常量 / 兜底
# ---------------------------------------------------------------------------

_MOCK_CDN_BASE = "https://cdn.example.com/mock"
_DEFAULT_VISUAL_STYLE = "flat"
_DEFAULT_COLOR_MOOD = "blue"
_DEFAULT_MAX_COMPONENTS = 20
_HARD_MAX_COMPONENTS = 20

# 简单的页面识别规则
_PAGE_KEYWORDS: list[tuple[str, list[str]]] = [
    ("login", ["login", "signin", "sign in", "登录", "登入"]),
    ("register", ["register", "signup", "sign up", "注册"]),
    ("dashboard", ["dashboard", "home", "panel", "首页", "仪表盘"]),
    ("profile", ["profile", "account", "user page", "个人", "账户"]),
    ("settings", ["settings", "preferences", "config", "设置", "偏好"]),
    ("pricing", ["pricing", "plan", "subscription", "价格", "套餐"]),
    ("checkout", ["checkout", "payment", "billing", "支付", "结算"]),
    ("list", ["list", "browse", "feed", "列表"]),
    ("detail", ["detail", "view", "show", "详情"]),
    ("admin", ["admin", "manage", "后台", "管理"]),
    ("report", ["report", "analytics", "stats", "报表", "分析"]),
    ("help", ["help", "faq", "docs", "帮助", "文档"]),
]


# ---------------------------------------------------------------------------
# 公开异常（被 __init__.py 重新导出）
# ---------------------------------------------------------------------------

class SkillError(Exception):
    """Skill 失败异常（与 __init__.py 中定义等价，这里导出一份以满足 type hint）。"""
    pass


# ---------------------------------------------------------------------------
# 输入验证
# ---------------------------------------------------------------------------

def validate_input(input_data: Any) -> bool:
    """
    验证输入是否符合 Schema。

    必填字段：
    - prd: dict 或可解析的结构
    - stylePreference: dict，含 visualStyle / colorMood

    可选字段：
    - constraints: dict，含 maxComponents / mustUseShadcn
    """
    if not isinstance(input_data, dict):
        logger.warning("input_data is not a dict: %r", type(input_data))
        return False

    if "prd" not in input_data:
        logger.warning("missing 'prd' field")
        return False

    prd = input_data["prd"]
    if prd is None or (isinstance(prd, (dict, list, str)) and len(prd) == 0):
        logger.warning("'prd' is empty")
        return False

    if "stylePreference" not in input_data:
        logger.warning("missing 'stylePreference' field")
        return False

    style_pref = input_data["stylePreference"]
    if not isinstance(style_pref, dict):
        logger.warning("'stylePreference' is not a dict")
        return False

    if "visualStyle" not in style_pref or not isinstance(style_pref["visualStyle"], str):
        logger.warning("'visualStyle' missing or not a string")
        return False

    if "colorMood" not in style_pref or not isinstance(style_pref["colorMood"], str):
        logger.warning("'colorMood' missing or not a string")
        return False

    # constraints 可选
    if "constraints" in input_data:
        constraints = input_data["constraints"]
        if not isinstance(constraints, dict):
            logger.warning("'constraints' is not a dict")
            return False
        if "maxComponents" in constraints and not isinstance(constraints["maxComponents"], int):
            logger.warning("'maxComponents' is not an int")
            return False

    return True


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def _resolve_visual_style(style_pref: dict) -> str:
    """解析 visualStyle，缺失或非法时回退到默认风格。"""
    style = style_pref.get("visualStyle", _DEFAULT_VISUAL_STYLE)
    supported = list_styles()
    if style not in supported:
        logger.warning("unsupported visualStyle '%s', falling back to %s", style, _DEFAULT_VISUAL_STYLE)
        return _DEFAULT_VISUAL_STYLE
    return style


def _resolve_color_mood(style_pref: dict) -> str:
    """解析 colorMood，缺失或非法时回退到默认。"""
    mood = style_pref.get("colorMood", _DEFAULT_COLOR_MOOD)
    supported = list_color_moods()
    if mood not in supported:
        logger.warning("unsupported colorMood '%s', falling back to %s", mood, _DEFAULT_COLOR_MOOD)
        return _DEFAULT_COLOR_MOOD
    return mood


def _resolve_max_components(input_data: dict) -> int:
    """从 constraints 解析 maxComponents，clamp 到 [1, 20]。"""
    constraints = input_data.get("constraints", {}) or {}
    raw = constraints.get("maxComponents", _DEFAULT_MAX_COMPONENTS)
    try:
        n = int(raw)
    except (TypeError, ValueError):
        return _DEFAULT_MAX_COMPONENTS
    if n < 1:
        return 1
    if n > _HARD_MAX_COMPONENTS:
        return _HARD_MAX_COMPONENTS
    return n


def _extract_pages(prd: Any) -> list[str]:
    """
    从 PRD 里识别页面名（login / dashboard / settings 等）。
    没识别出来时返回 ["home", "detail"] 兜底。
    """
    text = _flatten(prd).lower()
    found: list[str] = []
    for name, kws in _PAGE_KEYWORDS:
        for kw in kws:
            if kw.lower() in text:
                found.append(name)
                break
    if not found:
        found = ["home", "detail"]
    # 去重保序
    seen: set[str] = set()
    result: list[str] = []
    for p in found:
        if p not in seen:
            seen.add(p)
            result.append(p)
    return result


def _flatten(obj: Any) -> str:
    """递归把 dict / list 拍平成字符串。"""
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        return " ".join(_flatten(v) for v in obj.values())
    if isinstance(obj, list):
        return " ".join(_flatten(v) for v in obj)
    return ""


def _page_mockup_urls(pages: list[str], style: str, cdn_base: str | None = None) -> list[str]:
    """生成 mock 页面草图 URL。"""
    base = cdn_base or _MOCK_CDN_BASE
    return [f"{base}/{style}/{p}.png" for p in pages]


# ---------------------------------------------------------------------------
# 失败处理
# ---------------------------------------------------------------------------

def handle_failure(error: Exception, input_data: dict, config: dict) -> dict:
    """
    失败处理：按 SKILL.md 失败表返回降级结果。

    - 风格非法 → 兜底预设模板（flat / blue）
    - 组件超限 → 自动合并
    - 其他异常 → 返回一个最小可用输出
    """
    logger.error("skill-design-system-gen failed: %s", error, exc_info=True)

    try:
        # 兜底用 flat / blue / 5 个核心组件
        tokens = build_tokens(_DEFAULT_VISUAL_STYLE, _DEFAULT_COLOR_MOOD)
        config_str = generate_tailwind_config(tokens, _DEFAULT_VISUAL_STYLE)
        components = select_components(
            input_data.get("prd", {}),
            max_components=min(_resolve_max_components(input_data), 5),
        )
        return {
            "designTokens": tokens,
            "tailwindConfig": config_str,
            "componentManifest": components,
            "pageMockups": [(config.get("cdn_base") or _MOCK_CDN_BASE) + "/fallback/home.png"],
            "_degraded": True,
            "_error": str(error),
        }
    except Exception as inner:  # pragma: no cover - 兜底中的兜底
        logger.critical("degraded fallback also failed: %s", inner)
        return {
            "designTokens": {},
            "tailwindConfig": "",
            "componentManifest": [],
            "pageMockups": [],
            "_degraded": True,
            "_error": f"{type(error).__name__}: {error}; fallback: {inner}",
        }


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------

def run(input_data: dict, config: dict | None = None) -> dict:
    """
    Skill 主入口。

    Args:
        input_data: 符合 SKILL.md 输入 Schema 的 dict
        config: 可选配置（预留 LLM key / model 等）

    Returns:
        符合 SKILL.md 输出 Schema 的 dict
    """
    config = config or {}

    if not validate_input(input_data):
        raise SkillError(f"Invalid input: {input_data!r}")

    try:
        return _execute(input_data, config)
    except SkillError:
        raise
    except Exception as e:
        return handle_failure(e, input_data, config)


def _execute(input_data: dict, config: dict) -> dict:
    """执行主逻辑。"""
    style_pref = input_data.get("stylePreference", {})
    visual_style = _resolve_visual_style(style_pref)
    color_mood = _resolve_color_mood(style_pref)
    max_components = _resolve_max_components(input_data)

    logger.info(
        "design-system-gen: style=%s mood=%s maxComponents=%d",
        visual_style, color_mood, max_components,
    )

    # 1. Design Token
    tokens = build_tokens(visual_style, color_mood)

    # 2. 组件清单（按 PRD 关键词挑选 + 上限截断/合并）
    manifest = select_components(input_data.get("prd"), max_components=max_components)

    # 3. Tailwind 配置
    tw_config = generate_tailwind_config(tokens, visual_style)

    # 4. 页面草图 URL（可被 config.cdn_base 覆盖）
    pages = _extract_pages(input_data.get("prd"))
    cdn_base = config.get("cdn_base")
    mockups = _page_mockup_urls(pages, visual_style, cdn_base)

    # 可选：mustUseShadcn 提示（写进 manifest 注释，不改变结构）
    constraints = input_data.get("constraints", {}) or {}
    must_shadcn = bool(constraints.get("mustUseShadcn", False))
    if must_shadcn:
        for item in manifest:
            item.setdefault("source", "shadcn")

    return {
        "designTokens": tokens,
        "tailwindConfig": tw_config,
        "componentManifest": manifest,
        "pageMockups": mockups,
    }
