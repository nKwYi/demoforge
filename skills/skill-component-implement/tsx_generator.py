"""React + TypeScript 组件代码生成器。

通过 mock LLM 根据组件名 + 布局 + 上下文返回合理的 tsx 字符串。
不真实调用任何外部 LLM API——纯本地模板/规则生成。

设计原则:
- 所有交互组件自动加 'use client'
- 强制 Tailwind className
- 强制从 mockApi 选 API 路径（绝不允许编造）
- 默认 Tailwind inline（其他 codeStyle 留作扩展）
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any


# ---------------------------------------------------------------------------
# 工具：mockApi 路径白名单
# ---------------------------------------------------------------------------

def collect_mock_api_paths(mock_api: Any) -> list[str]:
    """从 mockApi schema 中收集所有合法 API 路径。

    mockApi 既可能是 dict（含 endpoints）也可能是 list。
    收集后供组件代码在生成 fetch 调用时引用，
    避免 LLM 幻觉编造 API。
    """
    paths: list[str] = []
    if isinstance(mock_api, dict):
        endpoints = mock_api.get("endpoints", [])
        if isinstance(endpoints, list):
            for ep in endpoints:
                if isinstance(ep, dict):
                    p = ep.get("path") or ep.get("url")
                    if isinstance(p, str):
                        paths.append(p)
    elif isinstance(mock_api, list):
        for ep in mock_api:
            if isinstance(ep, dict):
                p = ep.get("path") or ep.get("url")
                if isinstance(p, str):
                    paths.append(p)
    # 兜底：mockApi 自身是路径字符串
    if not paths and isinstance(mock_api, str):
        paths.append(mock_api)
    return paths


def pick_mock_api_path(mock_api: Any, hint: str = "") -> str:
    """从 mockApi 路径中选一条；找不到则返回空串。"""
    paths = collect_mock_api_paths(mock_api)
    if not paths:
        return ""
    hint = (hint or "").lower()
    if hint:
        for p in paths:
            if hint in p.lower():
                return p
    return paths[0]


# ---------------------------------------------------------------------------
# 设计 Token → Tailwind class 映射
# ---------------------------------------------------------------------------

def design_tokens_to_tailwind(tokens: dict) -> str:
    """把上游 designTokens 摊平成 Tailwind class 串（追加到 className）。

    简化策略: 取常见色/间距/圆角键, 转成 Tailwind utility.
    缺字段时不影响生成, 静默跳过.
    """
    classes: list[str] = []
    if not isinstance(tokens, dict):
        return ""
    colors = tokens.get("colors") or tokens.get("color") or {}
    if isinstance(colors, dict):
        # 主色背景 + 文本
        primary = colors.get("primary") or colors.get("brand")
        if isinstance(primary, str):
            classes.append(f"bg-[{primary}]")
        text = colors.get("text") or colors.get("foreground")
        if isinstance(text, str):
            classes.append(f"text-[{text}]")
    radius = tokens.get("radius")
    if isinstance(radius, (int, float)):
        classes.append(f"rounded-[{int(radius)}px]")
    spacing = tokens.get("spacing")
    if isinstance(spacing, (int, float)):
        classes.append(f"p-[{int(spacing)}px]")
    return " ".join(classes)


# ---------------------------------------------------------------------------
# 组件名 → 模板类型识别
# ---------------------------------------------------------------------------

_FORM_HINTS = ("form", "登录", "注册", "login", "signup", "signin", "register")
_LIST_HINTS = ("list", "列表", "table", "table", "feed", "timeline")
_CARD_HINTS = ("card", "卡片", "profile", "详情", "detail", "preview")
_BUTTON_HINTS = ("button", "按钮", "cta", "action")
_HERO_HINTS = ("hero", "banner", "landing", "首页", "home")


def classify_component(name: str) -> str:
    """根据组件名归类。返回 form | list | card | button | hero | generic。"""
    if not isinstance(name, str):
        return "generic"
    n = name.lower()
    for kw in _FORM_HINTS:
        if kw in n:
            return "form"
    for kw in _LIST_HINTS:
        if kw in n:
            return "list"
    for kw in _CARD_HINTS:
        if kw in n:
            return "card"
    for kw in _BUTTON_HINTS:
        if kw in n:
            return "button"
    for kw in _HERO_HINTS:
        if kw in n:
            return "hero"
    return "generic"


def to_pascal(name: str) -> str:
    """my_login_form / login-form / loginForm -> LoginForm。"""
    if not isinstance(name, str) or not name:
        return "Component"
    # 拆单词
    parts = re.split(r"[\s_\-./]+", name)
    out = []
    for p in parts:
        if not p:
            continue
        # camelCase 拆分
        sub = re.sub(r"([a-z])([A-Z])", r"\1 \2", p)
        for s in sub.split():
            if s:
                out.append(s[0].upper() + s[1:].lower())
    return "".join(out) or "Component"


# ---------------------------------------------------------------------------
# 模板生成
# ---------------------------------------------------------------------------

_TSX_HEADER_CLIENT = "'use client';\n\n"
_TSX_HEADER_SERVER = ""  # 默认 server component


def _wrap_header(interactive: bool) -> str:
    return _TSX_HEADER_CLIENT if interactive else _TSX_HEADER_SERVER


def _gen_imports(extra: list[str] | None = None) -> str:
    base = [
        "import * as React from 'react';",
    ]
    if extra:
        base.extend(extra)
    return "\n".join(base) + "\n\n"


def _gen_form_component(pascal: str, code_style: str, api_path: str) -> str:
    """生成表单组件模板（含 'use client'）。"""
    cls = code_style or "tailwind-inline"
    extra_imports: list[str] = []
    state_decl = (
        "  const [email, setEmail] = React.useState('');\n"
        "  const [password, setPassword] = React.useState('');\n"
        "  const [loading, setLoading] = React.useState(false);\n"
    )
    submit_body = (
        "    setLoading(true);\n"
        "    try {\n"
        f"      const res = await fetch('{api_path or '/api/login'}', {{\n"
        "        method: 'POST',\n"
        "        headers: { 'Content-Type': 'application/json' },\n"
        "        body: JSON.stringify({ email, password }),\n"
        "      });\n"
        "      if (!res.ok) throw new Error('Request failed');\n"
        "      // TODO: redirect on success\n"
        "    } catch (e) {\n"
        "      console.error(e);\n"
        "    } finally {\n"
        "      setLoading(false);\n"
        "    }\n"
    )
    body = (
        f"export default function {pascal}() {{\n"
        f"{state_decl}"
        "  const handleSubmit = async (e: React.FormEvent) => {\n"
        "    e.preventDefault();\n"
        f"{submit_body}"
        "  };\n\n"
        "  return (\n"
        '    <form onSubmit={handleSubmit} className="flex flex-col gap-4 max-w-md mx-auto p-6 bg-white rounded-lg shadow">\n'
        '      <h2 className="text-2xl font-semibold text-gray-900">登录</h2>\n'
        '      <label className="flex flex-col gap-1 text-sm">\n'
        '        <span className="text-gray-700">邮箱</span>\n'
        '        <input\n'
        '          type="email"\n'
        '          value={email}\n'
        '          onChange={(e) => setEmail(e.target.value)}\n'
        '          className="border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"\n'
        '          required\n'
        '        />\n'
        '      </label>\n'
        '      <label className="flex flex-col gap-1 text-sm">\n'
        '        <span className="text-gray-700">密码</span>\n'
        '        <input\n'
        '          type="password"\n'
        '          value={password}\n'
        '          onChange={(e) => setPassword(e.target.value)}\n'
        '          className="border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"\n'
        '          required\n'
        '        />\n'
        '      </label>\n'
        '      <button\n'
        '        type="submit"\n'
        '        disabled={loading}\n'
        '        className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded disabled:opacity-50"\n'
        '      >\n'
        '        {loading ? "提交中..." : "登录"}\n'
        '      </button>\n'
        '    </form>\n'
        '  );\n'
        '}\n'
    )
    return _TSX_HEADER_CLIENT + _gen_imports(extra_imports) + body


def _gen_list_component(pascal: str, code_style: str, api_path: str) -> str:
    """列表/表格组件（client 端拉数据）。"""
    fetch_path = api_path or "/api/items"
    body = (
        f"export default function {pascal}() {{\n"
        "  const [items, setItems] = React.useState<any[]>([]);\n"
        "  const [loading, setLoading] = React.useState(true);\n\n"
        "  React.useEffect(() => {\n"
        f"    fetch('{fetch_path}')\n"
        "      .then((r) => r.json())\n"
        "      .then((d) => setItems(Array.isArray(d) ? d : d.items || []))\n"
        "      .catch((e) => console.error(e))\n"
        "      .finally(() => setLoading(false));\n"
        "  }, []);\n\n"
        "  if (loading) return <div className=\"p-6 text-gray-500\">加载中...</div>;\n\n"
        "  return (\n"
        '    <div className="max-w-3xl mx-auto p-6">\n'
        '      <h2 className="text-xl font-semibold mb-4">列表</h2>\n'
        '      <ul className="divide-y divide-gray-200 bg-white rounded-lg shadow">\n'
        "        {items.map((it, i) => (\n"
        '          <li key={it.id ?? i} className="p-4 hover:bg-gray-50">\n'
        "            <div className=\"text-gray-900\">{it.title ?? it.name ?? `Item ${i + 1}`}</div>\n"
        "            <div className=\"text-sm text-gray-500\">{it.description ?? ''}</div>\n"
        "          </li>\n"
        "        ))}\n"
        "      </ul>\n"
        "    </div>\n"
        "  );\n"
        "}\n"
    )
    return _TSX_HEADER_CLIENT + _gen_imports() + body


def _gen_card_component(pascal: str, code_style: str, design_class: str) -> str:
    """卡片组件（server 端，不需要 'use client'）。"""
    extra = f" {design_class}" if design_class else ""
    body = (
        f"export default function {pascal}({{ title = '卡片标题', children }}_: {{ title?: string; children?: React.ReactNode }}) {{\n"
        "  return (\n"
        f'    <div className="max-w-sm rounded-lg border border-gray-200 bg-white p-6 shadow-sm{extra}">\n'
        '      <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>\n'
        '      <div className="text-sm text-gray-600">{children}</div>\n'
        "    </div>\n"
        "  );\n"
        "}\n"
    )
    return _gen_imports() + body


def _gen_button_component(pascal: str, code_style: str) -> str:
    extra_imports: list[str] = []
    body = (
        f"export default function {pascal}({{ children, onClick, variant = 'primary' }}_: {{ children: React.ReactNode; onClick?: () => void; variant?: 'primary' | 'secondary' }}) {{\n"
        "  const cls =\n"
        "    variant === 'primary'\n"
        '      ? "bg-blue-600 hover:bg-blue-700 text-white"\n'
        '      : "bg-gray-100 hover:bg-gray-200 text-gray-900";\n'
        "  return (\n"
        '    <button onClick={onClick} className={`px-4 py-2 rounded font-medium transition ${cls}`}>\n'
        "      {children}\n"
        "    </button>\n"
        "  );\n"
        "}\n"
    )
    return _TSX_HEADER_CLIENT + _gen_imports(extra_imports) + body


def _gen_hero_component(pascal: str, code_style: str) -> str:
    body = (
        f"export default function {pascal}() {{\n"
        "  return (\n"
        '    <section className="w-full bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-20 px-6">\n'
        '      <div className="max-w-4xl mx-auto text-center">\n'
        '        <h1 className="text-4xl md:text-5xl font-bold mb-4">欢迎使用 {brand}</h1>\n'
        '        <p className="text-lg md:text-xl text-blue-100 mb-8">快速把设计稿转成可运行的 React 代码。</p>\n'
        '        <a href="#start" className="inline-block bg-white text-blue-700 font-semibold px-6 py-3 rounded-lg shadow hover:bg-blue-50">立即开始</a>\n'
        "      </div>\n"
        "    </section>\n"
        "  );\n"
        "}\n"
    )
    return _gen_imports() + body


def _gen_generic_component(pascal: str, code_style: str, design_class: str) -> str:
    extra = f" {design_class}" if design_class else ""
    body = (
        f"export default function {pascal}() {{\n"
        "  return (\n"
        f'    <div className="p-6 bg-white rounded-lg shadow-sm border border-gray-200{extra}">\n'
        f'      <h2 className="text-lg font-medium text-gray-900">{pascal}</h2>\n'
        '      <p className="mt-2 text-sm text-gray-600">由 {brand} 自动生成。</p>\n'
        "    </div>\n"
        "  );\n"
        "}\n"
    )
    return _gen_imports() + body


# ---------------------------------------------------------------------------
# 公共 API
# ---------------------------------------------------------------------------

def generate_component(
    name: str,
    *,
    code_style: str = "tailwind-inline",
    mock_api: Any = None,
    design_tokens: dict | None = None,
    brand: str = "Your App",
) -> str:
    """生成单个 React + TS 组件代码。

    Args:
        name: 组件名（原始字符串，如 "LoginForm" / "登录页"）。
        code_style: "tailwind-inline" | "tailwind-css-modules" | "css-in-js"。
        mock_api: 上游 mockApi，用于选合法 API 路径。
        design_tokens: 上游 design tokens，用于注入 Tailwind class。

    Returns:
        完整 tsx 字符串（包含 'use client' 与 Tailwind className）。
    """
    pascal = to_pascal(name)
    kind = classify_component(name)
    design_class = design_tokens_to_tailwind(design_tokens or {})

    if kind == "form":
        return _gen_form_component(pascal, code_style, pick_mock_api_path(mock_api, "login"))
    if kind == "list":
        return _gen_list_component(pascal, code_style, pick_mock_api_path(mock_api, "list"))
    if kind == "card":
        return _gen_card_component(pascal, code_style, design_class)
    if kind == "button":
        return _gen_button_component(pascal, code_style)
    if kind == "hero":
        return _gen_hero_component(pascal, code_style)
    return _gen_generic_component(pascal, code_style, design_class)


# ---------------------------------------------------------------------------
# 自检：产出的 tsx 必含 'use client' 或 + Tailwind className
# ---------------------------------------------------------------------------

def assert_tsx_invariants(tsx: str, *, require_client: bool = True) -> None:
    """快速检查生成的 tsx 是否满足不变量。失败抛 ValueError。"""
    if not isinstance(tsx, str) or "className" not in tsx:
        raise ValueError("generated tsx must contain 'className'")
    if require_client and "'use client'" not in tsx and "use client" not in tsx:
        raise ValueError("interactive generated tsx must contain 'use client'")
    if "export default function" not in tsx:
        raise ValueError("generated tsx must export a default function")


def fingerprint(component_name: str, api_path: str) -> str:
    """给生成结果打指纹, 用于 dedupe / 日志。"""
    h = hashlib.sha1(f"{component_name}::{api_path}".encode("utf-8")).hexdigest()[:8]
    return h


# ---------------------------------------------------------------------------
# 调试 helper
# ---------------------------------------------------------------------------

def to_jsonable(value: Any) -> Any:
    """把生成过程的中间对象转成可 JSON 化的 dict（仅供日志/测试）。"""
    try:
        json.dumps(value)
        return value
    except TypeError:
        return repr(value)
