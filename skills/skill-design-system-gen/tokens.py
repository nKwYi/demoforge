"""
Design Token 模板库
====================

按 (visualStyle, colorMood) 索引的预设风格模板，覆盖 4 种主流视觉风格：
- glassmorphism（玻璃拟态）
- neomorphism（新拟态）
- flat（扁平）
- minimalist（极简）

每种风格都派生一套完整 Token：colors / typography / spacing / radii / shadows。
"""

from __future__ import annotations
from typing import Any


# ---------------------------------------------------------------------------
# 颜色色板（colorMood 索引）
# ---------------------------------------------------------------------------
# 每种 mood 提供 5 个层级：50 / 100 / 500 / 700 / 900
# 500 为主色，其余为派生色阶
_COLOR_PALETTES: dict[str, dict[str, str]] = {
    "blue": {
        "50":  "#eff6ff",
        "100": "#dbeafe",
        "500": "#3b82f6",
        "700": "#1d4ed8",
        "900": "#1e3a8a",
    },
    "green": {
        "50":  "#f0fdf4",
        "100": "#dcfce7",
        "500": "#22c55e",
        "700": "#15803d",
        "900": "#14532d",
    },
    "purple": {
        "50":  "#faf5ff",
        "100": "#ede9fe",
        "500": "#a855f7",
        "700": "#7e22ce",
        "900": "#581c87",
    },
    "red": {
        "50":  "#fef2f2",
        "100": "#fee2e2",
        "500": "#ef4444",
        "700": "#b91c1c",
        "900": "#7f1d1d",
    },
    "orange": {
        "50":  "#fff7ed",
        "100": "#ffedd5",
        "500": "#f97316",
        "700": "#c2410c",
        "900": "#7c2d12",
    },
    "neutral": {
        "50":  "#fafafa",
        "100": "#f4f4f5",
        "500": "#71717a",
        "700": "#3f3f46",
        "900": "#18181b",
    },
}

# 兜底 mood
_FALLBACK_MOOD = "blue"


def _palette(mood: str) -> dict[str, str]:
    """安全获取色板，缺失时回退到 blue。"""
    return _COLOR_PALETTES.get(mood, _COLOR_PALETTES[_FALLBACK_MOOD])


# ---------------------------------------------------------------------------
# 风格模板
# ---------------------------------------------------------------------------
# 每个模板描述一种视觉风格的 Token 集合。
# 通用字段：
#   colors: {primary, primary_hover, bg, surface, text, text_muted, border, accent}
#   typography: {fontFamily, scale, weight}
#   spacing, radii, shadows
# ---------------------------------------------------------------------------

StyleTemplate = "dict[str, Any]"  # 字符串形式别名，兼容 Python 3.8

_STYLE_TEMPLATES: dict[str, dict[str, Any]] = {
    # ----------------- glassmorphism -----------------
    "glassmorphism": {
        "fontFamily": "Inter",
        "scale": [12, 14, 16, 20, 24, 32, 48],
        "weight": {"regular": 400, "medium": 500, "bold": 700},
        "spacing": [4, 8, 12, 16, 24, 32, 48, 64],
        "radii": [8, 12, 16, 24, 32],
        "shadows": [
            "0 4px 30px rgba(0, 0, 0, 0.1)",
            "0 8px 32px rgba(0, 0, 0, 0.15)",
            "inset 0 1px 0 rgba(255, 255, 255, 0.3)",
        ],
        "bg": "#0f172a",  # 深色背景突出玻璃
        "surface_alpha": 0.15,
        "border_alpha": 0.2,
    },

    # ----------------- neomorphism -----------------
    "neomorphism": {
        "fontFamily": "Inter",
        "scale": [12, 14, 16, 18, 24, 32],
        "weight": {"regular": 400, "medium": 500, "bold": 600},
        "spacing": [4, 8, 12, 16, 20, 24, 32],
        "radii": [8, 12, 16, 20],
        "shadows": [
            "8px 8px 16px rgba(0, 0, 0, 0.12)",
            "-8px -8px 16px rgba(255, 255, 255, 0.9)",
            "4px 4px 8px rgba(0, 0, 0, 0.08)",
        ],
        "bg": "#e0e5ec",  # 经典新拟态灰
        "surface_alpha": 1.0,
        "border_alpha": 0.0,
    },

    # ----------------- flat -----------------
    "flat": {
        "fontFamily": "Inter",
        "scale": [12, 14, 16, 20, 24, 32, 48],
        "weight": {"regular": 400, "medium": 500, "bold": 700},
        "spacing": [4, 8, 12, 16, 24, 32, 48],
        "radii": [4, 6, 8, 12],
        "shadows": [
            "0 1px 2px rgba(0, 0, 0, 0.05)",
        ],
        "bg": "#ffffff",
        "surface_alpha": 1.0,
        "border_alpha": 1.0,
    },

    # ----------------- minimalist -----------------
    "minimalist": {
        "fontFamily": "Inter",
        "scale": [12, 14, 16, 20, 24],  # 字号克制
        "weight": {"regular": 400, "medium": 500, "bold": 500},  # 不用粗体强调
        "spacing": [4, 8, 16, 24, 32, 48, 64, 96],  # 大量留白
        "radii": [0, 2, 4],  # 圆角极小
        "shadows": [],  # 几乎无阴影
        "bg": "#ffffff",
        "surface_alpha": 1.0,
        "border_alpha": 1.0,
    },
}

_FALLBACK_STYLE = "flat"


def _style(name: str) -> dict[str, Any]:
    """安全获取风格模板，缺失时回退到 flat。"""
    return _STYLE_TEMPLATES.get(name, _STYLE_TEMPLATES[_FALLBACK_STYLE])


# ---------------------------------------------------------------------------
# 公开 API
# ---------------------------------------------------------------------------

def list_styles() -> list[str]:
    """返回所有支持的 visualStyle 名称。"""
    return list(_STYLE_TEMPLATES.keys())


def list_color_moods() -> list[str]:
    """返回所有支持的 colorMood 名称。"""
    return list(_COLOR_PALETTES.keys())


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    """将 #RRGGBB 转成 rgba(R, G, B, A)。"""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return f"rgba(0, 0, 0, {alpha})"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def build_tokens(visual_style: str, color_mood: str) -> dict[str, Any]:
    """
    根据 visualStyle + colorMood 合成完整 Design Token。

    Args:
        visual_style: 风格模板名（glassmorphism / neomorphism / flat / minimalist）
        color_mood: 色板名（blue / green / purple / red / orange / neutral）

    Returns:
        dict，包含 colors / typography / spacing / radii / shadows
    """
    style = _style(visual_style)
    palette = _palette(color_mood)

    surface_color = palette["50"]
    if visual_style == "glassmorphism":
        # 玻璃效果在深色背景上更明显，surface 用半透明白
        surface_color = "#ffffff"
    elif visual_style == "neomorphism":
        # 新拟态的 surface 跟背景同色
        surface_color = style["bg"]
    elif visual_style == "minimalist":
        surface_color = "#ffffff"
    # flat 默认就用 50

    text_color = "#ffffff" if visual_style == "glassmorphism" else palette["900"]
    text_muted = hex_to_rgba(text_color, 0.6) if visual_style == "glassmorphism" else palette["700"]
    border_color = (
        hex_to_rgba("#ffffff", style["border_alpha"])
        if visual_style == "glassmorphism"
        else palette["100"]
    )

    colors: dict[str, str] = {
        "primary": palette["500"],
        "primary_hover": palette["700"],
        "primary_50": palette["50"],
        "primary_100": palette["100"],
        "primary_900": palette["900"],
        "bg": style["bg"],
        "surface": surface_color,
        "surface_translucent": hex_to_rgba(surface_color, style["surface_alpha"]),
        "text": text_color,
        "text_muted": text_muted,
        "border": border_color,
        "accent": palette["500"],
        "danger": "#ef4444",
        "success": "#22c55e",
        "warning": "#f59e0b",
    }

    return {
        "colors": colors,
        "typography": {
            "fontFamily": style["fontFamily"],
            "scale": style["scale"],
            "weight": style["weight"],
        },
        "spacing": style["spacing"],
        "radii": style["radii"],
        "shadows": style["shadows"],
    }


def get_template_info(visual_style: str) -> dict[str, Any]:
    """获取某个风格的元信息（调试 / README 用）。"""
    return dict(_style(visual_style))
