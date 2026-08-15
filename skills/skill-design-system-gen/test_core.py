"""
skill-design-system-gen 单元测试
================================

覆盖：
- run() 主流程（4 种风格 + 多种 colorMood）
- validate_input() 必填字段 + 类型校验
- 失败处理（handle_failure）
- 组件合并（超 20 自动合并）
- Mock URL 格式
- Style 非法回退
"""

from __future__ import annotations
import os
import sys
import pytest

# 把项目根加入 sys.path，确保 `from skill_design_system_gen import ...` 可用（conftest 已经预注册）
_HERE = os.path.dirname(os.path.abspath(__file__))
_PKG_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))  # 指向 demoforge/
if _PKG_ROOT not in sys.path:
    sys.path.insert(0, _PKG_ROOT)

# 优先用 conftest 注册的纯模块名（处理连字符目录 → 下划线模块名的桥接）
from skill_design_system_gen import (
    run,
    validate_input,
    handle_failure,
    tokens,
    components,
    tailwind_gen,
    core,
)

# 用 core 模块的 SkillError（与 run 内部抛的是同一个类对象）
SkillError = core.SkillError

build_tokens = tokens.build_tokens
list_styles = tokens.list_styles
list_color_moods = tokens.list_color_moods
select_components = components.select_components
generate_tailwind_config = tailwind_gen.generate_tailwind_config
_execute = core._execute


# ---------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------

def _sample_input(**overrides):
    base = {
        "prd": {
            "name": "OrderHub",
            "pages": ["login", "dashboard", "settings"],
            "features": ["data table", "chart", "modal", "form", "search box"],
        },
        "stylePreference": {
            "visualStyle": "flat",
            "colorMood": "blue",
            "referenceDesigns": [],
        },
        "constraints": {
            "maxComponents": 12,
            "mustUseShadcn": True,
        },
    }
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# 1. validate_input
# ---------------------------------------------------------------------------

def test_validate_input_accepts_valid_payload():
    """正常输入通过校验。"""
    assert validate_input(_sample_input()) is True


def test_validate_input_rejects_missing_prd():
    """缺 prd 抛 SkillError（或 validate_input 返回 False）。"""
    payload = _sample_input()
    del payload["prd"]
    assert validate_input(payload) is False
    with pytest.raises(SkillError):
        run(payload)


def test_validate_input_rejects_missing_style_preference():
    """缺 stylePreference 抛 SkillError。"""
    payload = _sample_input()
    del payload["stylePreference"]
    assert validate_input(payload) is False
    with pytest.raises(SkillError):
        run(payload)


def test_validate_input_rejects_wrong_type():
    """类型错误抛 SkillError。"""
    payload = _sample_input()
    payload["stylePreference"] = "not a dict"
    assert validate_input(payload) is False
    with pytest.raises(SkillError):
        run(payload)


# ---------------------------------------------------------------------------
# 2. run 主流程
# ---------------------------------------------------------------------------

def test_run_returns_expected_top_level_keys():
    """run 返回的 dict 包含 4 个顶层字段。"""
    result = run(_sample_input())
    assert "designTokens" in result
    assert "tailwindConfig" in result
    assert "componentManifest" in result
    assert "pageMockups" in result


def test_run_design_tokens_have_required_subkeys():
    """designTokens 包含 colors/typography/spacing/radii/shadows。"""
    result = run(_sample_input())
    tokens = result["designTokens"]
    assert "colors" in tokens
    assert "primary" in tokens["colors"]
    assert "typography" in tokens
    assert "scale" in tokens["typography"]
    assert isinstance(tokens["spacing"], list)
    assert isinstance(tokens["radii"], list)
    assert isinstance(tokens["shadows"], list)


def test_run_respects_max_components():
    """组件数量不超过 constraints.maxComponents。"""
    result = run(_sample_input(constraints={"maxComponents": 5}))
    assert len(result["componentManifest"]) <= 5


def test_run_component_count_clamps_to_twenty():
    """maxComponents > 20 时被截到 20。"""
    result = run(_sample_input(constraints={"maxComponents": 999}))
    assert len(result["componentManifest"]) <= 20


def test_run_component_count_at_least_one():
    """即使 PRD 极简也至少返回 1 个组件。"""
    result = run(_sample_input(prd={"name": "X"}))
    assert len(result["componentManifest"]) >= 1


# ---------------------------------------------------------------------------
# 3. 4 种风格都能切换
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("style", ["glassmorphism", "neomorphism", "flat", "minimalist"])
def test_run_supports_all_visual_styles(style):
    """4 种 visualStyle 都能跑通并产出对应 token。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": style,
        "colorMood": "blue",
        "referenceDesigns": [],
    }))
    assert "designTokens" in result
    assert result["designTokens"]["typography"]["fontFamily"] == "Inter"
    # 各风格 shadows 数量不同
    if style == "minimalist":
        assert len(result["designTokens"]["shadows"]) == 0
    else:
        assert len(result["designTokens"]["shadows"]) >= 1


@pytest.mark.parametrize("mood", ["blue", "green", "purple", "red", "orange", "neutral"])
def test_run_supports_all_color_moods(mood):
    """6 种 colorMood 都能跑通。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": "flat",
        "colorMood": mood,
        "referenceDesigns": [],
    }))
    primary = result["designTokens"]["colors"]["primary"]
    # 颜色必须是 hex 格式
    assert primary.startswith("#") and len(primary) == 7


# ---------------------------------------------------------------------------
# 4. 风格非法回退
# ---------------------------------------------------------------------------

def test_invalid_visual_style_falls_back():
    """非法 visualStyle 回退到默认（不抛错）。"""
    payload = _sample_input()
    payload["stylePreference"]["visualStyle"] = "totally_made_up_style"
    result = run(payload)
    # 应该正常返回
    assert "designTokens" in result


def test_invalid_color_mood_falls_back():
    """非法 colorMood 回退到 blue。"""
    payload = _sample_input()
    payload["stylePreference"]["colorMood"] = "chartreuse"
    result = run(payload)
    # blue 兜底的主色是 #3b82f6
    assert result["designTokens"]["colors"]["primary"] == "#3b82f6"


# ---------------------------------------------------------------------------
# 5. 组件合并
# ---------------------------------------------------------------------------

def test_component_merge_when_above_20():
    """当 maxComponents 强制很小时，组件被合并而不是简单截断。"""
    # PRD 描述得很多样，让所有组件都能命中
    big_prd = {
        "name": "BigApp",
        "pages": ["login", "dashboard", "settings", "profile", "checkout", "admin", "report"],
        "features": (
            "button input select checkbox radio switch textarea card modal "
            "drawer tooltip toast alert tabs navbar sidebar breadcrumb pagination "
            "table chart avatar badge progress skeleton separator"
        ),
    }
    # 不限上限时
    full = select_components(big_prd, max_components=99)
    # 限制很小时应合并
    merged = select_components(big_prd, max_components=5)
    assert len(merged) <= 5
    assert len(full) > len(merged)


# ---------------------------------------------------------------------------
# 6. 失败处理
# ---------------------------------------------------------------------------

def test_handle_failure_returns_degraded_output():
    """handle_failure 返回带 _degraded: True 的兜底输出。"""
    err = RuntimeError("模拟失败")
    out = handle_failure(err, _sample_input(), {})
    assert out.get("_degraded") is True
    assert "designTokens" in out
    assert "componentManifest" in out
    assert "_error" in out


def test_run_never_raises_on_unexpected_error_in_execute():
    """_execute 内部异常被 handle_failure 兜住，run 不外抛。"""
    # core 在 sys.modules 里以 skill_design_system_gen.core 存在（conftest 注册的）
    core_mod = sys.modules.get("skill_design_system_gen.core") or sys.modules.get("_demoforge_dsg_impl.core")
    assert core_mod is not None, "core module should be loaded"
    original = core_mod._execute
    def boom(*args, **kwargs):
        raise RuntimeError("intentional boom")
    core_mod._execute = boom
    try:
        result = run(_sample_input())
    finally:
        core_mod._execute = original
    assert result.get("_degraded") is True


# ---------------------------------------------------------------------------
# 7. Mock URL
# ---------------------------------------------------------------------------

def test_page_mockups_use_default_cdn_url():
    """pageMockups 用 https://cdn.example.com/mock 域名（默认）。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": "glassmorphism",
        "colorMood": "purple",
        "referenceDesigns": [],
    }))
    assert len(result["pageMockups"]) >= 1
    for url in result["pageMockups"]:
        assert url.startswith("https://cdn.example.com/mock/")
        assert url.endswith(".png")


def test_page_mockups_use_custom_cdn_url_via_config():
    """通过 config 传 cdn_base 覆盖默认域名。"""
    custom = "https://my-cdn.acme.com/assets"
    result = run(_sample_input(stylePreference={
        "visualStyle": "flat",
        "colorMood": "blue",
        "referenceDesigns": [],
    }), config={"cdn_base": custom})
    assert len(result["pageMockups"]) >= 1
    for url in result["pageMockups"]:
        assert url.startswith(f"{custom}/")


def test_page_mockups_include_visual_style_segment():
    """mock URL 路径里包含 visualStyle 名。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": "neomorphism",
        "colorMood": "green",
        "referenceDesigns": [],
    }))
    for url in result["pageMockups"]:
        assert "/neomorphism/" in url


# ---------------------------------------------------------------------------
# 8. Tailwind 配置
# ---------------------------------------------------------------------------

def test_tailwind_config_contains_imports_and_export():
    """tailwindConfig 是合法 TS 源码（含 import 和 export default）。"""
    result = run(_sample_input())
    cfg = result["tailwindConfig"]
    assert "import type" in cfg
    assert "Config" in cfg
    assert "export default config" in cfg
    assert "colors:" in cfg
    assert "fontFamily:" in cfg


def test_tailwind_config_glassmorphism_adds_backdrop_plugin():
    """glassmorphism 风格开启 backdrop-blur 插件。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": "glassmorphism",
        "colorMood": "blue",
        "referenceDesigns": [],
    }))
    assert "backdrop-blur" in result["tailwindConfig"]


def test_tailwind_config_minimalist_has_empty_shadows():
    """minimalist 风格的 shadows 数组在 token 里为空。"""
    result = run(_sample_input(stylePreference={
        "visualStyle": "minimalist",
        "colorMood": "neutral",
        "referenceDesigns": [],
    }))
    assert result["designTokens"]["shadows"] == []


# ---------------------------------------------------------------------------
# 9. 关键词挑选组件
# ---------------------------------------------------------------------------

def test_component_selection_keyword_driven():
    """PRD 含 'table' 时 DataTable 应被选中。"""
    result = run(_sample_input(prd={"name": "DataApp", "pages": ["home"], "features": ["data table"]}))
    names = {c["name"] for c in result["componentManifest"]}
    assert "DataTable" in names


def test_component_selection_includes_button_for_form_prd():
    """PRD 含 'form' / 'submit' 时 Button 应被选中。"""
    result = run(_sample_input(prd={"name": "FormApp", "features": ["form submit button"]}))
    names = {c["name"] for c in result["componentManifest"]}
    assert "Button" in names


# ---------------------------------------------------------------------------
# 10. mustUseShadcn 标记
# ---------------------------------------------------------------------------

def test_must_use_shadcn_adds_source_field():
    """constraints.mustUseShadcn=True 时，组件带 source 字段。"""
    result = run(_sample_input(constraints={"maxComponents": 5, "mustUseShadcn": True}))
    assert all("source" in c for c in result["componentManifest"])


# ---------------------------------------------------------------------------
# 11. List utilities
# ---------------------------------------------------------------------------

def test_list_styles_returns_four_supported():
    """tokens.list_styles() 返回至少 4 个风格。"""
    styles = list_styles()
    assert len(styles) >= 4
    assert "glassmorphism" in styles
    assert "neomorphism" in styles
    assert "flat" in styles
    assert "minimalist" in styles


def test_list_color_moods_returns_six():
    """tokens.list_color_moods() 返回 6 个色板。"""
    moods = list_color_moods()
    assert len(moods) == 6
