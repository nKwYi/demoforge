"""
组件清单生成
============

根据 PRD 提取所需组件，按 maxComponents 限制返回。
超过上限时自动合并相似组件（如 Button + IconButton → Button with icon prop）。
"""

from __future__ import annotations
import re
from typing import Any


# ---------------------------------------------------------------------------
# 组件库
# ---------------------------------------------------------------------------
# 每个组件的元数据：
#   name: 组件名
#   category: 分类
#   variants: 支持的变体
#   shadcn: 是否有 shadcn 对应
#   keywords: 触发关键词（用于从 PRD 文本中识别）
#   default_count: 默认使用次数
# ---------------------------------------------------------------------------

_COMPONENT_LIBRARY: list[dict[str, Any]] = [
    {
        "name": "Button",
        "category": "action",
        "variants": ["primary", "secondary", "ghost", "destructive"],
        "shadcn": True,
        "keywords": ["button", "click", "submit", "confirm", "cta", "action"],
        "default_count": 8,
    },
    {
        "name": "IconButton",
        "category": "action",
        "variants": ["primary", "ghost"],
        "shadcn": True,
        "keywords": ["icon", "icon-button", "toolbar"],
        "default_count": 3,
    },
    {
        "name": "Input",
        "category": "form",
        "variants": ["default", "error", "disabled"],
        "shadcn": True,
        "keywords": ["input", "text field", "form", "search box", "搜索框"],
        "default_count": 5,
    },
    {
        "name": "Textarea",
        "category": "form",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["textarea", "long text", "description", "备注"],
        "default_count": 2,
    },
    {
        "name": "Select",
        "category": "form",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["select", "dropdown", "picker", "下拉"],
        "default_count": 3,
    },
    {
        "name": "Checkbox",
        "category": "form",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["checkbox", "check", "同意", "remember me"],
        "default_count": 2,
    },
    {
        "name": "RadioGroup",
        "category": "form",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["radio", "single choice", "单选"],
        "default_count": 1,
    },
    {
        "name": "Switch",
        "category": "form",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["switch", "toggle", "开关"],
        "default_count": 2,
    },
    {
        "name": "Card",
        "category": "container",
        "variants": ["elevated", "outlined", "filled"],
        "shadcn": True,
        "keywords": ["card", "panel", "tile", "卡片"],
        "default_count": 6,
    },
    {
        "name": "Modal",
        "category": "overlay",
        "variants": ["default", "destructive"],
        "shadcn": True,
        "keywords": ["modal", "dialog", "popup", "弹窗", "确认框"],
        "default_count": 2,
    },
    {
        "name": "Drawer",
        "category": "overlay",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["drawer", "side panel", "侧滑"],
        "default_count": 1,
    },
    {
        "name": "Tooltip",
        "category": "overlay",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["tooltip", "hint", "提示"],
        "default_count": 4,
    },
    {
        "name": "Toast",
        "category": "feedback",
        "variants": ["success", "error", "info"],
        "shadcn": True,
        "keywords": ["toast", "notification", "snackbar", "提示"],
        "default_count": 3,
    },
    {
        "name": "Alert",
        "category": "feedback",
        "variants": ["info", "warning", "error", "success"],
        "shadcn": True,
        "keywords": ["alert", "banner", "warning", "警告"],
        "default_count": 2,
    },
    {
        "name": "Tabs",
        "category": "navigation",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["tab", "tabs", "switch view", "标签页"],
        "default_count": 2,
    },
    {
        "name": "Navbar",
        "category": "navigation",
        "variants": ["default"],
        "shadcn": False,
        "keywords": ["navbar", "top bar", "header", "导航栏"],
        "default_count": 1,
    },
    {
        "name": "Sidebar",
        "category": "navigation",
        "variants": ["default", "collapsed"],
        "shadcn": False,
        "keywords": ["sidebar", "side menu", "侧边栏"],
        "default_count": 1,
    },
    {
        "name": "Breadcrumb",
        "category": "navigation",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["breadcrumb", "面包屑", "path"],
        "default_count": 2,
    },
    {
        "name": "Pagination",
        "category": "navigation",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["pagination", "pager", "上一页", "翻页"],
        "default_count": 2,
    },
    {
        "name": "DataTable",
        "category": "data",
        "variants": ["default", "sortable", "selectable"],
        "shadcn": True,
        "keywords": ["table", "list", "data", "rows", "columns", "列表", "表格"],
        "default_count": 2,
    },
    {
        "name": "Chart",
        "category": "data",
        "variants": ["line", "bar", "pie"],
        "shadcn": False,
        "keywords": ["chart", "graph", "dashboard", "stat", "图表", "数据可视化"],
        "default_count": 3,
    },
    {
        "name": "Avatar",
        "category": "display",
        "variants": ["default", "group"],
        "shadcn": True,
        "keywords": ["avatar", "user", "profile pic", "头像"],
        "default_count": 4,
    },
    {
        "name": "Badge",
        "category": "display",
        "variants": ["default", "destructive", "outline"],
        "shadcn": True,
        "keywords": ["badge", "tag", "label", "chip", "标签"],
        "default_count": 4,
    },
    {
        "name": "Progress",
        "category": "feedback",
        "variants": ["default", "indeterminate"],
        "shadcn": True,
        "keywords": ["progress", "loading", "进度条"],
        "default_count": 1,
    },
    {
        "name": "Skeleton",
        "category": "feedback",
        "variants": ["default"],
        "shadcn": True,
        "keywords": ["skeleton", "placeholder", "loading state"],
        "default_count": 1,
    },
    {
        "name": "Separator",
        "category": "display",
        "variants": ["horizontal", "vertical"],
        "shadcn": True,
        "keywords": ["separator", "divider", "分割线"],
        "default_count": 2,
    },
]


# ---------------------------------------------------------------------------
# 合并规则
# ---------------------------------------------------------------------------
# 当组件清单超过 maxComponents 时，按 (target, absorbed) 列表合并
# target 保留，absorbed 合并到 target 的扩展属性中

_MERGE_RULES: list[tuple[str, str, str]] = [
    # (absorbed_name, target_name, merge_property)
    ("IconButton", "Button", "icon_variant"),
    ("Textarea", "Input", "multiline"),
    ("Checkbox", "Switch", "binary_input"),
    ("RadioGroup", "Select", "single_choice"),
    ("Progress", "Skeleton", "loading_state"),
    ("Breadcrumb", "Navbar", "navigation_path"),
    ("Pagination", "DataTable", "page_chunks"),
    ("Separator", "Card", "internal_divider"),
    ("Drawer", "Modal", "side_overlay"),
    ("Alert", "Toast", "inline_message"),
    ("Badge", "Avatar", "label_badge"),
]


# ---------------------------------------------------------------------------
# PRD 文本提取
# ---------------------------------------------------------------------------

def _extract_text(prd: Any) -> str:
    """
    从 PRD 结构里把可能含描述的字段全部拍平成文本。
    PRD 可能是 dict 或 list，递归拼接所有字符串值。
    """
    if isinstance(prd, str):
        return prd
    if isinstance(prd, dict):
        parts: list[str] = []
        for v in prd.values():
            parts.append(_extract_text(v))
        return " ".join(parts)
    if isinstance(prd, list):
        return " ".join(_extract_text(v) for v in prd)
    return ""


def _match_score(component: dict[str, Any], text_lower: str) -> int:
    """
    计算某个组件在 PRD 文本里的命中分数。
    分数 = 匹配上的 keyword 数量
    """
    score = 0
    for kw in component["keywords"]:
        # 用单词边界匹配，避免 "tab" 误中 "table"
        pattern = r"\b" + re.escape(kw.lower()) + r"\b"
        if re.search(pattern, text_lower):
            score += 1
    return score


# ---------------------------------------------------------------------------
# 公开 API
# ---------------------------------------------------------------------------

def select_components(
    prd: dict | list | str,
    max_components: int = 20,
) -> list[dict[str, Any]]:
    """
    根据 PRD 内容挑选组件，按命中分数降序。

    Args:
        prd: 上游 PRD，可以是 dict / list / str
        max_components: 上限。超过则按 _MERGE_RULES 合并。

    Returns:
        组件清单 list，元素形如 {"name": ..., "variant": ..., "count": ...}
    """
    text = _extract_text(prd).lower()
    scored: list[tuple[int, dict[str, Any]]] = []

    for comp in _COMPONENT_LIBRARY:
        score = _match_score(comp, text)
        # 没有任何页面/UI 关键词时，仍保留基础组件（保证最小可用集合）
        if score == 0:
            # 给个极小分数，让它在平局时排在后面
            scored.append((0, comp))
        else:
            scored.append((score, comp))

    # 分数降序，分数相同按 default_count 降序（更常用的在前）
    scored.sort(key=lambda x: (x[0], x[1]["default_count"]), reverse=True)

    # 去重按 name，保留第一个
    seen: set[str] = set()
    selected: list[dict[str, Any]] = []
    for _, comp in scored:
        if comp["name"] in seen:
            continue
        seen.add(comp["name"])
        selected.append(comp)

    # 兜底：至少 1 个组件
    if not selected:
        selected.append(_COMPONENT_LIBRARY[0])

    # 超过上限则合并
    if len(selected) > max_components:
        selected = _merge_components(selected, max_components)

    # 转成输出格式
    manifest: list[dict[str, Any]] = []
    for comp in selected:
        item: dict[str, Any] = {
            "name": comp["name"],
            "variant": _pick_variant(comp["variants"]),
            "count": comp["default_count"],
        }
        # 给 DataTable / Chart 加上更丰富的元数据
        if comp["name"] == "DataTable":
            item["columns"] = 6
            item["rows"] = 20
        if comp["name"] == "Chart":
            item["chartTypes"] = comp["variants"]
        manifest.append(item)

    return manifest


def _merge_components(components: list[dict[str, Any]], max_count: int) -> list[dict[str, Any]]:
    """
    合并相似组件，直到数量 ≤ max_count。

    合并规则：
    1. 优先按 _MERGE_RULES 合并
    2. 仍超过则按 default_count 升序去掉冷门组件
    """
    by_name: dict[str, dict[str, Any]] = {c["name"]: dict(c) for c in components}
    merged_into: set[str] = set()  # 已被吸收的组件

    for absorbed_name, target_name, prop in _MERGE_RULES:
        if absorbed_name in by_name and target_name in by_name and absorbed_name not in merged_into:
            target = by_name[target_name]
            absorbed = by_name[absorbed_name]
            # 把 absorbed 的 count 累加到 target
            target["default_count"] = target["default_count"] + absorbed["default_count"]
            target.setdefault("merged_from", []).append(
                {"name": absorbed_name, "property": prop, "count": absorbed["default_count"]}
            )
            merged_into.add(absorbed_name)

    # 过滤掉被合并的
    result: list[dict[str, Any]] = []
    for c in components:
        if c["name"] not in merged_into:
            base = by_name[c["name"]]
            result.append(base)

    # 仍超限，按 default_count 降序去掉冷门组件
    if len(result) > max_count:
        result.sort(key=lambda x: x["default_count"], reverse=True)
        result = result[:max_count]

    return result


def _pick_variant(variants: list[str]) -> str:
    """返回主变体名（用于 manifest 的 variant 字段）。"""
    if not variants:
        return "default"
    return variants[0]


def list_all_components() -> list[dict[str, Any]]:
    """返回组件库的元信息（调试用）。"""
    return [dict(c) for c in _COMPONENT_LIBRARY]
