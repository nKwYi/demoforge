# skill-component-implement

> 把设计 Token + 组件清单 转成可运行的 React 代码 — DemoForge 第 3 个 Skill。

由 Frontend Engineer Agent 调用，输入设计稿元数据，输出 Next.js App Router
可直接 `npm run dev` 的工程代码（tsx + tailwind + 依赖清单 + 预览图占位 URL）。

---

## 目录结构

```
skill-component-implement/
├── SKILL.md            # 8 字段规范文档
├── __init__.py         # 暴露 run() + SkillError
├── core.py             # 主入口 run / validate_input / _execute / handle_failure
├── tsx_generator.py    # React + TS 组件代码生成（含 mock LLM）
├── page_builder.py     # Next.js App Router 文件组装 + 依赖派生
├── test_core.py        # 15 个单元测试
└── README.md           # 本文件
```

---

## 用法

### 1. 直接调用（推荐）

```python
import sys, os, importlib.util

_here = os.path.abspath("skills/skill-component-implement")
sys.path.insert(0, _here)
spec = importlib.util.spec_from_file_location(
    "skill_component_implement", os.path.join(_here, "__init__.py")
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

result = mod.run({
    "page": {"name": "登录页", "path": "/login", "layout": "centered-card"},
    "designTokens": {"colors": {"primary": "#3b82f6"}},
    "componentManifest": [
        {"name": "LoginForm", "role": "form"},
        {"name": "HeroBanner", "role": "hero"},
    ],
    "mockApi": {"endpoints": [{"path": "/api/login", "method": "POST"}]},
    "codeStyle": "tailwind-inline",
})
```

### 2. 包内导入（当 `skills` 是包时）

```python
# 前提: skills/ 是带 __init__.py 的 Python 包
from skills.skill_component_implement import run, SkillError

result = run({...})
```

> ⚠️ 目录名带连字符 (`skill-component-implement`) 时, Python 不会自动把它当模块导入。
> 用 `importlib.util.spec_from_file_location` 或 `sys.path` 注入可绕过。

---

## 输入 Schema

```json
{
  "page": {
    "name": "登录页",                        // 任意字符串
    "path": "/login",                        // Next.js 路由
    "layout": "centered-card | split | full-width"
  },
  "designTokens": { "...": "..." },         // 上游设计 Token
  "componentManifest": [                     // 组件清单
    {"name": "LoginForm", "role": "form"}
  ],
  "mockApi": {                               // 后端 Mock schema
    "endpoints": [{"path": "/api/login", "method": "POST"}]
  },
  "codeStyle": "tailwind-inline"             // 另支持 tailwind-css-modules / css-in-js
}
```

## 输出 Schema

```json
{
  "files": [
    {"path": "app/login/page.tsx",         "content": "..."},
    {"path": "components/LoginForm.tsx",   "content": "..."},
    {"path": "components/HeroBanner.tsx",  "content": "..."},
    {"path": "app/layout.tsx",             "content": "..."},
    {"path": "app/globals.css",            "content": "..."},
    {"path": "tailwind.config.js",         "content": "..."},
    {"path": "postcss.config.js",          "content": "..."}
  ],
  "dependencies": ["next", "react", "tailwindcss", "lucide-react", "..."],
  "preview": "https://cdn.demoforge.dev/preview/login-<hash>.png",
  "meta": { "page": {...}, "codeStyle": "tailwind-inline", "mockApiPaths": [...], "fileCount": 7 }
}
```

---

## 完整示例

```python
from core import run

result = run({
    "page": {"name": "产品列表", "path": "/products", "layout": "full-width"},
    "designTokens": {"colors": {"primary": "#10b981"}, "radius": 12},
    "componentManifest": [
        {"name": "ProductList", "role": "list"},
        {"name": "ProductCard", "role": "card"},
        {"name": "FilterBar",   "role": "block"},
    ],
    "mockApi": {
        "endpoints": [
            {"path": "/api/products", "method": "GET"},
        ]
    },
    "codeStyle": "tailwind-inline",
})

# 把生成结果写到磁盘即可直接 npm run dev
import os
for f in result["files"]:
    os.makedirs(os.path.dirname(f["path"]), exist_ok=True)
    with open(f["path"], "w", encoding="utf-8") as fp:
        fp.write(f["content"])

print("deps to install:", " ".join(result["dependencies"]))
print("preview:", result["preview"])
```

---

## 配置 (`config` 参数)

`run(input_data, config=None)` 的 `config` 字段当前被忽略 — 全部走 mock 实现。

| 字段 | 类型 | 用途 |
|---|---|---|
| `mock_llm` | bool | 预留。True 走本地模板; False 时调真实 LLM (未启用) |
| `openai_api_key` | str | 预留。真实 LLM 模式需要 |
| `model` | str | 预留。默认 `gpt-4o-mini` |

---

## 失败处理

按 `SKILL.md` §6 失败处理表实现：

| 失败场景 | 本 Skill 对策 |
|---|---|
| 必填字段缺失 / 类型错 | `validate_input` 抛 `SkillError`, 阻止进入主流程 |
| LLM 生成代码语法错误 | 当前 mock 实现, 不会发生 (模板代码经测试) |
| shadcn/ui 安装失败 | 暂未使用 shadcn, 直接走 Radix UI class 模板 |
| 样式与 Token 不一致 | `design_tokens_to_tailwind` 把 Token 摊到 className |
| TypeScript 类型错误 | demo 模式统一 `any` 降级, 避免阻塞 |
| **LLM 幻觉 API 路径** | `tsx_generator.collect_mock_api_paths` 强制从 `mockApi` 选, 不允许编造 |

**运行时失败**: `run()` 内部 try/except, 任何异常都走 `handle_failure` 降级:

```json
{
  "files": [],
  "dependencies": [],
  "preview": "https://cdn.demoforge.dev/preview/...png",
  "status": "failed",
  "error": {"type": "RuntimeError", "message": "...", "page": "登录页"},
  "meta": {"degraded": true}
}
```

调用方拿到 `status=="failed"` 即可重试或上报。

---

## 设计要点

1. **强制 mockApi 白名单** — 生成的 `fetch('/api/...')` 路径只能来自上游 `mockApi.endpoints`,
   找不到时降级到 `/api/ping` 占位, **绝不**凭空编造。
2. **零外部依赖** — 仅 Python 标准库, `pytest` 仅测试用。
3. **双模式导入** — 内部 import 既支持包内相对 (`from .core`) 也支持单文件 (`from core`),
   切换无副作用。
4. **代码风格可扩展** — `codeStyle` 当前默认 `tailwind-inline`; 接入 `css-in-js` 等只需在
   `tsx_generator._gen_*` 增加分支。

---

## 测试

```bash
# 从 demoforge 根目录
python -m pytest "skills/skill-component-implement/test_core.py" -v
```

当前覆盖 15 个测试:

- ✅ 正常输入 -> 符合 Schema 输出
- ✅ 缺必填字段 -> SkillError
- ✅ 类型错误 -> SkillError
- ✅ layout 不在白名单 -> SkillError
- ✅ codeStyle 不在白名单 -> SkillError
- ✅ 运行时异常 -> handle_failure 降级
- ✅ handle_failure 统一降级结构
- ✅ mock LLM 返回结构化数据
- ✅ 组件名归类 + Pascal 转换
- ✅ pick_mock_api_path 不幻觉
- ✅ collect_mock_api_paths 兼容多种 schema
- ✅ page path 规整
- ✅ assemble_files 含 globals/tailwind/page
- ✅ derive_dependencies 去重
- ✅ 生成的 tsx fetch 路径全部来自 mockApi 白名单

---

## 限制

- **Mock LLM, 非真实生成** — 当前按组件名关键词匹配模板, 不调用真实 LLM。
  真实生成时需要扩展 `tsx_generator._call_llm` 并接入 OpenAI SDK。
- **仅 React + Next.js App Router** — 不支持 Vue / Svelte (按 SKILL.md §7 是后续扩展)。
- **Tailwind 优先** — 其他 codeStyle 模板仍是占位, 不会真用 `styled-components` 改写。
- **预览图是占位 URL** — `https://cdn.demoforge.dev/preview/...` 不会真返回截图;
  实际由 DevOps 截图后回填。
- **TypeScript 严格模式未启用** — demo 模式统一 `any` 降级, 真实工程需要后续打开。

---

## 后续改进

- 接入 `openai` SDK, 真实 LLM 生成 + 多模型投票 (SKILL.md §9 提到)
- shadcn/ui CLI 集成, 替换内置模板
- 视觉对比 ≥95% 自动验证 (PIL / Playwright)
- 公共组件去重 (Button / Card 等)
- 跨页面状态共享 (Zustand / Context)

---

> DemoForge · Mavis 协作出品 · Apache 2.0
