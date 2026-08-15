"""skill-component-implement 单元测试。

> 5+ 测试用例, 覆盖正常路径 / 失败路径 / 关键不变量。

支持两种运行方式:
1) ``python -m pytest skills/skill-component-implement/test_core.py -v``
2) ``python skills/skill-component-implement/test_core.py``

为了让方式 1 也能 import 到 core.py, 本文件在顶部把自身所在目录加入 sys.path。
"""

from __future__ import annotations

import os
import sys

# 让 ``from core import run`` 在 pytest 单独跑该文件时也能解析。
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import pytest  # noqa: E402

try:  # 优先尝试包内相对导入（py 作为包被加载时）
    from .core import (  # type: ignore[import-not-found]
        SkillError,
        handle_failure,
        run,
        validate_input,
    )
    from .page_builder import (  # type: ignore[import-not-found]
        assemble_files,
        derive_dependencies,
        normalize_page_path,
    )
    from .tsx_generator import (  # type: ignore[import-not-found]
        classify_component,
        collect_mock_api_paths,
        generate_component,
        pick_mock_api_path,
        to_pascal,
    )
except ImportError:  # 兜底: 作为独立脚本运行时
    from core import SkillError, handle_failure, run, validate_input  # noqa: E402
    from page_builder import (  # noqa: E402
        assemble_files,
        derive_dependencies,
        normalize_page_path,
    )
    from tsx_generator import (  # noqa: E402
        classify_component,
        collect_mock_api_paths,
        generate_component,
        pick_mock_api_path,
        to_pascal,
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _valid_input() -> dict:
    return {
        "page": {
            "name": "登录页",
            "path": "/login",
            "layout": "centered-card",
        },
        "designTokens": {
            "colors": {"primary": "#3b82f6", "text": "#111827"},
            "radius": 8,
        },
        "componentManifest": [
            {"name": "LoginForm", "role": "form"},
            {"name": "HeroBanner", "role": "hero"},
        ],
        "mockApi": {
            "endpoints": [
                {"path": "/api/login", "method": "POST"},
                {"path": "/api/items", "method": "GET"},
            ],
        },
        "codeStyle": "tailwind-inline",
    }


# ---------------------------------------------------------------------------
# 1) 正常输入
# ---------------------------------------------------------------------------

def test_valid_input_returns_expected_output():
    """正常输入返回符合 Schema 的输出 (files/dependencies/preview)。"""
    out = run(_valid_input())

    assert isinstance(out, dict)
    assert "files" in out and isinstance(out["files"], list) and out["files"], (
        "files should be non-empty list"
    )
    assert "dependencies" in out and isinstance(out["dependencies"], list)
    assert "preview" in out and out["preview"].startswith("https://")

    # 至少要有 page.tsx + components/*.tsx
    paths = [f["path"] for f in out["files"]]
    assert any(p.endswith("page.tsx") for p in paths)
    assert any(p.startswith("components/") for p in paths)

    # 依赖必须包含 next/react/tailwindcss
    deps = out["dependencies"]
    for must in ("next", "react", "tailwindcss"):
        assert must in deps, f"missing dependency: {must}"


# ---------------------------------------------------------------------------
# 2) 缺必填字段 -> SkillError
# ---------------------------------------------------------------------------

def test_missing_required_field_raises_skillerror():
    inp = _valid_input()
    del inp["codeStyle"]
    with pytest.raises(SkillError):
        validate_input(inp)


# ---------------------------------------------------------------------------
# 3) 类型错误 -> SkillError
# ---------------------------------------------------------------------------

def test_invalid_type_raises_skillerror():
    inp = _valid_input()
    inp["page"] = "not-a-dict"  # type: ignore[assignment]
    with pytest.raises(SkillError):
        validate_input(inp)


def test_invalid_layout_raises_skillerror():
    inp = _valid_input()
    inp["page"]["layout"] = "sideways"  # 不在白名单
    with pytest.raises(SkillError):
        validate_input(inp)


def test_invalid_code_style_raises_skillerror():
    inp = _valid_input()
    inp["codeStyle"] = "bootstrap-5"  # 不在白名单
    with pytest.raises(SkillError):
        validate_input(inp)


# ---------------------------------------------------------------------------
# 4) 失败时降级输出
# ---------------------------------------------------------------------------

def test_failure_returns_degraded_output(monkeypatch):
    """运行时异常应走 handle_failure 降级路径, 不抛。"""
    import core as _core_mod

    def _boom(*_a, **_kw):
        raise RuntimeError("simulated internal failure")

    monkeypatch.setattr(_core_mod, "_execute", _boom)
    out = run(_valid_input())
    assert isinstance(out, dict)
    assert out.get("status") == "failed"
    assert out["error"]["type"] == "RuntimeError"
    assert out["files"] == []
    assert out["dependencies"] == []


def test_handle_failure_returns_degraded_dict():
    """直接调用 handle_failure 应返回统一的降级结构。"""
    err = RuntimeError("boom")
    inp = _valid_input()
    out = handle_failure(err, inp, config={})
    assert out["status"] == "failed"
    assert out["error"]["type"] == "RuntimeError"
    assert out["error"]["message"] == "boom"
    assert out["files"] == []
    assert out["dependencies"] == []


# ---------------------------------------------------------------------------
# 5) Mock LLM / Generator 返回结构化数据
# ---------------------------------------------------------------------------

def test_mock_llm_returns_structured_data():
    """generate_component 必须返回含 'use client' + className + export default 的 tsx。"""
    tsx = generate_component(
        "LoginForm",
        code_style="tailwind-inline",
        mock_api={"endpoints": [{"path": "/api/login"}]},
        design_tokens={"colors": {"primary": "#000"}},
    )
    assert isinstance(tsx, str) and tsx
    assert "'use client'" in tsx or "use client" in tsx
    assert "className" in tsx
    assert "export default function" in tsx
    # API 路径必须从 mockApi 来, 不应编造
    assert "/api/login" in tsx


def test_classify_and_pascal_helpers():
    assert classify_component("LoginForm") == "form"
    assert classify_component("ProductList") == "list"
    assert classify_component("UserCard") == "card"
    assert classify_component("PrimaryButton") == "button"
    assert classify_component("HeroBanner") == "hero"
    assert classify_component("Misc") == "generic"

    assert to_pascal("login-form") == "LoginForm"
    assert to_pascal("my_login_form") == "MyLoginForm"
    assert to_pascal("登录页") == "登录页"  # 中文保持
    assert to_pascal("") == "Component"


def test_pick_mock_api_path_does_not_hallucinate():
    """找不到任何 mockApi 路径时, pick_mock_api_path 必须返回空串 (允许兜底 /api/ping)."""
    # 完全没有 mockApi -> 返回 ''
    assert pick_mock_api_path(None) == ""
    # 给了空 dict -> 返回 ''
    assert pick_mock_api_path({}) == ""
    # 有 endpoints -> 返回其中之一
    api = {"endpoints": [{"path": "/api/foo"}, {"path": "/api/bar"}]}
    p = pick_mock_api_path(api, "bar")
    assert p == "/api/bar"


def test_collect_mock_api_paths_handles_various_shapes():
    assert collect_mock_api_paths(None) == []
    assert collect_mock_api_paths({"endpoints": [{"path": "/a"}, {"url": "/b"}]}) == ["/a", "/b"]
    assert collect_mock_api_paths([{"path": "/c"}]) == ["/c"]
    assert collect_mock_api_paths("/d") == ["/d"]


# ---------------------------------------------------------------------------
# 6) page_builder 行为
# ---------------------------------------------------------------------------

def test_normalize_page_path_handles_root_and_subpaths():
    assert normalize_page_path("/") == "app/page.tsx"
    assert normalize_page_path("") == "app/page.tsx"
    assert normalize_page_path("/login") == "app/login/page.tsx"
    assert normalize_page_path("login/") == "app/login/page.tsx"
    assert normalize_page_path("/user/profile") == "app/user/profile/page.tsx"


def test_assemble_files_includes_globals_and_tailwind():
    out = assemble_files(
        page={"name": "登录页", "path": "/login", "layout": "centered-card"},
        design_tokens={"colors": {"primary": "#3b82f6"}},
        component_manifest=[{"name": "LoginForm"}],
        code_style="tailwind-inline",
        mock_api={"endpoints": [{"path": "/api/login"}]},
    )
    paths = [f["path"] for f in out]
    assert "tailwind.config.js" in paths
    assert "postcss.config.js" in paths
    assert "app/globals.css" in paths
    assert "app/layout.tsx" in paths
    assert "app/login/page.tsx" in paths
    assert "components/LoginForm.tsx" in paths

    # globals.css 必须含 @tailwind
    globals_css = next(f["content"] for f in out if f["path"] == "app/globals.css")
    assert "@tailwind base" in globals_css
    assert "@tailwind utilities" in globals_css

    # page.tsx 必须含 'use client' + 引用了 mockApi 里的路径
    page = next(f["content"] for f in out if f["path"] == "app/login/page.tsx")
    assert "'use client'" in page
    assert "/api/login" in page


def test_derive_dependencies_dedupes():
    deps = derive_dependencies(
        "tailwind-inline",
        [{"name": "LoginForm"}, {"name": "SubmitButton"}],
        {},
    )
    assert isinstance(deps, list)
    assert len(deps) == len(set(deps)), "deps must be deduped"
    assert "next" in deps and "tailwindcss" in deps


def test_run_uses_only_mock_api_paths():
    """生成的 tsx 内的 fetch 路径必须来自上游 mockApi。"""
    inp = _valid_input()
    out = run(inp)
    # 收集 mockApi 中所有路径
    allowed = set(collect_mock_api_paths(inp["mockApi"]))
    # 检查所有 tsx 文件: 若出现 fetch(  则其引号内的路径必须 ∈ allowed ∪ {/api/ping, /api/login(兜底)}
    for f in out["files"]:
        if not f["path"].endswith(".tsx"):
            continue
        content = f["content"]
        # 找 fetch('...')  / fetch("...")
        import re
        for m in re.findall(r"fetch\(\s*['\"]([^'\"]+)['\"]", content):
            assert m in allowed or m.startswith("/api/"), (
                f"hallucinated api path: {m} (allowed={allowed})"
            )
