"""页面组装 + Next.js App Router 路由生成。

根据 page.name / page.path / page.layout 把上游组件清单
拼成一个可运行的 Next.js app 页面，并列出 npm 依赖。
"""

from __future__ import annotations

from typing import Any

try:
    from .tsx_generator import (  # type: ignore
        design_tokens_to_tailwind,
        generate_component,
        pick_mock_api_path,
        to_pascal,
    )
except ImportError:  # 脚本式/单文件模式
    from tsx_generator import (  # type: ignore
        design_tokens_to_tailwind,
        generate_component,
        pick_mock_api_path,
        to_pascal,
    )


# ---------------------------------------------------------------------------
# 路径 / 布局 工具
# ---------------------------------------------------------------------------

def normalize_page_path(path: str) -> str:
    """把 "/login/" 转成 "app/login/page.tsx"。"""
    if not isinstance(path, str) or not path.strip():
        return "app/page.tsx"
    p = path.strip()
    if not p.startswith("/"):
        p = "/" + p
    # 去掉尾部斜杠
    p = p.rstrip("/")
    # rstrip 后可能变空, 视为根路径
    if not p or p == "/":
        return "app/page.tsx"
    # 去掉前导斜杠后用 / 连接
    seg = p.lstrip("/")
    return f"app/{seg}/page.tsx"


_LAYOUT_CLASSES = {
    "centered-card": (
        "min-h-screen flex items-center justify-center bg-gray-50 p-4"
    ),
    "split": (
        "min-h-screen grid grid-cols-1 md:grid-cols-2"
    ),
    "full-width": "min-h-screen w-full",
}


def layout_wrapper_classes(layout: str) -> str:
    """根据 layout 选外层 className；未知 layout 走 fallback。"""
    if not isinstance(layout, str):
        return _LAYOUT_CLASSES["full-width"]
    return _LAYOUT_CLASSES.get(layout, _LAYOUT_CLASSES["full-width"])


# ---------------------------------------------------------------------------
# 子组件清单归一化
# ---------------------------------------------------------------------------

def normalize_manifest(manifest: Any) -> list[dict]:
    """把上游 componentManifest 摊平成 [{name, role}, ...]。"""
    if not manifest:
        return []
    if isinstance(manifest, list):
        out: list[dict] = []
        for item in manifest:
            if isinstance(item, str):
                out.append({"name": item, "role": "block"})
            elif isinstance(item, dict):
                name = item.get("name") or item.get("id")
                if not name:
                    continue
                out.append(
                    {
                        "name": str(name),
                        "role": str(item.get("role", "block")),
                    }
                )
        return out
    if isinstance(manifest, dict):
        # 也支持 {components: [...]} 形式
        comps = manifest.get("components") or manifest.get("items") or []
        return normalize_manifest(comps)
    return []


# ---------------------------------------------------------------------------
# Tailwind CSS 注入
# ---------------------------------------------------------------------------

GLOBALS_CSS = """@tailwind base;
@tailwind components;
@tailwind utilities;
"""


TAILWIND_CONFIG = """/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};
"""


POSTCSS_CONFIG = """module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
"""


# ---------------------------------------------------------------------------
# 根 layout (首次创建时附带)
# ---------------------------------------------------------------------------

def root_layout_tsx(page_name_zh: str, brand: str = "Your App") -> str:
    """Next.js 根 layout.tsx（中文 title）。"""
    title = page_name_zh or f"{brand} App"
    return (
        "import './globals.css';\n\n"
        f"export const metadata = {{ title: '{title}' }};\n\n"
        "export default function RootLayout({ children }: { children: React.ReactNode }) {\n"
        "  return (\n"
        "    <html lang=\"zh-CN\">\n"
        "      <body className=\"antialiased text-gray-900 bg-white\">{children}</body>\n"
        "    </html>\n"
        "  );\n"
        "}\n"
    )


# ---------------------------------------------------------------------------
# 主组装
# ---------------------------------------------------------------------------

def build_page_tsx(
    page: dict,
    components: list[dict],
    code_style: str,
    design_tokens: dict | None,
    mock_api: Any,
) -> str:
    """生成 app/<path>/page.tsx 的内容。

    组装规则:
    - 顶层带 layout 外壳
    - 在 page 中 import 所有子组件并依次渲染
    - 标注 'use client'（页面通常要 hydrate children）
    """
    page_name = page.get("name") if isinstance(page, dict) else None
    layout = page.get("layout", "full-width") if isinstance(page, dict) else "full-width"
    wrapper_cls = layout_wrapper_classes(layout)
    design_cls = design_tokens_to_tailwind(design_tokens or {})

    # import 列表
    imports: list[str] = []
    renders: list[str] = []
    for idx, comp in enumerate(components):
        cname = comp.get("name") if isinstance(comp, dict) else None
        if not cname:
            continue
        pascal = to_pascal(cname)
        var = f"C{idx}_{pascal}"
        imports.append(f"import {pascal} from '@/components/{pascal}';")
        # 角色感知：hero 放最外层, form 居中, 其余按序
        role = (comp.get("role") or "").lower() if isinstance(comp, dict) else ""
        if role == "hero":
            renders.append(f"      <{pascal} />")
        else:
            renders.append(f"      <div className=\"w-full\">\n        <{pascal} />\n      </div>")

    imports_block = "\n".join(imports) if imports else "// no upstream components"
    renders_block = "\n".join(renders) if renders else "      <p className=\"text-gray-500\">页面生成中...</p>"

    api_hint = pick_mock_api_path(mock_api, "") or "/api/ping"
    body = (
        f"// Auto-generated by Your Skill · skill-component-implement\n"
        f"// mock api in use: {api_hint}\n"
        f"'use client';\n\n"
        f"import * as React from 'react';\n"
        f"{imports_block}\n\n"
        f"export default function Page() {{\n"
        f"  return (\n"
        f"    <main className=\"{wrapper_cls}{(' ' + design_cls) if design_cls else ''}\">\n"
        f"{renders_block}\n"
        f"    </main>\n"
        f"  );\n"
        f"}}\n"
    )
    return body


# ---------------------------------------------------------------------------
# 依赖列表
# ---------------------------------------------------------------------------

_BASE_DEPS = [
    "next",
    "react",
    "react-dom",
    "typescript",
    "@types/react",
    "@types/node",
    "tailwindcss",
    "postcss",
    "autoprefixer",
]


def derive_dependencies(code_style: str, manifest: list[dict], mock_api: Any) -> list[str]:
    """根据 code style + manifest + mockApi 推导 npm 依赖。"""
    deps = list(_BASE_DEPS)
    if code_style in ("css-in-js",):
        deps.append("styled-components")
    # 组件用到了 form/list 时附带 lucide-react（演示图标）
    for comp in manifest:
        cname = (comp.get("name") if isinstance(comp, dict) else "") or ""
        cn = cname.lower()
        if any(k in cn for k in ("form", "login", "注册", "登录")):
            deps.append("lucide-react")
            break
    # mockApi 提示需要 fetch (内置) / zustand (状态共享) 时
    if isinstance(mock_api, dict) and mock_api.get("needsState"):
        deps.append("zustand")
    # 去重保序
    seen: set[str] = set()
    out: list[str] = []
    for d in deps:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


# ---------------------------------------------------------------------------
# 总入口
# ---------------------------------------------------------------------------

def assemble_files(
    page: dict,
    design_tokens: dict | None,
    component_manifest: Any,
    code_style: str,
    mock_api: Any,
    brand: str = "Your App",
) -> list[dict]:
    """生成完整的 Next.js 文件清单 [{path, content}, ...]。

    包含:
    - app/<page.path>/page.tsx
    - app/layout.tsx
    - app/globals.css
    - tailwind.config.js
    - postcss.config.js
    - components/<Name>.tsx × N
    """
    files: list[dict] = []
    manifest = normalize_manifest(component_manifest)

    # 1) 子组件文件
    for comp in manifest:
        cname = comp.get("name")
        if not cname:
            continue
        tsx = generate_component(
            cname,
            code_style=code_style,
            mock_api=mock_api,
            design_tokens=design_tokens,
            brand=brand,
        )
        pascal = to_pascal(cname)
        files.append(
            {
                "path": f"components/{pascal}.tsx",
                "content": tsx,
            }
        )

    # 2) 页面文件
    page_path = normalize_page_path(page.get("path", "/") if isinstance(page, dict) else "/")
    page_content = build_page_tsx(page, manifest, code_style, design_tokens, mock_api)
    files.append({"path": page_path, "content": page_content})

    # 3) 根 layout
    page_name = page.get("name") if isinstance(page, dict) else brand
    files.append({"path": "app/layout.tsx", "content": root_layout_tsx(page_name, brand=brand)})

    # 4) globals.css + tailwind config
    files.append({"path": "app/globals.css", "content": GLOBALS_CSS})
    files.append({"path": "tailwind.config.js", "content": TAILWIND_CONFIG})
    files.append({"path": "postcss.config.js", "content": POSTCSS_CONFIG})

    return files
